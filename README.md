# finance-tracker

A household finance tracker built as Python microservices. Each person keeps their own accounts private, and a household can share some accounts between its members.

It's a learning project: the goal is to build and run a small backend the way a team would, with separate services, a database per service, CI and containers, and later events and a cloud deployment. Every architecture decision is recorded as an [ADR](docs/adr/README.md).

## Architecture

```mermaid
flowchart LR
    client[Client] -- "sign in" --> keycloak[Keycloak]
    client --> household
    client --> ledger
    ledger -- "HTTP: user's household" --> household
    household -. "JWKS: public keys" .-> keycloak
    ledger -. "JWKS: public keys" .-> keycloak
    household --- householddb[(household DB)]
    ledger --- ledgerdb[(ledger DB)]
```

household is done, and ledger is being built (see [Status](#status)).

- **Keycloak** registers users, signs them in and issues signed tokens (JWT). household and ledger verify those tokens on their own with Keycloak's public keys ([ADR 0010](docs/adr/0010-keycloak-replaces-cognito.md)). An earlier identity service, built by hand to learn how this works, is kept under the git tag `hand-built-identity`.
- **household** manages households and their members.
- **ledger** owns accounts, transactions and categories ([ADR 0003](docs/adr/0003-ledger-owns-accounts-and-transactions.md)).
- Each service has its own PostgreSQL database, and no service reads another's ([ADR 0002](docs/adr/0002-database-per-service.md)).
- For now, the ledger asks household over HTTP which household a user belongs to. This becomes Kafka events later ([ADR 0004](docs/adr/0004-synchronous-call-then-events.md), [ADR 0005](docs/adr/0005-kafka-over-rabbitmq.md)).

What v0 does, in detail: [docs/overview.md](docs/overview.md).

## Status

The v0 MVP is five user flows ([overview](docs/overview.md#what-a-user-can-do)):

| Flow | Status |
| --- | --- |
| 1. Sign in | Done in the API (Keycloak); web page planned |
| 2. Share a household | Done in the API (household) |
| 3. Create accounts | Planned (ledger) |
| 4. Record transactions | Planned (ledger) |
| 5. See the month | Planned (ledger) |

After the MVP: Kafka events, Kubernetes and an AWS deployment.

## Tech stack

Python 3.15, FastAPI, PyJWT, SQLAlchemy (async), Alembic, PostgreSQL, uv, Ruff, pytest, Testcontainers, Docker Compose, GitHub Actions and Keycloak. After the MVP: Kafka, Kubernetes and an AWS deployment.

## Run it

You need Docker. From this folder:

```sh
docker compose up
```

This starts Keycloak on http://localhost:8080, household on http://localhost:8000 and ledger on http://localhost:8001. Each service's README explains how to run it and its tests on its own:

- [household](services/household/README.md)
- [ledger](services/ledger/README.md)

To call household or ledger, get an access token for the test user `alice` (needs `jq`):

```sh
curl -s -d grant_type=password -d client_id=finance-tracker -d username=alice -d password=alice \
  http://localhost:8080/realms/finance-tracker/protocol/openid-connect/token | jq -r .access_token
```

Paste it in http://localhost:8000/docs or http://localhost:8001/docs under **Authorize**. The same token works for both. It lasts 5 minutes. Keycloak's admin console is at http://localhost:8080, with user and password `admin`.

## Repository layout

```
services/household/  household service
services/ledger/     ledger service
docs/overview.md     v0 behavior
keycloak/            Keycloak realm for local runs
docs/adr/            architecture decisions
compose.yaml         local stack
.github/             CI, Dependabot and the pull request template
```

## License

Copyright 2026 Leonardo Alves.

Licensed under the [GNU Affero General Public License v3.0](LICENSE) ([ADR 0009](docs/adr/0009-agpl-and-commercial-license.md)). To use it under other terms, for example in a closed-source product, ask for a commercial license through my [GitHub profile](https://github.com/LeoAlvesBahia).
