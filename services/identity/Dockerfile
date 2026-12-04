# Build stage: install the service and its dependencies into /app/.venv.
FROM python:3.15-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:0.13.7 /uv /bin/

# Compile .pyc files now so the service starts faster, copy files out of uv's
# cache instead of linking them, skip dev tools, and use the image's Python.
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_NO_DEV=1 \
    UV_PYTHON_DOWNLOADS=0

WORKDIR /app

# Dependencies first, in their own layer, so a code change doesn't reinstall them.
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    uv sync --frozen --no-install-project --no-editable

COPY . /app

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-editable

# Final stage: only what the service needs to run.
FROM python:3.15-slim

RUN groupadd -r identity && useradd --no-log-init -r -g identity identity

WORKDIR /app

COPY --from=builder /app/.venv /app/.venv
COPY alembic.ini /app/alembic.ini
COPY migrations /app/migrations

ENV PATH="/app/.venv/bin:$PATH"

USER identity

EXPOSE 8000

CMD ["uvicorn", "identity.main:app", "--host", "0.0.0.0", "--port", "8000"]
