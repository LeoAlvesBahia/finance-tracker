# ledger

Owns accounts, transactions and categories ([ADR 0003](../../docs/adr/0003-ledger-owns-accounts-and-transactions.md)), for MVP flows 3 to 5 in the [v0 overview](../../docs/overview.md#what-a-user-can-do). Requests are authenticated with Keycloak access tokens ([ADR 0010](../../docs/adr/0010-keycloak-replaces-cognito.md)).

So far it has the health check and `/me`.

## Endpoints

| Method | Path | What it does |
| --- | --- | --- |
| `GET` | `/health` | Returns `{"status": "ok"}` |
| `GET` | `/me` | Needs an access token ([how to get one](../../README.md#run-it)). Returns the user id from the token. |

Interactive API docs: http://localhost:8001/docs, once the service is running.

## Run with Docker Compose

You need Docker. From the repository root:

```sh
docker compose up
```

This starts ledger on http://localhost:8001, with Keycloak on http://localhost:8080.

## Tests and checks

From this folder:

```sh
uv run pytest
uv run ruff check
uv run ruff format --check
```

CI runs the same checks on every pull request.
