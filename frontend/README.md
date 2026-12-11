# EventFlow frontend

React application built around the supplied Stitch screens and Architectural Daylight design tokens. The Stitch exports remain in `stitch_eventflow_ticketing_platform/` as the design source.

## Run locally

1. Create `frontend/.env` from `.env.example` and set `VITE_API_URL` if the backend is not on `http://localhost:8000`.
2. Install packages and start Vite:

   ```powershell
   npm.cmd install
   npm.cmd run dev
   ```

3. Start FastAPI from `backend`:

   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
   ```

   Set `JWT_SECRET_KEY` in `backend/.env` to a random secret of at least 32 characters. Set `CORS_ORIGINS` to the frontend origin when it differs from `http://localhost:5173`.

4. Create the first administrator from `backend` with `python -m app.cli create-admin`. Public registration always creates a customer account.

## Commands

```powershell
npm.cmd run lint
npm.cmd run build
npm.cmd run preview
```

## Structure

- `src/app`: lazy route definitions and access guards.
- `src/components`: shared navigation, feedback, confirmation and event card UI.
- `src/features`: auth, event discovery/checkout, customer bookings and admin operations.
- `src/services`: shared fetch client with bearer token and API error handling.
- `src/styles.css`: Tailwind v4 setup and the Stitch design tokens/components.

The admin dashboard intentionally reports catalog counts and seat occupancy. The backend has no administrative booking/revenue reporting endpoint, so the UI does not fabricate revenue totals.
