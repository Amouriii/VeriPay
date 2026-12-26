# Payment stream integration

At triage, `main` had 18 commits and pointed to `fb527b7` (2026-08-31T08:25:42+03:00).
Every other remote branch had one open PR targeting main. GitHub reported all 11
as individually mergeable and blocked by protection. Linear history, an up-to-date
base, an independent approval and four checks are required. The checks are Buf,
lint, pytest and Vitest.

## Integration order

1. Start from `fb527b7`. Define the internal Kafka listener, topic and shared payment contract.
2. Add the producer and consumer, train the existing model implementations in one image and require artifact readiness.
3. Consolidate #22 into the analyst API with durable ID-based replay, then connect the React queue and detail view.
4. Combine #23, #24, #25, #27, #28, #29, #30 and #31 in that order. Regenerate the combined dependency state once, preserving the newer nested brace-expansion. Verify with a clean npm install from the lockfile.
5. Exclude #26 and #32. Finish with the smoke test, CI and documentation. Submit one linear integration for protected main.

No original PR supplied the missing Kafka workers or durable analyst queue.
All nine dependency PRs touch the lockfile. Five also touch the manifest.
The table records head commit timestamps and paths relative to each merge base.

| PR and title | Branch and head | Committed | Changed files | Disposition |
| --- | --- | --- | --- | --- |
| [#22](https://github.com/Amouriii/VeriPay/pull/22) ML-first ingress scoring with analyst model metadata | `feat/ml-first-ingress-scoring` · `1d867f5` | 2026-08-31T09:52:59+03:00 | 20 files listed below | Consolidate analyst metadata and tests. Reuse the analyst feature builder and model clients. The proposed ingress capped dollar amounts instead of computing log cents. Omit the parallel scoring path, encrypted logging, QR and mobile changes, and silent fixture substitution. |
| [#23](https://github.com/Amouriii/VeriPay/pull/23) build(deps-dev): bump js-yaml from 4.3.1 to 4.3.2 in /web | `dependabot/npm_and_yarn/web/js-yaml-4.3.2` · `20801eb` | 2026-09-13T06:57:05Z | `web/package-lock.json` | Consolidate js-yaml 4.3.2. |
| [#24](https://github.com/Amouriii/VeriPay/pull/24) build(deps): bump brace-expansion in /web | `dependabot/npm_and_yarn/web/multi-05c505ab13` · `0ec9032` | 2026-10-18T14:11:21Z | `web/package-lock.json` | Consolidate brace-expansion 1.1.21. Use 5.1.4 from #31 for the nested dependency. |
| [#25](https://github.com/Amouriii/VeriPay/pull/25) build(deps): bump source-map-js from 1.2.1 to 1.2.2 in /web | `dependabot/npm_and_yarn/web/source-map-js-1.2.2` · `9c3787f` | 2026-10-18T19:54:33Z | `web/package-lock.json` | Consolidate source-map-js 1.2.2, also supplied by #27. |
| [#26](https://github.com/Amouriii/VeriPay/pull/26) build(deps): bump postcss-selector-parser and tailwindcss in /web | `dependabot/npm_and_yarn/web/multi-d49ef80a9c` · `b7b17e8` | 2026-10-19T21:08:52Z | `web/package-lock.json`, `web/package.json` | Close as out of scope. Tailwind 4 requires a PostCSS and CSS migration missing from this dependency-only change. Keep Tailwind 3. |
| [#27](https://github.com/Amouriii/VeriPay/pull/27) build(deps-dev): bump vite from 8.2.2 to 8.3.5 in /web | `dependabot/npm_and_yarn/web/vite-8.3.5` · `6ca1f95` | 2026-10-21T10:38:10Z | `web/package-lock.json`, `web/package.json` | Consolidate Vite 8.3.5 and its bindings. |
| [#28](https://github.com/Amouriii/VeriPay/pull/28) build(deps): bump @vitest/mocker and vitest in /web | `dependabot/npm_and_yarn/web/multi-456d42d8d4` · `1b25a81` | 2026-10-25T08:24:09Z | `web/package-lock.json`, `web/package.json` | Consolidate Vitest and mocker 4.1.12. |
| [#29](https://github.com/Amouriii/VeriPay/pull/29) build(deps): bump react-router and react-router-dom in /web | `dependabot/npm_and_yarn/web/multi-edc94a0820` · `c110fcf` | 2026-12-01T09:40:57Z | `web/package-lock.json`, `web/package.json` | Consolidate React Router and DOM 7.18.7. |
| [#30](https://github.com/Amouriii/VeriPay/pull/30) build(deps-dev): bump cross-spawn from 7.0.6 to 7.1.2 in /web | `dependabot/npm_and_yarn/web/cross-spawn-7.1.2` · `900975d` | 2026-12-10T23:06:37Z | `web/package-lock.json` | Consolidate cross-spawn 7.1.2. |
| [#31](https://github.com/Amouriii/VeriPay/pull/31) build(deps): bump minimatch and typescript-eslint in /web | `dependabot/npm_and_yarn/web/multi-3fc1061ce6` · `d4f0590` | 2026-12-11T16:12:44Z | `web/package-lock.json`, `web/package.json` | Consolidate typescript-eslint 8.75.0 and minimatch 11.0.12. |
| [#32](https://github.com/Amouriii/VeriPay/pull/32) chore: add MIT license | `add-mit-license` · `1231848` | 2026-12-18T14:56:04+02:00 | `LICENSE` | Close as out of scope. Leave the project license unchanged. |

## Files in #22

The 56 commits run from 2026-08-25T10:08:11Z to 2026-08-31T06:52:59Z.

```text
assets/veripay-qr-code.png
assets/veripay-qr-code.svg
mobile/ios/demo/VeriPayDemo/App/DemoStore.swift
mobile/ios/demo/VeriPayDemo/Design/SharedComponents.swift
mobile/ios/demo/VeriPayDemo/Features/WelcomeView.swift
services/analyst_api/tests/test_model_metadata.py
services/analyst_api/veripay_analyst_api/models.py
services/analyst_api/veripay_analyst_api/service.py
services/ingress/.env.example
services/ingress/pyproject.toml
services/ingress/tests/test_ml_first.py
services/ingress/veripay_ingress/config.py
services/ingress/veripay_ingress/main.py
services/ingress/veripay_ingress/service.py
web/package-lock.json
web/package.json
web/src/api/analyst.ts
web/src/components/WebsiteQRCode.tsx
web/src/pages/AccountSelection.tsx
web/src/pages/ExecutiveDemo.tsx
```

## Local verification

Selected verbatim output from Docker Desktop 29.10.1, Compose 5.8.1, Python 3.12
and Node 25.9.0 on Intel macOS. The web image uses Node 22. Boot and rebuild
both completed with 13 healthy services and a successful one-shot topic initializer.

```text
$ docker compose up --build -d --wait --wait-timeout 180
 Container veripay-consumer-1 Healthy
 Container veripay-producer-1 Healthy
 Container veripay-analyst_api-1 Healthy
 Container veripay-web-1 Healthy

$ docker compose exec -T producer python smoke_test.py
ready {'supervised': 'xgb-demo-1', 'anomaly': 'iforest-demo-1'}
published payments.v1 smoke-1f41c73217994044
published payments.v1 smoke-1f41c73217994044
published payments.v1 control-d08c45d75fe74378
PASS smoke-1f41c73217994044 BLOCK 0.7755 0.5296 {'scored': 130, 'flagged': 124}

$ docker compose logs producer consumer
producer-1  | published payments.v1 pay-aedef5d06058439f
consumer-1     | scored pay-aedef5d06058439f BLOCK {'supervised': 'xgb-demo-1', 'anomaly': 'iforest-demo-1'}

$ VERIPAY_ANALYST_API_URL=http://127.0.0.1:8026 .venv/bin/pytest -q --ignore=ml/tests
330 passed, 1 warning in 4.98s
$ .venv/bin/ruff check .
All checks passed!
$ .venv/bin/ruff format --check .
320 files already formatted
$ .venv/bin/mypy libs services
Success: no issues found in 150 source files
$ cd web
$ npm run build
vite v8.3.5 building client environment for production...
✓ 334 modules transformed.
✓ built in 2.42s
$ npm test -- --run
 Test Files  3 passed (3)
      Tests  22 passed (22)
$ npm run lint
> veripay-web@0.1.0 lint
> eslint .
```

The pytest warning was a Starlette TestClient deprecation. The live suite includes
the rich-feature contract. ML training ran in the Docker build. The separate
ML unit suite is excluded from that pytest command.

The consumer group reported offset 114 of 114 with zero lag. After container
recreation, querying SQLite by ID returned one row for each smoke input,
including the ones from previous runs.

```text
[('smoke-07fbcd55b67f4fea', 1), ('smoke-1f41c73217994044', 1), ('smoke-67fc446eff6644f2', 1)]
```

An OPTIONS request to /score with the local frontend origin returned

```text
HTTP/1.1 200 OK
access-control-allow-origin: http://localhost:5173
```

Headless Chromium opened /analyst, waited for another row without a reload,
followed a smoke alert and verified both versions on /analyst/models.
A separate Vite preview used the static demo build.

```text
Queue refreshed 95 -> 96
Detail and evidence smoke-67fc446eff6644f2 $9,750.50
PASS model versions, 0 browser errors, 0 failed HTTP responses
Demo alerts 5
Browser errors []
```

## Extended run

Using just two merchants eventually linked unrelated customers. The graph score
for an ordinary payment reached 0.55 and lifted the combined score to 29.
The same kind of purchase at a separate outlet scored 24 and passed. The generator
now distributes customers across 2,000 outlets per category. The revised smoke test
uses an isolated control and checks both the PASS decision and absence from the queue.

```text
$ docker compose exec -T producer python smoke_test.py
ready {'supervised': 'xgb-demo-1', 'anomaly': 'iforest-demo-1'}
published payments.v1 smoke-7f253c5f6bfc464f
published payments.v1 smoke-7f253c5f6bfc464f
published payments.v1 control-712fe2416a7c4194
PASS smoke-7f253c5f6bfc464f BLOCK 0.7755 0.5296 {'scored': 320, 'flagged': 310}

$ docker compose logs --tail=10 consumer
consumer-1  | scored smoke-7f253c5f6bfc464f BLOCK {'supervised': 'xgb-demo-1', 'anomaly': 'iforest-demo-1'}
consumer-1  | scored smoke-7f253c5f6bfc464f BLOCK {'supervised': 'xgb-demo-1', 'anomaly': 'iforest-demo-1'}
consumer-1  | scored control-712fe2416a7c4194 PASS {'supervised': 'xgb-demo-1', 'anomaly': 'iforest-demo-1'}
```

## Optional Visa input

The local fixture used the Visa Transaction Controls notification shape. No
Visa credentials were available, so HTTP tests used a mock connection. The
fixture went through real Kafka and both trained models. Looking up its ID
through the web proxy and counting SQLite rows gave the following results.

```text
$ docker compose exec -T producer python visa_sandbox.py --sample
published payments.v1 visa-fixture-b3a9e5998de7-6e8cba2cdb677a96f6d2
visa-fixture published 1 notification(s)
{'transaction_id': 'visa-fixture-b3a9e5998de7-6e8cba2cdb677a96f6d2', 'decision': 'REVIEW_UNUSUAL', 'model_versions': {'supervised': 'xgb-demo-1', 'anomaly': 'iforest-demo-1'}, 'model_fallbacks': [], 'fraud_probability': 0.0197, 'anomaly_score': 0.503}
[('visa-fixture-b3a9e5998de7-6e8cba2cdb677a96f6d2', 32.75, 1)]
$ VERIPAY_ANALYST_API_URL=http://127.0.0.1:8026 .venv/bin/pytest -q --ignore=ml/tests
333 passed, 1 warning in 4.62s
```
