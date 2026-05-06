# syntax=docker/dockerfile:1.7
FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv

WORKDIR /app

# libpq is needed at runtime for psycopg's binary wheel to talk to Postgres.
RUN apt-get update \
    && apt-get install -y --no-install-recommends libpq5 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:0.5 /uv /usr/local/bin/uv

# Install all groups (including `dev`) so the same image can be used for
# `docker compose up` (runtime) and `docker compose -f ... -f docker-compose.debug.yml up`
# (debugpy). For a slimmer prod image, add `--no-dev` here.
COPY pyproject.toml ./
RUN uv sync --no-install-project

COPY . .

ENV PATH="/opt/venv/bin:${PATH}" \
    DJANGO_DEBUG=0 \
    DJANGO_ALLOWED_HOSTS=*

EXPOSE 8000

CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py seed_projects && python manage.py runserver 0.0.0.0:8000"]
