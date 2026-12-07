# household

Manages households and their members: a user creates a household and adds members, as described in the [v0 overview](../../docs/overview.md). Requests are authenticated with Cognito access tokens ([ADR 0008](../../docs/adr/0008-cognito-replaces-identity.md)).

So far it has the health check and `/me`.

## Endpoints

| Method | Path | What it does |
| --- | --- | --- |
| `GET` | `/health` | Returns `{"status": "ok"}` |
| `GET` | `/me` | Needs an access token. Returns the user id from the token. |

Interactive API docs: http://localhost:8000/docs, once the service is running.

## Settings

Copy `.env.example` to `.env` and fill in the values from [docs/cognito.md](../../docs/cognito.md#where-it-lives). To call `/me`, get a token as that page shows and paste it in `/docs` under **Authorize**.

## Run with Docker Compose

You need Docker. From the repository root:

```sh
docker compose up
```

This starts household on http://localhost:8000.

## Run without Docker (for development)

You need [uv](https://docs.astral.sh/uv/). From this folder:

```sh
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
