# household

Manages households and their members: a user creates a household and adds members, as described in the [v0 overview](../../docs/overview.md). Requests will be authenticated with Cognito access tokens ([ADR 0008](../../docs/adr/0008-cognito-replaces-identity.md)).

So far this is the walking skeleton: only the health check exists.

## Endpoints

| Method | Path | What it does |
| --- | --- | --- |
| `GET` | `/health` | Returns `{"status": "ok"}` |

Interactive API docs: http://localhost:8000/docs, once the service is running.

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
