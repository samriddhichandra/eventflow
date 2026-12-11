# EventFlow frontend

React single-page application using React Router, Vite, and Tailwind CSS 4. It includes the public landing and sign-in pages, customer event discovery and booking history, and the protected admin event catalog.

For complete PostgreSQL, backend, security, and integration-test instructions, see the [repository README](../README.md).

## Start the frontend

From PowerShell in `frontend`:

```powershell
if (-not (Test-Path .\.env)) { Copy-Item .\.env.example .\.env }
npm.cmd install
npm.cmd run dev
```

By default, Vite is served at `http://localhost:5173`, and the API URL is `http://localhost:8000`. Set `VITE_API_URL` in `frontend/.env` if the backend uses another origin. The backend must be running with a configured database, CORS origin, and JWT secret for authentication and API-backed screens.

## Checks

```powershell
npm.cmd run lint
npm.cmd run build
npm.cmd run preview
```

Lint and build are automated checks. The project does not currently include a browser automation suite; customer and admin flows require manual verification against a running backend.

## Source layout

- `src/app`: route definitions, lazy loading, and customer/admin access guards.
- `src/components`: shared layout, feedback, confirmation, event cards, and skeleton loaders.
- `src/features/landing`: public marketing landing page.
- `src/features/landing/landing-gloss.css`: page-scoped glass, lighting, and surface overrides, imported by the lazy landing page.
- `src/features/landing/EventHero3D.tsx`: optional desktop-only 3D hero scene, lazy-loaded by the landing page; its Three.js chunk is separate from the initial app bundle.
- `src/features/auth`: registration, login, session context, and sign-in screen.
- `src/features/events`: discovery, event details, and event API service.
- `src/features/bookings`: booking history and cancellation.
- `src/features/admin`: event management forms and dashboard.
- `src/services`: centralized fetch client, bearer auth, and API errors.
- `src/styles.css`: Stitch palette, responsive layouts, motion, and component styling.
