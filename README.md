# NYC Art Route Planner

Discover public art in NYC, save favorites, and build a 2-5 stop day route using public transit.

**Status:** the MVP is complete. Visitors can browse 765 permanent public-art places on a map, create an account, save favorites, and build a
2-5 stop route between places. Each leg of a route is planned by OpenTripPlanner on the MTA subway network plus walking, and the app shows the total
time, the arrival time at each stop, the walk and subway steps, and the route drawn on the map. Everything was checked manually against the running stack.
How it works: [docs/architecture.md](docs/architecture.md). Scope: [docs/scope.md](docs/scope.md). Design decisions and the bug log:
[docs/decisions.md](docs/decisions.md). What to build next: see "Roadmap" below. Files marked `STATUS: BUILT` in their docstring or header comment are
done; files marked `STRETCH` or `NOT BUILT` are outlines of future work.

## Stack
React + Leaflet (frontend) · FastAPI (API) · PostgreSQL + PostGIS · OpenTripPlanner · JWT + bcrypt · Docker Compose

## Layout
```
backend/    FastAPI app, DB models, migrations, ingestion scripts, tests
frontend/   React + Leaflet single-page app
otp/        OpenTripPlanner config + (gitignored) GTFS/OSM data
scripts/    data download, OSM clipping, OTP smoke test
data/       raw/ (gitignored downloads), fixtures/ (small committed samples for tests)
docs/       scope, architecture, data sources, decision log (with the bug log)
```

## What is built
| Area | State | Notes |
|---|---|---|
| Docker stack (`db`, `api`, `otp`) | Built | `docker compose up -d` |
| Config, DB session, `/health` | Built | `backend/app/config.py`, `database.py`, `main.py` |
| Six tables + Alembic migration | Built | `users`, `places`, `favorites`, `routes`, `route_stops`, `route_legs`; migration `3630a67b3ab6` |
| Data ingestion | Built | 765 permanent art places from the NYC Public Art Inventory; `python -m ingest.run_ingest` is safe to re-run |
| Places API | Built | `GET /places` (nearby search, nearest first, meters) and `GET /places/{place_id}` |
| OTP routing service | Built | OTP 2.10.0 returns a real subway trip (`scripts/otp_smoke_test.sh` passes); `services/otp_client.py` and `services/route_builder.py` use it |
| Auth (register, login, `me`) and favorites | Built | bcrypt + JWT; checked manually, including that one user cannot touch another's favorites |
| CORS | Built | allows the React dev server (`http://localhost:5173`) |
| Routes API (`POST /routes`, `GET /routes/{route_id}`) | Built | 2-5 places in order, running clock, one-transaction save; 404 / 422 / 502 mapped; another user's route is a 404 |
| Frontend (React + Leaflet) | Built | Login / create account, map + popups, favorites (popup toggle + page), route builder with totals, timeline, steps and the route line; checked against the live API with throwaway jsdom scripts and in the browser |
| Fastest itinerary per leg | Built | OTP can list a slow walk first, so `get_leg` asks for 5 itineraries and keeps the fastest. Issue, fix and tests: [docs/decisions.md](docs/decisions.md) |
| Automated tests, temporary art source, bus routes, walk-only toggle | Stretch | MVP is checked manually; MVP art is permanent art only; only the subway feed is loaded |

## Tech specs
| Piece | Version | Role |
|---|---|---|
| Python | 3.12 (image `python:3.12-slim`) | backend runtime |
| FastAPI / Uvicorn | 0.163.1 / 0.54.0 | web framework (docs at `/docs`) / server |
| Pydantic, pydantic-settings | 2.14.3, 2.16.3 | request/response models, typed settings from the environment |
| SQLAlchemy, GeoAlchemy2 | 2.1.8, 0.21.0 | ORM (2.0 style) and PostGIS geometry/geography types |
| psycopg, Alembic | 3.3.9 (binary), 1.20.1 | PostgreSQL driver, migrations |
| bcrypt, PyJWT | 5.0.0, 2.15.1 | password hashing, JSON Web Tokens (auth) |
| httpx, email-validator, pytest | 0.28.1, 2.4.0, 9.2.0 | HTTP client for OTP, email fields, tests (no suite yet) |
| PostgreSQL + PostGIS | 16.4 + 3.4 (image `postgis/postgis:16-3.4`) | database |
| OpenTripPlanner | 2.10.0 (image `opentripplanner/opentripplanner:2.10.0`) | trip planning over the MTA subway GTFS feed and an NYC OSM extract; GraphQL API at `/otp/gtfs/v1` |
| React, React Router, Leaflet / react-leaflet, Vite | 19.3.1, 7.18.7, 1.9.4 / 5.0.0, 8.4.0 | frontend (`frontend/package.json`; Node 22 was used) |

Backend versions are pinned in `backend/requirements.txt`, frontend versions in `frontend/package-lock.json`.

## API
| Endpoint | State | Notes |
|---|---|---|
| `GET /health` | Built | `{"status": "ok"}`; does not check the database yet |
| `GET /places?near=<lat>,<lng>&radius=<m>&limit=<n>` | Built | `radius` 1-20000 (default 1000), `limit` 1-1000 (default 1000); no `near` = all places by title; bad input = 422; no matches = `[]` |
| `GET /places/{place_id}` | Built | 404 `Place not found` |
| `POST /auth/register`, `POST /auth/login`, `GET /auth/me` | Built | register 201 / 409 / 422; login returns a bearer token (one 401 for unknown email or wrong password); `me` needs the token |
| `POST /favorites/{place_id}`, `GET /favorites`, `DELETE /favorites/{place_id}` | Built | needs login; POST is idempotent (201, then 200); GET returns places newest first; DELETE is 204 |
| `POST /routes`, `GET /routes/{route_id}` | Built | needs login; POST takes 2-5 distinct `place_ids` in visiting order plus `start_time`; 201 with stops, legs (geometry, steps) and totals; 404 unknown place, 422 bad input / start time outside 2026-11-01..2027-05-15 / no transit route, 502 OTP down; GET returns 404 for a missing or other user's route |

Try everything at http://localhost:8000/docs. Full specs are in the docstrings of `backend/app/routers/`.

## Setup
```bash
cp .env.example .env                         # set JWT_SECRET; DATABASE_URL's password must equal POSTGRES_PASSWORD
./scripts/download_data.sh                   # inventory CSV, subway GTFS, NY OSM extract into data/raw/
docker compose up -d                         # db, api (http://localhost:8000/docs), otp (http://localhost:8080/graphiql)
docker compose exec api alembic upgrade head # create the tables
docker compose exec api python -m ingest.run_ingest        # load the 765 places
./scripts/clip_osm.sh                        # clip the OSM file to NYC and copy the GTFS zip into otp/data/
docker compose run --rm otp --build --save   # build the OTP graph once (about 3 min), then:
docker compose up -d otp                     # serves the saved graph (command: --load)
./scripts/otp_smoke_test.sh                  # expect: OK: 3 legs, 60 min, modes: WALK SUBWAY WALK
```
Start OTP with `--load` after building the graph once: `--build --save --serve` in one process leaves transit routing broken
(see [docs/decisions.md](docs/decisions.md)). There is no one-command setup: the data downloads and the OTP graph build are separate steps because they are large.

Then start the frontend (Node 18+; Node 22 was used):
```bash
cd frontend
npm install
npm run dev                                  # http://localhost:5173 (must match CORS_ORIGINS in .env)
```
Open http://localhost:5173, choose "Log in" > "Create account" (any email and an 8+ character password), click a pin and "Add to route" for 2-5
places, pick a start time between 2026-11-01 and 2027-05-15, and press "Generate route". Details: [frontend/README.md](frontend/README.md).

## Known limitations
- Only the subway GTFS feed is loaded (no buses); a leg is walk-only when walking is the fastest option.
- Start times must fall in the feed window 2026-11-01 .. 2027-05-15 (the API answers 422 otherwise).
- The login token lives in `localStorage` and expires after 60 minutes; there is no auto-logout on a 401 after the page has loaded.
- No automated test suite; no saved-routes list or delete; no numbered route markers or stop reordering.
- Production builds (`npm run build`) work and set Leaflet's marker icons explicitly, but the app is meant to be run with the Vite dev server.
- The from-scratch backend setup (data downloads, OTP graph build) was run step by step but not re-run end to end from a fresh clone; `npm ci`, `npm run lint` and `npm run build` were checked in a fresh clone.

## Roadmap: what to build next
In rough priority order (details of each item are in [docs/scope.md](docs/scope.md)):
1. **Automated tests.** The outlines in `backend/tests/` list the cases already checked manually. Start with a regression test for the itinerary choice
   in `otp_client.get_leg` (a mocked OTP response with a slow walk listed first must still return the fastest itinerary).
2. **Routing options.** A "walk only vs subway" toggle (a mode option through `RouteCreate`, `build_route` and `otp_client`) and bus routes (needs the bus
   GTFS feeds loaded into the OTP graph).
3. **Saved routes.** `GET /routes`, `DELETE /routes/{route_id}` and a saved-routes page; leg caching; per-place visit time; auto-optimized stop order.
4. **More art.** The Parks Temporary Art Program (loader stub and on-view filter exist), Percent for Art (needs geocoding), The Met.
5. **Frontend polish.** Numbered markers for route stops, stop reordering, a retry button when places fail to load, "Search this area", auto-logout on a
   401 after the page has loaded.
6. **Place-removal handling** (reroute or delete affected routes), designed in the decision log.

Housekeeping: delete the unused stub `frontend/src/components/FavoriteButton.jsx`; make `/health` check the database; remove unused imports in
`schemas/favorite.py`; replace the placeholder URL in `alembic.ini`; consider a `UNIQUE (route_id, place_id)` constraint on `route_stops` (needs a migration);
validate password length in bytes, not characters (see decisions); set `PYTHONDONTWRITEBYTECODE=1` for the `api` container.

## Data attribution
Map data © OpenStreetMap contributors. Art data: NYC Open Data. Transit data: MTA static GTFS.
This project does not use MTA logos or maps.
