# identity

Registers users, checks their password at login and issues signed access tokens (JWT). Other services verify those tokens on their own, with the public key this service publishes. [ADR 0007](../../docs/adr/0007-service-trust.md) explains why.

This service was built to learn how an identity provider works. In production, a managed one (such as Amazon Cognito, Auth0 or Keycloak) is the usual choice.

## Endpoints

| Method | Path | What it does |
| --- | --- | --- |
| `GET` | `/health` | Returns `{"status": "ok"}` |
| `POST` | `/users` | Registers a user (`email`, `password`, `name`) |
| `POST` | `/auth/login` | Checks `email` and `password`, returns an access token valid for 60 minutes |
| `GET` | `/.well-known/jwks.json` | Publishes the public key that verifies the tokens |

Interactive API docs: http://localhost:8000/docs, once the service is running.

## Setup

You need Docker and [uv](https://docs.astral.sh/uv/).

Each machine has its own signing key. Create it once, from this folder:

```sh
mkdir -p keys
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out keys/private.pem
chmod 600 keys/private.pem
```

`keys/` is ignored by git and never copied into the Docker image.

## Run with Docker Compose

```sh
docker compose up
```

This starts the database, runs the migrations, then starts the service on http://localhost:8000.

On Docker Engine for Linux (without Docker Desktop), the container can't read a key with mode `600` owned by your user. For local development, run `chmod 644 keys/private.pem`.

## Run without Docker (for development)

From this folder:

```sh
cp .env.example .env
uv sync
docker compose up -d identity-db
uv run alembic upgrade head
uv run uvicorn identity.main:app --reload
```

Both ways use port 8000. If the compose service is running, stop it first with `docker compose stop identity`.

## Configuration

| Variable | What it is |
| --- | --- |
| `IDENTITY_DATABASE_URL` | Postgres connection URL (`postgresql+asyncpg://...`) |
| `IDENTITY_PRIVATE_KEY_PATH` | Path to the RSA private key that signs the tokens |

Values come from environment variables or from a `.env` file in this folder. Migrations only need `IDENTITY_DATABASE_URL`.

## Tests and lint

Docker must be running: the tests start their own Postgres in a container.

```sh
uv run pytest
uv run ruff check .
uv run ruff format --check .
```
