# Local infrastructure

Run the [payment stream and analyst console](../../README.md) from the repository root.
The root Compose file builds the shared Python runtime from this directory and
uses the Kafka definition here. Kafka advertises `kafka:9092` to containers.

## Separate development stacks

The development dependency stack is defined by
`docker-compose.dev.yml` and includes Kafka, Redis, PostgreSQL, and WireMock.
It validates without starting containers:

```bash
docker compose -f infra/compose/docker-compose.dev.yml config --quiet
```

`services.yml` contains the backend service definitions and can be validated
independently:

```bash
docker compose -f infra/compose/services.yml config --quiet
```

The service definitions use the repository root as their build context
and an optional `infra/compose/.env` for local-only development settings.
Starting either stack is intentionally separate from unit-test CI; production
credentials, populated databases, and live provider integrations are not
required for these configuration checks.
