# EventFlow backend

FastAPI application backed by PostgreSQL through SQLAlchemy and Alembic. API contract, full-stack setup, and the integration verification matrix are documented in the [repository README](../README.md).

## Local setup

From PowerShell in `backend`:

```powershell
if (-not (Test-Path .\.env)) { Copy-Item .\.env.example .\.env }
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
```

Configure `DATABASE_URL`, `JWT_SECRET_KEY` (at least 32 characters), and `CORS_ORIGINS` in `.env`. Keep the file local and never commit its values. Apply the schema and start the API:

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

The API listens on `http://localhost:8000`; interactive docs are at `http://localhost:8000/docs`.

## Administrative commands

```powershell
.\.venv\Scripts\python.exe -m app.cli create-admin
.\.venv\Scripts\python.exe -m app.cli seed-sample-events
```

Admin credentials are prompted interactively. Sample seeding is idempotent and creates only missing sample titles.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
```

The normal API test fixture uses isolated in-memory SQLite. A booking concurrency test uses temporary file-backed SQLite. These are regression tests, not PostgreSQL locking verification. For PostgreSQL and browser integration steps, use a disposable development database and follow the checklist in the root README.

`DATABASE_URL` must still be present in `.env` because application settings load during test collection. The tests override the database session and do not connect to that configured PostgreSQL URL.

## Backend layout

- `app/api`: authentication, event catalog, and booking endpoints.
- `app/core`: settings, database sessions, password/JWT security, admin bootstrap, and seed CLI.
- `app/models`: user, event, and booking SQLAlchemy models.
- `alembic`: migrations.
- `tests`: model, API, security, booking, concurrency, and seed tests.
