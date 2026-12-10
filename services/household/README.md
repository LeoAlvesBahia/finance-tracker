# household

Manages households and their members: a user creates a household and adds members, as described in the [v0 overview](../../docs/overview.md). Requests are authenticated with Keycloak access tokens ([ADR 0010](../../docs/adr/0010-keycloak-replaces-cognito.md)).

The first time an added member makes a request with that email verified, household links them to the household.

## Endpoints

| Method | Path | What it does |
| --- | --- | --- |
| `GET` | `/health` | Returns `{"status": "ok"}` |
| `GET` | `/me` | Needs an access token ([how to get one](../../README.md#run-it)). Returns the user id from the token. |
| `POST` | `/households` | Creates a household, with you as its first member. Needs a verified email. |
| `GET` | `/households` | Lists the households you're in. |
| `POST` | `/households/{household_id}/members` | Adds a member by email. |
| `GET` | `/households/{household_id}/members` | Lists the members, and whether each one has signed in (`linked`). |

Interactive API docs: http://localhost:8000/docs, once the service is running.

## Run with Docker Compose

You need Docker. From the repository root:

```sh
docker compose up
```

This starts household on http://localhost:8000, with Keycloak on http://localhost:8080.

## Run without Docker (for development)

You need [uv](https://docs.astral.sh/uv/), and Keycloak running (`docker compose up keycloak` from the repository root). From this folder:

```sh
cp .env.example .env
uv sync
uv run uvicorn household.main:app --reload
```

Both ways use port 8000. If the compose service is running, stop it first with `docker compose stop household`.

## Tests and checks

```sh
uv run pytest
uv run ruff check
uv run ruff format --check
```

CI runs the same checks on every pull request.
