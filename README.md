# Project Portfolio

A small Django + Django REST Framework web app for showcasing personal or
professional projects. The backend exposes a JSON REST API; the frontend is
a vanilla HTML/JS page that fetches and displays the projects with live
filtering, sorting, search and pagination.

## Stack

| Layer    | Tech                                                                |
| -------- | ------------------------------------------------------------------- |
| Backend  | Django 5, Django REST Framework, django-filter                      |
| Database | PostgreSQL 16 (when running via Docker); SQLite fallback for local  |
| Frontend | Bootstrap 5 + [htmx](https://htmx.org) (no custom JS)               |
| Auth     | DRF Token authentication (`/api/auth/token/`)                       |
| Testing  | pytest + pytest-django (unit and integration markers)               |
| Tooling  | [uv](https://docs.astral.sh/uv/), Docker + Docker Compose           |

## Project layout

```
.
├── manage.py
├── pyproject.toml              # uv-managed deps + pytest config
├── portfolio/                  # Django project (settings, root urls, wsgi/asgi)
├── projects/                   # Django app
│   ├── models.py / serializers.py / filters.py / views.py / urls.py / admin.py
│   ├── management/commands/seed_projects.py
│   ├── templates/projects/_card_list.html   # htmx fragment template
│   └── tests/                  # pytest suite
│       ├── conftest.py
│       ├── test_models.py        # unit
│       ├── test_serializers.py   # unit
│       ├── test_filters.py       # integration
│       ├── test_api.py           # integration (JSON API)
│       └── test_partial.py       # integration (htmx fragment)
├── frontend/                   # index.html (Bootstrap + htmx)
├── Dockerfile
└── docker-compose.yml          # web (Django) + db (Postgres) on the `portfolio-net` network
```

## Quick start (uv)

Prereqs: [uv](https://docs.astral.sh/uv/) and Python ≥ 3.13.

```bash
uv sync                              # create .venv and install dependencies
uv run python manage.py migrate
uv run python manage.py seed_projects
uv run python manage.py runserver
```

Then open <http://127.0.0.1:8000/>.

To create an admin user (also usable for token auth):

```bash
uv run python manage.py createsuperuser
```

Run the test suite:

```bash
uv run pytest                  # all tests
uv run pytest -m unit          # unit tests only
uv run pytest -m integration   # integration tests only
```

## Quick start (Docker + Postgres)

```bash
docker compose up --build
```

This brings up two services on a dedicated `portfolio-net` bridge network:

- **`db`** — `postgres:16-alpine`, with a `pg_isready` healthcheck and a
  named volume (`postgres_data`) for persistence.
- **`web`** — the Django app, which `depends_on` `db` being healthy and
  connects via `POSTGRES_HOST=db`. Container startup runs `migrate` and
  `seed_projects` automatically.

The app is available at <http://127.0.0.1:8000/>. Override defaults via
env vars (or a `.env` file in the project root):

```bash
POSTGRES_DB=portfolio
POSTGRES_USER=portfolio
POSTGRES_PASSWORD=portfolio
```

## Tests

Tests live in `projects/tests/` and are managed with `pytest` +
`pytest-django` (configured in `[tool.pytest.ini_options]` of
`pyproject.toml`). They are split by scope using markers:

| Marker        | What it covers                                                 | Files                                                                       |
| ------------- | -------------------------------------------------------------- | --------------------------------------------------------------------------- |
| `unit`        | Pure-Python logic on the model and serializer (no DB, no HTTP) | `test_models.py`, `test_serializers.py`                                     |
| `integration` | ORM filtering, JSON API, htmx fragments, page templates        | `test_filters.py`, `test_api.py`, `test_partial.py`, `test_pages.py`        |

Shared fixtures (`api_client`, `auth_client`, `user`, `sample_projects`)
are defined in `conftest.py`.

## Data model

A single `Project` entity:

| Field          | Type      | Notes                                              |
| -------------- | --------- | -------------------------------------------------- |
| `id`           | int       | Auto primary key                                   |
| `name`         | string    | Required                                           |
| `description`  | text      | Optional                                           |
| `technologies` | string    | Comma-separated (e.g. `Django, PostgreSQL, React`) |
| `start_date`   | date      | Required                                           |
| `end_date`     | date      | Optional — empty means "ongoing"                   |
| `created_at`   | datetime  | Auto                                               |
| `updated_at`   | datetime  | Auto                                               |

The serializer also exposes a derived `technology_list` (parsed from
`technologies`) for convenient frontend rendering.

## REST API

Base URL: `/api/`.

| Method | Path                  | Purpose                | Auth          |
| ------ | --------------------- | ---------------------- | ------------- |
| GET    | `/api/projects/`      | List projects          | Public        |
| GET    | `/api/projects/{id}/` | Retrieve one project   | Public        |
| POST   | `/api/projects/`      | Create a project       | Token/session |
| PUT    | `/api/projects/{id}/` | Replace a project      | Token/session |
| PATCH  | `/api/projects/{id}/` | Partial update         | Token/session |
| DELETE | `/api/projects/{id}/` | Delete a project       | Token/session |
| POST   | `/api/auth/token/`    | Obtain auth token      | Public        |

### Filtering, search, sorting, pagination

Query parameters supported on `GET /api/projects/`:

| Parameter            | Effect                                           |
| -------------------- | ------------------------------------------------ |
| `search`             | Substring search over name/description/tech     |
| `name`               | Substring filter on `name`                       |
| `technology`         | Substring filter on `technologies`               |
| `start_date_after`   | `start_date >= YYYY-MM-DD`                       |
| `start_date_before`  | `start_date <= YYYY-MM-DD`                       |
| `end_date_after`     | `end_date >= YYYY-MM-DD`                         |
| `end_date_before`    | `end_date <= YYYY-MM-DD`                         |
| `ordering`           | One of `name`, `-name`, `start_date`, `-start_date`, `end_date`, `-end_date`, `created_at`, `-created_at` |
| `page`               | Page number (10 per page)                        |

### Examples

```bash
# List all (paginated)
curl http://127.0.0.1:8000/api/projects/

# Filter by tech, sort by start date ascending
curl 'http://127.0.0.1:8000/api/projects/?technology=Django&ordering=start_date'

# Search, only ongoing
curl 'http://127.0.0.1:8000/api/projects/?search=ML'

# Retrieve one
curl http://127.0.0.1:8000/api/projects/1/

# Authenticated create
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/api/auth/token/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"<user>","password":"<pass>"}' | python -c 'import sys,json;print(json.load(sys.stdin)["token"])')

curl -X POST http://127.0.0.1:8000/api/projects/ \
  -H "Authorization: Token $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"New Thing","description":"...","technologies":"Go, Redis","start_date":"2025-01-01"}'

# Authenticated delete
curl -X DELETE http://127.0.0.1:8000/api/projects/1/ \
  -H "Authorization: Token $TOKEN"
```

## Frontend

### Vanilla-JS

A vanilla-JavaScript implementation of the same UI is
available at <http://127.0.0.1:8000/>. It loads
[frontend/projects.js](frontend/projects.js), calls `/api/projects/`
directly, and renders the cards client-side. Both pages share the
Bootstrap layout and back-end API; only the data-fetching strategy
differs.


## Configuration

Environment variables:

| Variable                | Default                                  |
| ----------------------- | ---------------------------------------- |
| `DJANGO_DEBUG`          | `1`                                      |
| `DJANGO_SECRET_KEY`     | dev-only fallback                        |
| `DJANGO_ALLOWED_HOSTS`  | `*`                                      |
| `POSTGRES_HOST`         | unset → use SQLite; set → use Postgres   |
| `POSTGRES_PORT`         | `5432`                                   |
| `POSTGRES_DB`           | `portfolio`                              |
| `POSTGRES_USER`         | `portfolio`                              |
| `POSTGRES_PASSWORD`     | `portfolio`                              |

For production, set a real `DJANGO_SECRET_KEY`, set `DJANGO_DEBUG=0`,
restrict `DJANGO_ALLOWED_HOSTS`, and put the app behind a real WSGI/ASGI
server (gunicorn/uvicorn) and a reverse proxy that serves
`python manage.py collectstatic` output.
