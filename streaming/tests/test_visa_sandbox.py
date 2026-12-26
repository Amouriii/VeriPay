import json
from unittest.mock import patch

import pytest
from streaming.visa_sandbox import inquire, normalize, sample


def test_notification_identity_and_data_minimization() -> None:
    row = sample()["notificationDetails"][0]
    payload = row["outBoundAlertsNotificationPayload"]
    details = payload["transactionDetails"]
    details.update(
        primaryAccountNumber="private-account",
        paymentToken="private-token",
        nameOnCard="private-name",
        userIdentifier="private-user",
    )
    row["notificationId"] = "first"
    event = normalize(row)
    row["notificationId"] = "retry"
    assert event == normalize(row)
    assert event.amount == 32.75
    assert event.merchant == "Synthetic Bookshop"
    assert event.category == "5942"
    assert event.transaction_id.startswith("visa-sandbox-")
    assert 2**48 <= event.cc_num < 2**49
    serialized = event.model_dump_json()
    assert "private-" not in serialized
    assert details["transactionID"] not in serialized
    assert payload["transactionOutcome"]["documentID"] not in serialized


def test_reject_foreign_currency_instead_of_labeling_it_usd() -> None:
    row = sample()["notificationDetails"][0]
    details = row["outBoundAlertsNotificationPayload"]["transactionDetails"]
    details["merchantInfo"]["currencyCode"] = "978"
    with pytest.raises(ValueError, match="USD"):
        normalize(row)


def test_sandbox_only_inquiry(tmp_path) -> None:
    for key, value in (("username", "test"), ("password", "sample"), ("document-id", "ctc-demo")):
        (tmp_path / key).write_text(value)
    with (
        patch("streaming.visa_sandbox.ssl.create_default_context") as tls,
        patch("streaming.visa_sandbox.HTTPSConnection") as http,
    ):
        response = http.return_value.getresponse.return_value
        response.status = 200
        response.read.return_value = b'{"resource":{"notificationDetails":[]}}'
        assert inquire(tmp_path, 51) == {"notificationDetails": []}
        tls.return_value.load_cert_chain.assert_called_once_with(
            tmp_path / "client.pem", tmp_path / "key.pem"
        )
        http.assert_called_once_with("sandbox.api.visa.com", context=tls.return_value, timeout=15)
        method, path, body, headers = http.return_value.request.call_args.args
        assert method == "POST"
        assert (
            path
            == "/vctc/customerrules/v3/consumertransactioncontrols/customer/notificationInquiry"
        )
        assert headers["Authorization"].startswith("Basic ")
        request = json.loads(body)
        assert request["documentIds"] == ["ctc-demo"]
        assert request["pagination"]["startIndex"] == "51"
        assert not request["includeContactDetails"]
        response.status = 401
        with pytest.raises(SystemExit, match="HTTP 401"):
            inquire(tmp_path, 1)
