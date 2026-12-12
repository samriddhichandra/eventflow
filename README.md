# EventFlow

EventFlow is a full-stack event discovery and ticket booking application. Customers can register, explore events, reserve tickets, view booking history, and cancel eligible bookings. Administrators can manage the event catalog and ticket inventory.

This repository contains a FastAPI backend, a React frontend, PostgreSQL persistence, and pytest coverage for the API and booking rules.

## Contents

- [Features](#features)
- [Demo Video](#demo-video)
- [Technology](#technology)
- [Repository structure](#repository-structure)
- [Requirements](#requirements)
- [Configuration](#configuration)
- [Run locally](#run-locally)
- [Admin setup and sample events](#admin-setup-and-sample-events)
- [API overview](#api-overview)
- [Testing and verification](#testing-and-verification)
- [Test report](docs/test-report.md)
- [My AI Usage](#my-ai-usage)
- [AI usage submission](AI_USAGE.md)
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

## Demo Video

This walkthrough shows event discovery, ticket booking, booking history, and the administrator event screens.

[Watch the video in the repository](demo/Untitled%20design.mp4) · [Watch on Google Drive](https://drive.google.com/file/d/1idT4L-omHrbdpA7PsS5wawP-vrod9sMY/view?usp=sharing) · [View all screenshots](demo/README.md)

<p align="center">
  <img src="demo/Screenshot%202026-12-11%20195511.png" alt="EventFlow landing page" width="32%" />
  <img src="demo/Screenshot%202026-12-11%20195604.png" alt="EventFlow event browsing" width="32%" />
  <img src="demo/Screenshot%202026-12-11%20200810.png" alt="EventFlow booking flow" width="32%" />
</p>

## Technology

| Area            | Technology                                                             |
| --------------- | ---------------------------------------------------------------------- |
| API             | Python, FastAPI, Pydantic                                              |
| Persistence     | PostgreSQL, SQLAlchemy, Alembic                                        |
| Authentication  | Password hashing and signed bearer JWTs                                |
| Frontend        | React, React Router, Vite                                              |
| Styling         | Tailwind CSS 4 and project CSS using the Stitch design tokens          |
| Landing hero    | Three.js with React Three Fiber and Drei; desktop-only and lazy-loaded |
| Automated tests | pytest, FastAPI TestClient                                             |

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

- Python 3.12 (verified with Python 3.12.10).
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
if (-not (Test-Path .\.venv312\Scripts\python.exe)) { python3.12 -m venv .venv312 }
.\.venv312\Scripts\Activate.ps1
.\.venv312\Scripts\python.exe -m pip install -r .\requirements.txt
.\.venv312\Scripts\python.exe -m alembic upgrade head
```

The PostgreSQL service and configured database must already be available.

### 2. Create an administrator and seed the catalog

Create the first administrator interactively. The CLI prompts for the password; no password is stored in source code:

```powershell
.\.venv312\Scripts\python.exe -m app.cli create-admin
```

Create the 15 sample events:

```powershell
.\.venv312\Scripts\python.exe -m app.cli seed-sample-events
```

The seed command is idempotent by event title. It only inserts missing sample titles, sets initial available seats equal to total seats, and does not modify bookings or other event rows. Expected first-run output is 15 created. A repeat run should report 0 created and 15 skipped.

### 3. Start the API

In a backend terminal:

```powershell
.\.venv312\Scripts\python.exe -m uvicorn app.main:app --reload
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

| Method | Route                             | Access        | Purpose                                                              |
| ------ | --------------------------------- | ------------- | -------------------------------------------------------------------- |
| POST   | `/auth/register`                | Public        | Create a customer account (`name`, `email`, `password`)        |
| POST   | `/auth/login`                   | Public        | Get a bearer token (`email`, `password`)                         |
| GET    | `/auth/me`                      | Authenticated | Return the current account                                           |
| GET    | `/events`                       | Authenticated | List future events; supports `q`, `category`, date range, price range, paging |
| GET    | `/events/search`                | Authenticated | Search events with the same filters as `/events` |
| GET    | `/events?upcoming=false`        | Authenticated | Include past events for catalog management                           |
| GET    | `/events/{event_id}`            | Customer      | View event details                                                   |
| POST   | `/events`                       | Admin         | Create an event                                                      |
| PATCH/PUT | `/events/{event_id}`         | Admin         | Update event fields or capacity                                      |
| DELETE | `/events/{event_id}`            | Admin         | Delete an event with no dependent bookings                           |
| POST   | `/events/{event_id}/add-seats`  | Admin         | Add `{ "seats": n }` to total and available capacity                |
| POST   | `/bookings`                     | Customer      | Book `{event_id, quantity}`                                        |
| GET    | `/bookings`                     | Customer      | View the current customer’s bookings                                |
| POST   | `/events/{event_id}/book`       | Customer      | Assessment alias; book `{ "tickets": n }`                           |
| GET    | `/bookings/me`                  | Customer      | Assessment alias for the current customer’s bookings                 |
| POST   | `/bookings/{booking_id}/cancel` | Booking owner | Cancel an eligible booking and restore seats                         |

The assessment-compatible routes are also available under the `/api` prefix. New events receive a unique `event_code`; existing rows are backfilled by the migration. Search price bounds are inclusive and validated so `min_price` cannot exceed `max_price`.

The booking response includes `ticket_price` captured at booking time and computed `total_price`. Booking inventory updates use a conditional database update so simultaneous requests cannot reserve more seats than are available.

## Testing and verification

### Backend automated suite

Run from `backend`:

```powershell
.\.venv312\Scripts\python.exe -m pytest -q -p no:cacheprovider
```

Latest recorded verification (2026-12-12): backend pytest **61 passed** with one Starlette/httpx deprecation warning; the PostgreSQL isolated-schema API journey, last-seat race, and rollback check passed; frontend lint passed; and the production build passed with a chunk-size warning. Details are in [the test report](docs/test-report.md).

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

The latest recorded lint and production build both passed. The build reports that the optional lazy 3D hero chunk is 987.21 KB minified (266.11 KB gzip). No automated browser suite such as Playwright or Selenium is configured. Manual browser testing was completed, and all listed checks passed; see [the test report](docs/test-report.md).

### PostgreSQL isolated-schema integration run

The optional runner exercises the API using a random temporary schema on a **local** PostgreSQL server. It refuses non-local hosts, never uses the public schema, and drops only its own generated `eventflow_it_*` schema.

From `backend` in PowerShell:

```powershell
$env:EVENTFLOW_TEST_DATABASE_URL = (& .\.venv312\Scripts\python.exe -c "from app.core.config import settings; print(settings.DATABASE_URL)").Trim()
.\.venv312\Scripts\python.exe .\scripts\verify_postgres_integration.py
Remove-Item Env:EVENTFLOW_TEST_DATABASE_URL
```

The configured PostgreSQL role needs permission to create schemas in this local database. The command creates no tables in `public`; credentials are read from the process environment and are not printed by the script.

The runner currently verifies API-level journeys, including customer registration/login, admin login and event CRUD, customer authorization denial, event list/category/detail, booking total/history, owner-only cancellation, duplicate cancellation, seat restoration, started-event and invalid-quantity rejection, rejected-booking rollback, invalid/expired JWTs, a forced database insert failure after inventory decrement, and a simultaneous last-seat booking race. The forced failure returns `500`; after rollback, the test confirms inventory is unchanged and no booking row exists.

### PostgreSQL and UI integration checklist

The table summarizes the latest recorded verification. Use a **disposable development PostgreSQL database**, not production, for any repeat checks.

| Check                                                 | Current evidence                                                                                                                                                                      |
| ----------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Backend API regression behavior                       | 61 automated tests passed with SQLite test databases on 2026-12-12.                                                                                                                  |
| Frontend static quality                               | Lint passed; production build passed with an optional 3D chunk warning (987.21 KB minified, 266.11 KB gzip). No automated browser suite is configured.                               |
| Seeded PostgreSQL event discovery                     | Historical seed-time verification: event list, upcoming filter, seven category filters, event details, and initial inventory. Database contents may since have changed.             |
| Real browser registration and booking flows           | Manual browser checks completed; all listed checks passed.                                                                                                                           |
| Admin login and dashboard CRUD in browser             | Manual browser checks completed; all listed checks passed.                                                                                                                           |
| Simultaneous last-seat requests on PostgreSQL         | Verified by the isolated-schema runner: one `201`, one `409`, one booking, zero remaining seats.                                                                                  |
| Forced mid-transaction database failure on PostgreSQL | Verified by injected booking insert failure: `500`, unchanged inventory, and no booking row after rollback.                                                                         |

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

## My AI Usage

AI-assisted development tools were used throughout EventFlow implementation:

- **OpenAI Codex:** Assisted with repository inspection, backend and frontend implementation, API integration, test development, debugging, and documentation.
- **ChatGPT:** Used for technical guidance, architecture discussions, understanding implementation choices, debugging, test planning, and reviewing development steps.
- **Claude:** Assisted with development of the 3D visual experience used on the landing page.
- **Google Stitch:** Used to explore and generate initial UI/UX design concepts that informed the React frontend.

AI assistance was used as a development aid, not as a substitute for verification. Generated and suggested changes were reviewed and integrated during development. Backend tests, PostgreSQL integration checks, frontend linting, and production builds were used to validate the application. Verification boundaries and outstanding browser checks are documented in [the test report](docs/test-report.md).

See [AI_USAGE.md](AI_USAGE.md) for details about tool contributions and record types. Redacted Codex rollout snapshots were created but are not included in this repository. Available ChatGPT notes are a summary, and the Claude file contains original prompts rather than full conversations. The Google Stitch prompt is referenced above; no complete AI conversation exports are included. Missing history has not been reconstructed. The existing feature commits do not establish a test-first sequence, so this README does not claim historical TDD evidence.

### Google Stitch prompt

The following is the prompt provided to Google Stitch for the initial EventFlow design. It describes design goals and prototype flows; it is not a record of Stitch's generated output.

<details>
<summary>View the original prompt</summary>

```text
Role & Objective: Act as a Principal Product Designer and Design Systems Engineer. Design a production-grade, responsive web application called EventFlow—an event discovery and ticket booking platform. Build this as a real, working software product (not a marketing landing page) with connected prototype flows across all screens.
Visual Direction & Design System ("Architectural Daylight"):


Aesthetic: Editorial gallery meets modern ticketing precision (inspired by Stripe Press, Kinfolk, and Luma). Clean, tactile, confident, and bright.

Color Palette (Strict Adherence):


Canvas Background: Crisp Alabaster (#FBFBF9)

Elevated Surfaces (Cards, Modals, Inputs): Pure White (#FFFFFF) with 1px solid #E6E4DF hairline borders

Primary Text & Headings: Deep Espresso Charcoal (#18181B)

Secondary Text & Metadata: Warm Slate (#52525B)

Primary Accent (CTAs, Active States): Burnt Terracotta / Vermilion (#D94E34) with crisp white text

Secondary Highlight / Tags: Soft Sand (#F3EFEA) and Sage Green (#15803D on #DCFCE7) for "Confirmed" or "Available" badges

Typography: Plus Jakarta Sans for crisp geometric headings (-0.02em tracking) paired with Inter for UI controls, body copy, and tabular numerals (tabular-nums) for prices, dates, and seat counts.

Geometry & Elevation: 12px border-radius on cards and modals, 8px on buttons and inputs. Rely on crisp 1px borders and subtle tonal shifts rather than heavy drop shadows.
Connected Screens & Functional Requirements (1440px Desktop-First, Mobile Responsive):
1. Explore Events / Main Dashboard


Navigation: Slim 64px sticky top bar (#FFFFFF with bottom border) featuring the EventFlow geometric wordmark, Explore, My Bookings, a quick-switch Admin View toggle, and a user profile avatar dropdown.

Hero & Discovery Bar: Compact, utilitarian header titled “Find your next experience.” paired with a unified search bar (Search by event, venue, or city) and inline Date Range and Price Range popover filters.

Category Filter Bar: Horizontal pill selectors (All Events, Technology, Music, Business, Art, Sports) using Soft Sand fills and Espresso active states.

Event Grid: 3-column responsive card grid. Each card includes: 16:9 event photography, category tag, bold event title, date/time, venue location, ticket price, live seat counter (e.g., "14 seats left"), and a full-width View Details button.

System States: Include toggleable or visible examples of Skeleton Loading, Zero-Results Empty State (with a "Reset Filters" CTA), and a Sold Out card state (muted image, disabled button, "Sold Out" badge).
2. Event Details & Checkout Flow


Layout: 2-column asymmetric layout (65% event details / 35% sticky booking card).

Left Column: High-resolution 21:9 cover banner, event title, organizer info, structured metadata block (Date, Time, Venue address), and clean multi-paragraph event overview.

Right Column (Sticky Ticket Box): Ticket tier display, interactive - / + quantity stepper (capped at remaining seats), itemized subtotal/fee breakdown, real-time remaining seat indicator, and primary Terracotta Book Tickets CTA.

Interactive States: Clicking Book Tickets opens a Booking Summary Confirmation Modal, which transitions upon confirmation into a tactile Ticket Receipt / Success State featuring a dashed tear-line divider, unique booking reference ID, and a View in My Bookings button.
3. Authentication (Login & Sign Up)


Layout: Centered 420px elevated card on the Alabaster canvas with subtle geometric branding.

Features: Seamless tab or link toggle between Sign In and Create Account. Include Full Name (registration), Email, and Password fields with show/hide toggle, inline field-level validation states (e.g., invalid email format, password strength), and clear submit states.
4. My Bookings (Attendee Portal)


Layout: Clean tabbed interface separating Upcoming and Past bookings.

Booking Cards: Horizontal ticket-style rows displaying event thumbnail, title, date/venue, monospace Booking Reference (e.g., #EF-8492), ticket quantity, total paid, status pill (Confirmed, Cancelled, Completed), and a secondary Cancel Booking button.

Cancellation Flow: Clicking Cancel Booking triggers a destructive confirmation dialog warning about seat release before updating the status pill to Cancelled.
5. Admin Dashboard (Event Operations)


Header & Metrics: Compact KPI strip (Total Active Events, Tickets Sold, Gross Revenue, Avg. Occupancy) + primary + Create Event CTA.

Event Management Table: Searchable, filterable data table with columns for Event Name & Code, Category, Date & Venue, Price, Seat Capacity (visual progress bar + numeric count), Status Badge, and Actions (+ Add Seats quick popover, Edit, Delete).

Create / Edit Event Drawer or Modal: Structured form with Event Name, Unique Event Code (auto-formatted uppercase), Category dropdown, Venue, Date/Time picker, Ticket Price, and Total Seats, complete with inline validation and toast notifications for success/error feedback.
Content & Prototyping Rules:


Populate all screens with realistic, domain-authentic sample events (e.g., Systems Architecture Summit, Kyoto Jazz Quartet Live, Modernist Ceramics Workshop)—zero Lorem Ipsum and zero fake marketing testimonials.

Wire interactive prototype connections between the Top Nav, Event Cards → Event Details → Confirmation Modal → My Bookings, Auth screens, and the Admin Dashboard.
```

</details>

## Known verification boundaries

- Automated API tests isolate data in SQLite. They do not prove PostgreSQL-specific locking or transaction behavior.
- PostgreSQL locking and transaction behavior has also been exercised by the isolated-schema API runner; the ordinary pytest concurrency test remains SQLite-based.
- The frontend has lint/build checks but no configured Playwright/Selenium browser suite. The latest reported manual browser checks are complete and passed; see [the test report](docs/test-report.md).
- The seeded event records were verified in the configured PostgreSQL database when seeded; the current database contents can change as users create events or bookings.
