# EventFlow backend

FastAPI application backed by PostgreSQL through SQLAlchemy and Alembic. API contract, full-stack setup, and the integration verification matrix are documented in the [repository README](../README.md).

## Local setup

From PowerShell in `backend`:

```powershell
if (-not (Test-Path .\.env)) { Copy-Item .\.env.example .\.env }
if (-not (Test-Path .\.venv312\Scripts\python.exe)) { python3.12 -m venv .venv312 }
.\.venv312\Scripts\Activate.ps1
.\.venv312\Scripts\python.exe -m pip install -r .\requirements.txt
```

Configure `DATABASE_URL`, `JWT_SECRET_KEY` (at least 32 characters), and `CORS_ORIGINS` in `.env`. Keep the file local and never commit its values. Apply the schema and start the API:

```powershell
.\.venv312\Scripts\python.exe -m alembic upgrade head
.\.venv312\Scripts\python.exe -m uvicorn app.main:app --reload
```

The API listens on `http://localhost:8000`; interactive docs are at `http://localhost:8000/docs`.

New event rows receive a unique `event_code`. Existing installations must apply the Alembic migration from `backend` with `.\.venv312\Scripts\python.exe -m alembic upgrade head`; existing events are backfilled without changing their other fields. Event listing accepts inclusive `min_price` and `max_price` bounds. Assessment-compatible routes are available under `/api`, including `/api/events/search`, `/api/events/{id}/book`, `/api/events/{id}/add-seats`, `/api/events/{id}` with `PUT`, and `/api/bookings/me`; the original routes remain available.

## API Usage Examples

The examples use JSON and the `/api` assessment-compatible prefix. Equivalent routes without `/api` are also supported. For protected requests, first log in at `POST /api/auth/login` with `{"email":"...","password":"..."}` and use the returned `access_token` as a bearer token.

### Customer registration

**POST `/api/auth/register`** — public; no authentication required. Required fields are `name`, `email`, and `password` (8–128 characters).

```json
{
  "name": "Jordan Lee",
  "email": "jordan@example.com",
  "password": "correct-horse-battery"
}
```

Success: **201 Created**, returning the user ID, name, normalized email, and `customer` role. Errors: **409 Conflict** for an existing email; **422 Unprocessable Entity** for invalid fields.

### Event creation

**POST `/api/events`** — administrator bearer token required. Required fields are `title`, `venue`, `category`, timezone-aware future `starts_at`, non-negative `ticket_price`, and positive `total_seats`. `description` and `event_code` are optional; omitted event codes are generated automatically.

```json
{
  "title": "Autumn Jazz Night",
  "description": "An evening of live jazz.",
  "venue": "Blue Note Hall, Bengaluru",
  "category": "Music",
  "starts_at": "2027-09-18T19:30:00+05:30",
  "ticket_price": "49.00",
  "total_seats": 120
}
```

Success: **201 Created**, returning the event, generated `event_code`, and initial available seats. Errors: **401 Unauthorized** for a missing or invalid token; **403 Forbidden** for a non-admin; **409 Conflict** for a duplicate supplied event code; **422 Unprocessable Entity** for invalid event data.

### Ticket booking

**POST `/api/events/{event_id}/book`** — customer bearer token required. The assessment-compatible request uses `tickets`:

```json
{
  "tickets": 2
}
```

Success: **201 Created**, returning the booking, quantity, purchase-time `ticket_price`, and computed `total_price`. Errors: **401 Unauthorized** for a missing or invalid token; **403 Forbidden** for a non-customer; **404 Not Found** for an unknown event; **409 Conflict** if the event has started or lacks seats; **422 Unprocessable Entity** for an invalid ticket count.

The original frontend route remains `POST /bookings` with `{"event_id": 123, "quantity": 2}` and the same authentication and booking rules.

## Administrative commands

```powershell
.\.venv312\Scripts\python.exe -m app.cli create-admin
.\.venv312\Scripts\python.exe -m app.cli seed-sample-events
```

Admin credentials are prompted interactively. Sample seeding is idempotent and creates only missing sample titles.

## Tests

```powershell
.\.venv312\Scripts\python.exe -m pytest -q -p no:cacheprovider
```

The normal API test fixture uses isolated in-memory SQLite. A booking concurrency test uses temporary file-backed SQLite. These are regression tests, not PostgreSQL locking verification. For PostgreSQL and browser integration steps, use a disposable development database and follow the checklist in the root README.

`DATABASE_URL` must still be present in `.env` because application settings load during test collection. The tests override the database session and do not connect to that configured PostgreSQL URL.

For API journeys against PostgreSQL without touching existing tables, run the local-only isolated-schema check from `backend`:

```powershell
$env:EVENTFLOW_TEST_DATABASE_URL = (& .\.venv312\Scripts\python.exe -c "from app.core.config import settings; print(settings.DATABASE_URL)").Trim()
.\.venv312\Scripts\python.exe .\scripts\verify_postgres_integration.py
Remove-Item Env:EVENTFLOW_TEST_DATABASE_URL
```

The runner requires a local PostgreSQL host and schema-create permission. It creates and removes only a random `eventflow_it_*` schema. It verifies authentication, admin CRUD, customer permissions, booking/cancellation, a concurrent last-seat race, invalid/expired JWTs, and a forced insert failure after seat reservation to confirm rollback. Review the [test report](../docs/test-report.md) for the latest observed results and browser-level checks that remain manual.

## Backend layout

- `app/api`: authentication, event catalog, and booking endpoints.
- `app/core`: settings, database sessions, password/JWT security, admin bootstrap, and seed CLI.
- `app/models`: user, event, and booking SQLAlchemy models.
- `alembic`: migrations.
- `tests`: model, API, security, booking, concurrency, and seed tests.
- `scripts/verify_postgres_integration.py`: local PostgreSQL API journey and last-seat concurrency check in an isolated temporary schema.
