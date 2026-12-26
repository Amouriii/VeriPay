# VeriPay

VeriPay streams synthetic USD payments through Kafka, scores them with XGBoost
and Isolation Forest, and shows flagged decisions in a React analyst console.
It is a local demonstration. Use synthetic data only.

## Quickstart

Install Docker with Compose 2.24 or newer. From the repository root run

```sh
cp .env.example .env && docker compose up --build
```

Open the [live local alert queue](http://localhost:5173/analyst). The first
build downloads dependencies and trains both models on the
[checked-in synthetic dataset](datasets/synthetic/transactions_labeled.csv).
Once healthy, the producer sends a payment every five seconds. The queue polls
every three seconds. Open a transaction to inspect the scores and evidence.

In a second terminal run

```sh
./scripts/smoke_test.sh
```

The smoke test publishes one risky payment twice and then a control payment.
It checks that the control passes without an alert, then verifies the risky
ID through the web proxy, including both models, one alert and an explanation.
Observed output from a running stack follows. IDs, scores and totals vary.

```text
ready {'supervised': 'xgb-demo-1', 'anomaly': 'iforest-demo-1'}
published payments.v1 smoke-7f253c5f6bfc464f
published payments.v1 smoke-7f253c5f6bfc464f
published payments.v1 control-712fe2416a7c4194
PASS smoke-7f253c5f6bfc464f BLOCK 0.7755 0.5296 {'scored': 320, 'flagged': 310}
```

`PASS` here is the test result. `BLOCK` is the payment decision. The totals
include earlier test runs that reused just two merchants. The producer now
spreads payments across 2,000 outlets per merchant type. Alert counts do not measure model
accuracy or the prevalence of fraud.

## How the demo works

```text
producer → Kafka payments.v1 → consumer → analyst_api → SQLite
                                              ↕
                              XGBoost + Isolation Forest + graph
                                     risk fusion → decision

React /analyst → nginx /live → analyst_api → alerts, scores, explanations
```

- [Producer and consumer](streaming/payments.py) share the API's
  [TransactionInput](services/analyst_api/veripay_analyst_api/models.py) JSON
  contract. The consumer commits after a successful response. Invalid records
  are logged by partition and offset and skipped. Failed scoring is retried on restart.
- The [analyst API](services/analyst_api/veripay_analyst_api/service.py) builds
  features, combines both learned scores with available network context and
  persists the decision before responding. The local stack requires both trained
  models. Feature contribution estimates are illustrative.
- SQLite stores payments and scores in the `decisions` volume. One API process
  restores its in-memory history and queue on startup. Feedback and graph
  observations are temporary. This setup is intended for short local runs.
- [Health and versions](http://localhost:8026/health),
  [counts](http://localhost:8026/metrics), [alerts](http://localhost:8026/alerts)
  and [API docs](http://localhost:8026/docs) are accessible on loopback.
  Use `docker compose logs -f producer consumer` to trace IDs.

Set `WEB_PORT`, `API_PORT` or `PAYMENT_INTERVAL_SECONDS` (0.5–45) in the
ignored root `.env` if needed. Kafka is internal to Compose.
`docker compose down` stops the stack and retains volumes.
`docker compose down -v` **deletes local Kafka and decision data**.

## Optional Visa sandbox

[Import a page of Visa Transaction Controls notifications](docs/visa-sandbox.md)
or run `docker compose exec -T producer python visa_sandbox.py --sample` to
test the format locally. The default stack requires no network credentials.

## Frontend and Vercel

The [repository's Vercel console](https://veri-pay-onouh.vercel.app/analyst)
redirected to Vercel sign-in during verification. This repository does not
provide a publicly hosted scoring API.

| Environment | Analyst data source |
| --- | --- |
| Compose | nginx proxies `/live` to `analyst_api:8000` on the Compose network. |
| Local Vite | Run `cd web && npm ci && VITE_ANALYST_API_BASE=http://localhost:8026 npm run dev -- --port 5174`. Add `http://localhost:5174` to `ANALYST_ORIGINS` in the root `.env` and recreate the API with `docker compose up -d analyst_api`. |
| Static demo | Leave `VITE_ANALYST_API_BASE` unset. MSW serves sample data with a visible demo label. |
| Hosted live API | Set `VITE_ANALYST_API_BASE` to an accessible HTTPS API origin at build time and allow the exact frontend origin in `ANALYST_ORIGINS` on that API. Live failures are surfaced in the UI. |

For Vercel set the project root to `web`, use Node 22, `npm ci`,
`npm run build`, and output `dist`. The SPA rewrite supports deep links.
Test the static build locally with `cd web && npm ci && npm run build && npm run preview`
and open `/analyst`. Never put credentials in `VITE_*` variables.

See the [integration record](docs/payment-integration.md) for PR dispositions
and verification. Other service scaffolds, mobile demos and database migrations
are outside the default Compose path.
