# Resume point (Thu Nov 26, backend DONE): frontend

**Backend is feature-complete** (auth, places, favorites, routes; checked live Nov 26). Remaining: the React frontend, README polish, clean-clone test. Project must finish Fri Nov 27; weekend = presentation only.

## Frontend plan (Vite + React + React Router + Leaflet in `frontend/`)
- **Thu Nov 26 (3 h):** scaffold, Router, Leaflet map with markers from `GET /places` (+ OSM attribution), Login page + token handling (Bearer header; API at http://localhost:8000, CORS allows :5173).
- **Fri Nov 27 (4 h):** favorite button + Favorites page, route builder (select 2-5, `POST /routes`), draw the leg geometry (GeoJSON LineString, lng/lat order), steps, total time; README; clean `docker compose up` test.
- Cut order if short: steps display, then the Favorites page. Never drop: a 2-5 stop route with total time.

## API facts the frontend needs
- Login: `POST /auth/login` -> `{access_token}`; send `Authorization: Bearer <token>`. Test account `me@example.com` / `longenough1`.
- `POST /routes` body `{place_ids: [..2-5], start_time: "2026-11-27T12:00:00", title?}` (naive time = New York). Returns stops (place, arrive_at, depart_at), legs (geometry LineString [lng, lat], steps), total_minutes, travel_minutes.
- Errors: 404 place, 422 (detail may be a string or a list), 502 routing down (show a retry message).

## Small loose ends (optional)
- `PYTHONDONTWRITEBYTECODE=1`, `/health` DB check, `alembic.ini` placeholder URL, unused imports in `schemas/favorite.py`, `UniqueConstraint(route_id, place_id)` decision.
- Commit Wed/Thu work (you commit yourself).

## Start-up checklist (5 min)
1. Docker Desktop running; `docker compose up -d`; `docker compose ps` (db healthy, api and otp running; otp takes about 15 s).
2. `./scripts/otp_smoke_test.sh` prints OK (the date inside it must stay inside 2026-11-01 .. 2027-05-15).
3. Log in once for a token to use in `/docs`: `POST /auth/login` with the test account.

