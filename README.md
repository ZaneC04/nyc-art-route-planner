# NYC Art Route Planner

Discover public art in NYC, save favorites, and build a 2-5 stop day route using public transit.

**Status (Nov 26):** in progress, backend complete, frontend starting. Built: the Docker stack (`db`, `api`, `otp`), six database tables via Alembic,
765 permanent art places, the places API (nearby search), auth (register, login, `me` with bcrypt + JWT), favorites, CORS, and a
working OpenTripPlanner service (a real subway trip comes back from `scripts/otp_smoke_test.sh`). Routes (`POST /routes`, `GET /routes/{route_id}`) are built and checked, including OTP down (502).
Not built yet: the frontend. The plan to finish by Fri Nov 27 is in
[docs/SCHEDULE.md](docs/SCHEDULE.md) and the next step is in [docs/NEXT_SESSION.md](docs/NEXT_SESSION.md). Files marked `STATUS: BUILT` in their
docstring are done; the rest still contain only a `TO BUILD` outline.

## Stack
React + Leaflet (frontend) · FastAPI (API) · PostgreSQL + PostGIS · OpenTripPlanner · JWT + bcrypt · Docker Compose

## Layout
```
backend/    FastAPI app, DB models, migrations, ingestion scripts, tests
frontend/   React + Leaflet single-page app
otp/        OpenTripPlanner config + (gitignored) GTFS/OSM data
scripts/    data download, OSM clipping, OTP smoke test
data/       raw/ (gitignored downloads), fixtures/ (small committed samples for tests)
docs/       schedule, architecture (written later), data sources, decision log
```

## Progress (Thu Nov 26, 2026)
| Area | State | Notes |
|---|---|---|
| Docker stack (`db`, `api`, `otp`) | Built | `docker compose up -d` |
| Config, DB session, `/health` | Built | `backend/app/config.py`, `database.py`, `main.py` |
| Six tables + Alembic migration | Built | `users`, `places`, `favorites`, `routes`, `route_stops`, `route_legs`; migration `3630a67b3ab6` |
| Data ingestion | Built | 765 permanent art places from the NYC Public Art Inventory; `python -m ingest.run_ingest` is safe to re-run |
| Places API | Built | `GET /places` (nearby search, nearest first, meters) and `GET /places/{place_id}` |
| OTP routing service | Built | OTP 2.10.0 returns a real subway trip (`scripts/otp_smoke_test.sh` passes); `services/otp_client.py` and `services/route_builder.py` use it |
| Auth (register, login, `me`) and favorites | Built | bcrypt + JWT; checked by hand, including that one user cannot touch another's favorites |
| CORS | Built | allows the React dev server (`http://localhost:5173`) |
| Routes API (`POST /routes`, `GET /routes/{route_id}`) | Built | 2-5 places in order, running clock, one-transaction save; 404 / 422 / 502 mapped; another user's route is a 404 |
| Frontend (React + Leaflet) | In progress | Started Thu Nov 26, finishes Fri Nov 27 |
| Automated tests, temporary art source | Stretch | MVP is checked by hand; MVP art is permanent art only |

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
| React, Leaflet, Vite | to be pinned Nov 26 | frontend |

Backend versions are pinned in `backend/requirements.txt`.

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

## Setup (what works today)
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
(see [docs/decisions.md](docs/decisions.md)). The final one-command setup is written on Fri Nov 27.

## Data attribution
Map data © OpenStreetMap contributors. Art data: NYC Open Data. Transit data: MTA static GTFS.
This project does not use MTA logos or maps.
