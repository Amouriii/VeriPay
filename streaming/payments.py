"""Local synthetic USD payments and at-least-once Kafka scoring worker."""

import json
import os
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen
from uuid import uuid4

from confluent_kafka import Consumer, KafkaException, Producer
from pydantic import ValidationError
from veripay_analyst_api.models import ScoreResponse, TransactionInput

TOPIC = "payments.v1"
BROKER = {"bootstrap.servers": "kafka:9092"}
HEARTBEAT = Path("/tmp/heartbeat")


def payment(risky: bool, prefix: str = "pay") -> TransactionInput:
    uid = uuid4()
    # Keep customers in small merchant neighborhoods. Two global merchants
    # would connect the entire stream and inflate every network score.
    customer = 100000 + uid.int % 50000
    outlet = customer % 2000
    merchant = f"Demo Electronics {outlet}" if risky else f"Demo Cafe {outlet}"
    return TransactionInput(
        transaction_id=f"{prefix}-{uid.hex[:16]}",
        cc_num=customer,
        timestamp=datetime.now(UTC),
        amount=9750.50 if risky else 12.95,
        merchant=merchant,
        category="electronics" if risky else "dining",
        mcc_risk=0.99 if risky else 0.05,
        device_trust=0 if risky else 1,
        network_trust=0 if risky else 1,
        new_device=int(risky),
        impossible_travel=int(risky),
    )


def publisher() -> Producer:
    return Producer({**BROKER, "enable.idempotence": True, "delivery.timeout.ms": 15000})


def publish(producer: Producer, tx: TransactionInput) -> None:
    errors = []
    producer.produce(
        TOPIC,
        key=str(tx.cc_num),
        value=tx.model_dump_json(),
        on_delivery=lambda error, _: errors.append(error) if error else None,
    )
    if producer.flush(20) or errors:
        raise RuntimeError(f"Kafka delivery failed: {errors}")
    print(f"published {TOPIC} {tx.transaction_id}")


def produce() -> None:
    producer = publisher()
    interval = float(os.getenv("PAYMENT_INTERVAL_SECONDS", "5"))
    if not 0.5 <= interval <= 45:
        raise ValueError("PAYMENT_INTERVAL_SECONDS must be between 0.5 and 45")
    count = 0
    while True:
        publish(producer, payment(risky=count % 3 == 0))
        HEARTBEAT.touch()
        count += 1
        time.sleep(interval)


def api(path: str, body: dict | None = None, base: str = "http://analyst_api:8000") -> Any:
    request = Request(
        base + path,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=15) as response:
        return json.load(response)


def consume() -> None:
    worker = Consumer(
        {
            **BROKER,
            "group.id": "analyst.v1",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
        }
    )
    worker.subscribe([TOPIC])
    try:
        while True:
            msg = worker.poll(1)
            if msg is None:
                if worker.assignment():
                    HEARTBEAT.touch()
                continue
            if msg.error():
                raise KafkaException(msg.error())
            try:
                tx = TransactionInput.model_validate_json(msg.value() or b"")
            except ValidationError:
                print(f"invalid payment at {msg.partition()}:{msg.offset()}", file=sys.stderr)
            else:
                response = api("/score", {"transaction": tx.model_dump(mode="json")})
                score = ScoreResponse.model_validate(response)
                if score.transaction_id != tx.transaction_id or not score.model_available:
                    raise RuntimeError("Unexpected scoring result")
                print(f"scored {tx.transaction_id} {score.decision} {score.model_versions}")
            # Any scoring/transport failure exits without advancing this partition.
            # Compose restarts the worker. Replays resolve by transaction_id.
            worker.commit(message=msg, asynchronous=False)
            HEARTBEAT.touch()
    finally:
        worker.close()


if __name__ == "__main__":
    {"produce": produce, "consume": consume}[sys.argv[1]]()
