# Optional Visa sandbox import

The [Visa Transaction Controls v3 Account Notifications Inquiry](https://developer.visa.com/api-reference/vctc)
returns notifications for enrolled documents. This one-shot command reads one
page of sandbox history. It does not authorize a payment or change a card control.
Keep the standard synthetic producer running.

## Test locally

After `docker compose up --build`, run

```sh
docker compose exec -T producer python visa_sandbox.py --sample
```

This generates a local example, with a `visa-fixture-` ID, without contacting
Visa. Look up the printed ID using `POST /score` in the
[analyst API docs](http://localhost:8026/docs). Only flagged decisions appear
in the console. The sample and the HTTP tests use synthetic inputs. A live
sandbox inquiry has not been verified.

## Read a sandbox page

Use a Visa Developer project with [Transaction Controls](https://developer.visa.com/docs/vctc/docs-authentication)
and [two-way SSL credentials](https://developer.visa.com/docs/authentication-methods/two-way-ssl).
Keep the following files in a private directory outside the repository,
for example `$HOME/.config/veripay/visa`.

| File | Sandbox value |
| --- | --- |
| `client.pem` | Client certificate and any required intermediate certificates |
| `key.pem` | Corresponding PEM private key |
| `username` and `password` | Project's HTTP Basic credentials, one value per file |
| `document-id` | One enrolled sandbox control document ID beginning with `ctc-` |

Use only sandbox test records. Never supply a card number. Mount this directory
read-only in a short-lived instance of the existing producer image.

```sh
docker compose run --rm --no-deps \
  -v "$HOME/.config/veripay/visa:/run/visa:ro" \
  producer python visa_sandbox.py --sandbox
```

The host is fixed to `sandbox.api.visa.com`. The importer requests merchant
details and excludes contact data. It validates the entire page before publishing
to `payments.v1`. Missing fields or merchant currency other than USD (840)
stop the import. For additional results use the printed `--start` index.

The event uses the merchant amount, name and category code, and the decision time.
The document and transaction references become stable local IDs prefixed with
`visa-sandbox-` for transactions. A missing transaction ID falls back to the
decision ID. No upstream approval decision, card number, payment token, or cardholder
name is mapped into the score. VeriPay uses its own model results and defaults
for signals absent from the notification. Multiple imports of the same transaction
use the existing ID-based replay handling.
