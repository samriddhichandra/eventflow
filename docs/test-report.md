# EventFlow test report

**Last run:** 2026-12-12
**Scope:** Python 3.12.10 `.venv312`, backend pytest, and isolated PostgreSQL API integration. No browser automation suite is configured.

## Results

| Check | Result | Notes |
| --- | --- | --- |
| Python environment/imports | **Passed** | Python 3.12.10; FastAPI 0.167.0, Pydantic 2.14.4, pydantic-core 2.50.5, SQLAlchemy 2.1.10, Alembic 1.20.1, pytest 9.2.0, websockets 17.4. |
| Dependency consistency | **Passed** | `pip check`: no broken requirements. Imports passed with warnings treated as errors. |
| Alembic migration | **Passed** | `upgrade head` applied `6c8f4a2d91be`; `alembic current` reports head. Configured target was local `eventflow_db`; existing events were backfilled with event codes. |
| Backend pytest suite | **61 passed** | Uses isolated in-memory SQLite; the concurrency test uses temporary file-backed SQLite. One Starlette/httpx deprecation warning is emitted. |
| PostgreSQL API journey | **Passed** | Ran against local `eventflow_db` using a unique temporary schema. The runner removed its schema afterward. Existing public tables and rows were not used. |
| PostgreSQL last-seat race | **Passed** | Two concurrent requests for one available seat returned one `201` and one `409`; the schema contained one booking and zero remaining seats. |
| PostgreSQL rollback/inventory | **Passed** | Over-capacity booking returned `409` without changing inventory. An injected booking insert failure after inventory decrement returned `500`; inventory stayed unchanged and no booking row remained. |
| Frontend ESLint | **Passed** | `npm.cmd run lint`; modal refs update in `useLayoutEffect`, not during render. |
| Frontend production build | **Passed with chunk warning** | Vite emits the optional lazy 3D hero as a separate chunk of 987.21 KB minified (266.11 KB gzip). |
| Git whitespace check | **Passed** | `git diff --check`. |

The previous 2026-12-11 results remain as historical baseline in the root README. This pass used the existing clean Python 3.12.10 `.venv312`; the original Python 3.15 `.venv` was left untouched. The pinned requirements installed without changing versions. The event-code migration is additive and backfills existing rows.

## Covered API journeys

- Customer registration, customer login, administrator login, and `/auth/me` role results.
- Admin event create, edit/capacity increase, and delete; customer event create denied with `403`.
- Event code generation/uniqueness, inclusive API price bounds, `/api` route compatibility, PUT updates, and dedicated add-seats behavior are covered by passing tests.
- Customer event list/category filtering and event details.
- Multi-ticket booking total, customer booking history, cancellation ownership, duplicate cancellation, and seat restoration.
- Invalid quantities (`422`), started event booking (`409`), over-capacity booking (`409`), invalid JWT (`401`), and expired JWT (`401`).
- PostgreSQL concurrent last-seat requests, with inventory and booking row counts checked afterward.
- PostgreSQL transaction rollback after a temporary trigger forced a booking insert failure after inventory reservation; the request failed and both seat inventory and booking rows were verified unchanged. The trigger/function existed only in the temporary schema and were removed before schema cleanup.

The SQLite test suite additionally covers models, password hashing, duplicate registration, event validation, CORS, seed idempotency, and isolated concurrency behavior.

## Manual browser testing — completed

Manual end-to-end testing was completed using the running React frontend, FastAPI backend, and PostgreSQL database.

The following user journeys and administrative workflows were verified through the browser:

| Test area | Verification | Result |
|---|---|---|
| Customer registration | Register a new customer account | PASS |
| Customer authentication | Log in and verify authenticated session | PASS |
| Admin authentication | Log in using the admin account | PASS |
| Event discovery | Browse events, pagination, and event details | PASS |
| Event filtering | Apply category and price filters | PASS |
| Ticket booking | Book multiple tickets and verify booking details and total | PASS |
| Booking history | View the customer's booking history | PASS |
| Booking cancellation | Cancel an eligible booking | PASS |
| Admin event management | Create, update, and delete events | PASS |
| Seat management | Add seats to an existing event | PASS |
| Role-based access | Verify customers cannot access admin-only operations | PASS |
| Event-start restriction | Verify booking is disabled after an event starts, including after refreshing the page | PASS |

**Testing method:** Manual browser testing with the local application running.

**Automation note:** These browser checks were performed manually. No automated browser-testing framework (such as Playwright or Selenium) is configured in this project.

**Result:** All listed manual browser checks passed.

## TDD Evidence

This records one genuine red-green TDD cycle; it does not claim that the entire project was developed with historical TDD.

- **Business rule:** Registration rejects email addresses with consecutive dots in the local part.
- **RED:** `test_register_rejects_email_with_consecutive_dots` failed because the API returned `201` instead of the expected `422`.
- **RED commit:** `b10f9a9` — `test: add consecutive-dot email validation case`.
- **GREEN:** The registration validator was updated to reject consecutive dots. The focused test passed and verified that no user account was created.
- **GREEN commit:** `59f2932` — `fix: reject consecutive dots in registration emails`.
- **Regression suite:** 62 backend tests passed, with one existing Starlette/httpx deprecation warning.
- **Evidence files:** `backend/tdd-red-email-validation.txt` and `backend/tdd-green-email-validation.txt`.
