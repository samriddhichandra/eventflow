# EventFlow

EventFlow is a full-stack event discovery and ticket booking application. Customers can register, explore events, reserve tickets, view booking history, and cancel eligible bookings. Administrators can manage the event catalog and ticket inventory.

This repository contains a FastAPI backend, a React frontend based on the supplied Stitch design, PostgreSQL persistence, and pytest coverage for the API and booking rules.

## Contents

- [Features](#features)
- [Technology](#technology)
- [Repository structure](#repository-structure)
- [Requirements](#requirements)
- [Configuration](#configuration)
- [Run locally](#run-locally)
- [Admin setup and sample events](#admin-setup-and-sample-events)
- [API overview](#api-overview)
- [Testing and verification](#testing-and-verification)
- [Integration test checklist](#integration-test-checklist)
- [Security and data safety](#security-and-data-safety)
- [Known verification boundaries](#known-verification-boundaries)

## Features

### Customer

- Register and sign in with email and password.
- Browse, search, and filter future events.
- View event details, prices, and live seat availability.
- Reserve one or more tickets, with the purchase price stored on the booking.
- View booking history and cancel an eligible booking.
- Receive restored event inventory after cancellation.

### Administrator

- Sign in to a protected event operations area.
- Create, edit, and delete events.
- Increase event capacity while preserving seats already booked.
- Review catalog counts, capacity, and availability.

The admin dashboard does not show revenue or booking totals because the backend does not expose an administrative reporting endpoint.

## Technology

| Area | Technology |
| --- | --- |
| API | Python, FastAPI, Pydantic |
| Persistence | PostgreSQL, SQLAlchemy, Alembic |
| Authentication | Password hashing and signed bearer JWTs |
| Frontend | React, React Router, Vite |
| Styling | Tailwind CSS 4 and project CSS using the Stitch design tokens |
| Landing hero | Three.js with React Three Fiber and Drei; desktop-only and lazy-loaded |
| Automated tests | pytest, FastAPI TestClient |

## Repository structure

```text
eventflow/
|-- backend/
|   |-- README.md               # backend quick start
|   |-- app/
|   |   |-- api/                 # auth, events, bookings endpoints
|   |   |-- core/                # settings, database, security, CLI, sample seeding
|   |   `-- models/              # User, Event, Booking ORM models
|   |-- alembic/versions/        # database migrations
|   |-- tests/                   # API, model, security, booking and seed tests
|   |-- .env.example
|   `-- requirements.txt
|-- frontend/
|   |-- README.md               # frontend quick start
|   |-- src/app/                 # lazy routes and access guards
|   |-- src/components/          # shared UI and skeleton components
|   |-- src/features/            # landing (scoped gloss CSS and lazy 3D hero), auth, events, bookings, admin
|   |-- src/services/            # centralized API client
|   |-- src/styles.css           # Stitch theme, layout and interaction styling
|   |-- .env.example
|   `-- package.json
`-- README.md                   # full-stack setup and verification guide
```

## Requirements

- Python 3.11 or newer.
- Node.js 20.19+ or 22.12+ (Vite 8 requirement).
- PostgreSQL with a database and role configured for EventFlow.
- Windows PowerShell commands below use `npm.cmd` to avoid PowerShell execution-policy issues with `npm.ps1`.

## Configuration

### Backend

From the repository root:

```powershell
cd .\backend
if (-not (Test-Path .\.env)) { Copy-Item .\.env.example .\.env }
```

Edit `backend/.env` and set:

```dotenv
DATABASE_URL=postgresql+psycopg://eventflow_user:YOUR_DATABASE_PASSWORD@localhost:5432/eventflow_db
JWT_SECRET_KEY=YOUR_RANDOM_SECRET_OF_AT_LEAST_32_CHARACTERS
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
CORS_ORIGINS=["http://localhost:5173"]
```

Generate a secret locally in PowerShell without printing it to the terminal:

```powershell
$bytes = New-Object byte[] 48
$rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
$rng.GetBytes($bytes)
$secret = [Convert]::ToBase64String($bytes)
Add-Content -Path .\.env -Value "`nJWT_SECRET_KEY=$secret"
```

If `JWT_SECRET_KEY` already exists in `.env`, update that entry instead of adding a duplicate. Never commit `.env` or share its contents. `DATABASE_URL` must point to the intended PostgreSQL database; it is required by application startup.

### Frontend

From the repository root:

```powershell
cd .\frontend
if (-not (Test-Path .\.env)) { Copy-Item .\.env.example .\.env }
```

Set the API origin in `frontend/.env` if needed:

```dotenv
VITE_API_URL=http://localhost:8000
```

## Run locally

### 1. Install backend dependencies and apply migrations

In a PowerShell terminal:

```powershell
cd C:\path\to\eventflow\backend
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
.\.venv\Scripts\python.exe -m alembic upgrade head
```

The PostgreSQL service and configured database must already be available.

### 2. Create an administrator and seed the catalog

Create the first administrator interactively. The CLI prompts for the password; no password is stored in source code:

```powershell
.\.venv\Scripts\python.exe -m app.cli create-admin
```

Create the 15 sample events:

```powershell
.\.venv\Scripts\python.exe -m app.cli seed-sample-events
```

The seed command is idempotent by event title. It only inserts missing sample titles, sets initial available seats equal to total seats, and does not modify bookings or other event rows. Expected first-run output is 15 created. A repeat run should report 0 created and 15 skipped.

### 3. Start the API

In a backend terminal:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

The API is available at `http://localhost:8000`; OpenAPI docs are at `http://localhost:8000/docs`.

### 4. Start the frontend

In another terminal:

```powershell
cd C:\path\to\eventflow\frontend
npm.cmd install
npm.cmd run dev
```

Open the Vite URL shown in the terminal, usually `http://localhost:5173`. Public registration creates customer accounts. Sign in with the admin credentials created through the backend CLI to use event operations.

The landing page imports `landing-gloss.css` as a route-level stylesheet. Its optional 3D venue is loaded only on desktop through a separate dynamic chunk; the initial application bundle does not include the 3D renderer.

## Admin setup and sample events

- `python -m app.cli create-admin` creates the first administrator only. It refuses to create another admin if one already exists.
- `python -m app.cli seed-sample-events` seeds 15 future events across Technology, Music, Business, Art, Sports, Education, and Food in Bengaluru, Mumbai, Delhi, Pune, Hyderabad, and Chennai.
- Both commands must be run from `backend` with the configured environment and an available database.
- Sample event dates and details are defined in `backend/app/core/seed_events.py`.

## API overview

All event and booking data is served by FastAPI. The frontend uses the following routes:

| Method | Route | Access | Purpose |
| --- | --- | --- | --- |
| POST | `/auth/register` | Public | Create a customer account (`name`, `email`, `password`) |
| POST | `/auth/login` | Public | Get a bearer token (`email`, `password`) |
| GET | `/auth/me` | Authenticated | Return the current account |
| GET | `/events` | Authenticated | List future events; supports `q`, `category`, date range, paging |
| GET | `/events?upcoming=false` | Authenticated | Include past events for catalog management |
| GET | `/events/{event_id}` | Customer | View event details |
| POST | `/events` | Admin | Create an event |
| PATCH | `/events/{event_id}` | Admin | Update event fields or capacity |
| DELETE | `/events/{event_id}` | Admin | Delete an event with no dependent bookings |
| POST | `/bookings` | Customer | Book `{event_id, quantity}` |
| GET | `/bookings` | Customer | View the current customer’s bookings |
| POST | `/bookings/{booking_id}/cancel` | Booking owner | Cancel an eligible booking and restore seats |

The booking response includes `ticket_price` captured at booking time and computed `total_price`. Booking inventory updates use a conditional database update so simultaneous requests cannot reserve more seats than are available.

## Testing and verification

### Backend automated suite

Run from `backend`:

```powershell
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
```

Latest local checks: backend pytest **56 passed** with one Starlette/httpx deprecation warning; frontend production build passed. The build reports that the optional lazy 3D hero chunk is approximately 987 KB minified. Frontend lint currently reports render-time ref writes in the separately added `src/hooks/useModal.js` (`closeRef.current` and `disabledRef.current`); this does not prevent the Vite production build.

The API tests use an isolated in-memory SQLite database through `backend/tests/conftest.py`. A separate concurrency test uses a temporary file-backed SQLite database. These tests do not connect to or mutate the configured PostgreSQL database.

The settings module still requires a syntactically valid `DATABASE_URL` in `backend/.env` at import time. The pytest fixtures replace the API database session with SQLite, so a running PostgreSQL service is not needed for the normal test suite.

Covered backend behavior includes:

- Registration, duplicate email rejection, password hashing, and customer default role.
- Successful and failed login, token claims, invalid token, and expired token rejection.
- Admin event create/update/delete and customer denial of event writes.
- Event browse/search/filter/detail behavior and input validation.
- Multi-ticket booking, historical ticket price, computed total, insufficient-seat rejection, and inventory preservation on rejection.
- Booking history ownership, seat restoration, duplicate cancellation rejection, and rejecting cancellation by another customer.
- Rejecting booking when an event has already started (the test named `test_started_event_booking_cannot_be_cancelled` exercises a booking request and expects `409`).
- Non-positive ticket quantity rejection.
- Two simultaneous requests for one remaining seat: one succeeds and one receives `409` in the SQLite concurrency test.
- Sample seed data shape, full initial inventory, existing row preservation, and idempotency.

### Frontend quality checks

Run from `frontend`:

```powershell
npm.cmd run lint
npm.cmd run build
```

These commands check lint rules and production bundling. There is no browser automation suite configured, so UI flows below still require manual verification in a running browser.

### PostgreSQL and UI integration checklist

Use a **disposable development PostgreSQL database**, not production. Start the API and frontend, then verify:

| Check | Current evidence |
| --- | --- |
| Backend API regression behavior | Automated suite passes with SQLite test databases. |
| Frontend static quality | Lint and production build pass; no browser automation suite is configured. |
| Seeded PostgreSQL event discovery | Verified against PostgreSQL at seed time through event list, upcoming filter, seven category filters, event details, and initial inventory. Database contents may since have changed. |
| Real browser registration and booking flows | Manual verification required. |
| Admin login and dashboard CRUD in browser | Manual verification required. |
| Simultaneous last-seat requests on PostgreSQL | Not covered by the SQLite concurrency test; run the disposable-PostgreSQL check below. |
| Forced mid-transaction database failure on PostgreSQL | Not separately simulated. Rejected over-capacity requests and unchanged inventory are covered by automated API tests. |

1. **Seeded event discovery:** Sign in as a customer. Confirm seeded categories and events appear. Open an event and check its date, venue, price, and live availability.
2. **Customer registration:** Use Create Account with a new email and a password of at least eight characters. Confirm the app signs in and opens event discovery. Try the same email again and confirm duplicate registration is rejected.
3. **Booking totals and restoration:** On an event with sufficient seats, book two tickets. Confirm the response/history total equals two times the captured ticket price and availability drops by two. Cancel it and confirm availability returns to its original value.
4. **Sold-out handling:** As admin, create a disposable future event with one seat. As customer, book its only seat. Confirm the UI shows sold out and a further booking attempt is rejected. Cancel the first booking and confirm the seat becomes available again.
5. **Started event and invalid quantities:** Automated API tests cover a started event (`409`) and quantities `0`/negative (`422`). For a PostgreSQL-specific check, create controlled test records in a disposable database; do not edit seeded production records to simulate past dates.
6. **Duplicate and unauthorized cancellation:** Cancel a disposable booking twice; the second request should return `409`. Sign in as a different customer and attempt cancellation; the API should return `404` without changing inventory.
7. **Admin dashboard:** Sign in with the CLI-created admin. Create a disposable event, edit its title/details, add 10 seats to an existing unbooked event, and verify the revised capacity. Confirm the edited event appears in customer discovery. Delete only an unused disposable test event.
8. **Authorization and JWT:** Confirm a customer receives `403` for event create/update/delete and cannot load admin routes. Confirm malformed/expired tokens receive `401`; automated tests cover these responses.
9. **PostgreSQL last-seat race:** Create a disposable one-seat event and two customer sessions. Submit one booking request from each at nearly the same time. Expect exactly one `201` and one `409`; verify PostgreSQL shows one booking and zero available seats.
10. **PostgreSQL rollback/inventory:** Attempt an over-capacity or invalid booking in the disposable database. Confirm the error response, no extra booking row, and unchanged inventory. Cancel an eligible booking and confirm the inventory total remains within `0..total_seats`.

For browser/API inspection, use the frontend at `http://localhost:5173` and FastAPI docs at `http://localhost:8000/docs`. Obtain customer and admin tokens through `/auth/login` when exercising endpoints directly. Do not paste tokens into source files or commit them.

## Security and data safety

- `.env` files and local database files are ignored by Git; only `.env.example` templates should be committed.
- Never put database passwords, JWT secrets, or admin credentials in source code, screenshots, test fixtures used outside local tests, or commits.
- Public registration always assigns the customer role. Create the initial administrator through the interactive CLI.
- Backend role checks are authoritative; frontend route guards are only a usability layer.
- Booking cancellation is restricted to the booking owner and restores inventory transactionally.
- Do not run destructive experiments or stress tests against production data. Use a disposable PostgreSQL database and disposable event/customer accounts.

## Known verification boundaries

- Automated API tests isolate data in SQLite. They do not prove PostgreSQL-specific locking or transaction behavior.
- The automated simultaneous-last-seat test is SQLite-based. The PostgreSQL race checklist above remains a separate integration check.
- The frontend has lint/build checks but no configured Playwright/Cypress browser suite. Registration and dashboard workflows should be checked manually against the running API.
- The seeded event records were verified in the configured PostgreSQL database when seeded; the current database contents can change as users create events or bookings.
