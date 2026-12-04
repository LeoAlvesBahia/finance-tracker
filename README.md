# finance-tracker

A household finance tracker built as Python microservices. Each person keeps their own accounts private, and a household can share some accounts between its members.

It's a learning project: the goal is to build and run a small backend the way a team would, with separate services, a database per service, CI and containers, and later events and a cloud deployment. Every architecture decision is recorded as an [ADR](docs/adr/README.md).

## Architecture

```mermaid
flowchart LR
    client[Client] --> identity
    client --> household
    client --> ledger
    ledger -- "HTTP: user's household" --> household
    household -. "JWKS: public key" .-> identity
    ledger -. "JWKS: public key" .-> identity
    identity --- identitydb[(identity DB)]
    household --- householddb[(household DB)]
    ledger --- ledgerdb[(ledger DB)]
```

household and ledger are not built yet (see [Status](#status)).

- **identity** registers users, logs them in and issues signed tokens (JWT). It publishes its public key, so the other services verify tokens on their own ([ADR 0007](docs/adr/0007-service-trust.md)).
- **household** manages households and their members.
- **ledger** owns accounts, transactions and categories ([ADR 0003](docs/adr/0003-ledger-owns-accounts-and-transactions.md)).
- Each service has its own PostgreSQL database, and no service reads another's ([ADR 0002](docs/adr/0002-database-per-service.md)).
- For now, the ledger asks household over HTTP which household a user belongs to. This becomes Kafka events later ([ADR 0004](docs/adr/0004-synchronous-call-then-events.md), [ADR 0005](docs/adr/0005-kafka-over-rabbitmq.md)).

What v0 does, in detail: [docs/overview.md](docs/overview.md).

## Status

| Part | Status |
| --- | --- |
| identity | Done: registration, login, JWKS, Docker |
| household | Planned |
| ledger | Planned |
| Kafka events | Planned |
| Kubernetes and AWS deployment | Planned |

## Tech stack

Python 3.15, FastAPI, SQLAlchemy (async), PostgreSQL, Alembic, pytest with Testcontainers, uv, Ruff, Docker Compose and GitHub Actions. Planned: Kafka, Kubernetes and AWS.

## Run it

You need Docker. Create the identity signing key first (see the [identity README](services/identity/README.md#setup)), then, from this folder:

```sh
docker compose up
```

Each service's README explains how to run it and its tests on its own:

- [identity](services/identity/README.md)

## Repository layout

```
services/identity/   identity service
docs/overview.md     v0 behavior
docs/adr/            architecture decisions
compose.yaml         local stack
.github/             CI and Dependabot
```

## License

[MIT](LICENSE)
