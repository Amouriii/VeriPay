"""Optional, read-only Visa Transaction Controls sandbox notification import."""

import argparse
import base64
import hashlib
import json
import re
import ssl
from contextlib import closing
from datetime import UTC, datetime
from http.client import HTTPException, HTTPSConnection
from pathlib import Path
from uuid import uuid4

from veripay_analyst_api.models import TransactionInput

HOST = "sandbox.api.visa.com"
PATH = "/vctc/customerrules/v3/consumertransactioncontrols/customer/notificationInquiry"


def inquire(directory: Path, start: int) -> dict:
    """Fetch one page by control document ID. Never follow HTTP redirects."""
    document = (directory / "document-id").read_text().strip()
    if not re.fullmatch(r"ctc-[a-zA-Z0-9-]{1,100}", document):
        raise ValueError("Expected a sandbox control document ID")
    user = (directory / "username").read_text().strip()
    password = (directory / "password").read_text().strip()
    if not user or not password:
        raise ValueError("Missing credentials")
    context = ssl.create_default_context()
    context.load_cert_chain(directory / "client.pem", directory / "key.pem")
    auth = base64.b64encode(f"{user}:{password}".encode()).decode()
    body = {
        "documentIds": [document],
        "pagination": {"pageLimit": "50", "startIndex": str(start)},
        "includeMerchantDetails": True,
        "includeContactDetails": False,
        "includeAlertDetails": False,
    }
    headers = {"Content-Type": "application/json", "Authorization": f"Basic {auth}"}
    with closing(HTTPSConnection(HOST, context=context, timeout=15)) as connection:
        connection.request("POST", PATH, json.dumps(body), headers)
        response = connection.getresponse()
        if response.status != 200:
            raise SystemExit(f"Visa sandbox inquiry failed (HTTP {response.status})")
        return json.load(response)["resource"]


def reference(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Missing reference")
    return hashlib.sha256(value.encode()).hexdigest()


def normalize(notification: dict, source: str = "visa-sandbox") -> TransactionInput:
    """Only allow USD merchant details and pseudonymous references onto Kafka."""
    payload = notification["outBoundAlertsNotificationPayload"]
    details = payload["transactionDetails"]
    outcome = payload["transactionOutcome"]
    merchant = details["merchantInfo"]
    if merchant["currencyCode"] != "840":
        raise ValueError("Only merchant currency USD is supported")
    account = reference(outcome["documentID"])
    transaction = reference(details.get("transactionID") or outcome["decisionID"])
    return TransactionInput(
        transaction_id=f"{source}-{account[:12]}-{transaction[:20]}",
        cc_num=2**48 + int(account[:12], 16),
        amount=merchant["transactionAmount"],
        timestamp=datetime.fromisoformat(outcome["decisionResponseTimeStamp"]),
        merchant=merchant["name"],
        category=merchant.get("merchantCategoryCode", ""),
    )


def sample() -> dict:
    """Generate a local test record without making an external request."""
    return {
        "notificationDetails": [
            {
                "outBoundAlertsNotificationPayload": {
                    "transactionDetails": {
                        "transactionID": str(uuid4()),
                        "merchantInfo": {
                            "name": "Synthetic Bookshop",
                            "currencyCode": "840",
                            "transactionAmount": 32.75,
                            "merchantCategoryCode": "5942",
                        },
                    },
                    "transactionOutcome": {
                        "documentID": f"ctc-demo-{uuid4()}",
                        "decisionResponseTimeStamp": datetime.now(UTC).isoformat(),
                    },
                }
            }
        ]
    }


def main() -> None:
    from payments import publish, publisher

    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--sample", action="store_true")
    mode.add_argument("--sandbox", action="store_true")
    parser.add_argument("--start", type=int, default=1)
    args = parser.parse_args()
    if not 1 <= args.start <= 999999999:
        parser.error("start must be a positive index of up to nine digits")
    source = "visa-fixture" if args.sample else "visa-sandbox"
    try:
        resource = sample() if args.sample else inquire(Path("/run/visa"), args.start)
        rows = resource["notificationDetails"]
        if not isinstance(rows, list):
            raise ValueError("Expected notifications")
        events = [normalize(row, source) for row in rows]
        more = resource.get("paginationData", {}).get("lastPage") is False
    except (OSError, HTTPException, KeyError, TypeError, ValueError, AttributeError):
        # Never expose the upstream body, credentials or validation inputs.
        raise SystemExit("Check Visa sandbox files, notification format and USD currency") from None
    if events:
        producer = publisher()
        for tx in sorted(events, key=lambda event: event.timestamp):
            publish(producer, tx)
    print(f"{source} published {len(events)} notification(s)")
    if more:
        print(f"More results available. Next page starts at --start {args.start + len(rows)}")


if __name__ == "__main__":
    main()
