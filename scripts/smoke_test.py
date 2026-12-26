"""Run inside the producer image. No direct scoring calls, only ID lookups."""

import time
from urllib.error import HTTPError

from payments import api, payment, publish, publisher

PROXY = "http://web/live"


def main() -> None:
    health = api("/health", base=PROXY)
    assert health["status"] == "ok", health
    versions = health["model_versions"]
    assert set(versions) == {"supervised", "anomaly"}, health
    assert all(v not in ("unknown", "unavailable", "fallback") for v in versions.values())
    print("ready", versions)
    producer = publisher()
    tx = payment(risky=True, prefix="smoke")
    publish(producer, tx)
    publish(producer, tx)
    # The topic has one partition. Observing the next ID proves that both copies
    # were handled before we count the persisted alerts.
    following = payment(risky=False, prefix="control")
    # Isolate the control from previous smoke runs and the live merchant graph.
    following.cc_num = 200000 + int(following.transaction_id[-10:], 16)
    following.merchant = f"Control Cafe {following.transaction_id}"
    publish(producer, following)
    lookup = {"transaction_id": tx.transaction_id}
    deadline = time.monotonic() + 60
    while True:
        try:
            control = api("/score", {"transaction_id": following.transaction_id}, PROXY)
            break
        except HTTPError as error:
            if error.code != 404 or time.monotonic() >= deadline:
                raise
            time.sleep(0.5)
    assert control["transaction_id"] == following.transaction_id and control["model_available"]
    assert control["decision"] == "PASS", control
    score = api("/score", lookup, PROXY)
    assert score["transaction_id"] == tx.transaction_id and score["cc_num"] == tx.cc_num
    assert score["model_available"] and not score["model_fallbacks"]
    assert score["model_versions"] == versions
    assert 0 < score["anomaly_score"] < 1 and 0 < score["fraud_probability"] <= 1
    assert score["decision"] != "PASS", score
    queue = api("/alerts", base=PROXY)
    assert all(a["transaction_id"] != following.transaction_id for a in queue)
    alerts = [a for a in queue if a["transaction_id"] == tx.transaction_id]
    assert len(alerts) == 1 and alerts[0]["decision"] == score["decision"]
    assert alerts[0]["amount"] == tx.amount
    assert api("/explain", lookup, PROXY)["case_report"]["verdict"]
    counts = api("/metrics", base=PROXY)
    assert counts["scored"] >= counts["flagged"] > 0
    print(
        "PASS",
        tx.transaction_id,
        score["decision"],
        score["fraud_probability"],
        score["anomaly_score"],
        counts,
    )


if __name__ == "__main__":
    main()
