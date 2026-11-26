# Resume point (Wed Nov 25, partly done): routes (`POST /routes`, `GET /routes/{route_id}`)

**Goal:** send 2-5 place ids to `POST /routes` and get back a full timed subway route; fetch it again with `GET /routes/{route_id}`.
**Done when:** in `/docs` (logged in with the Authorize button), `POST /routes` with `{"place_ids": [1, 2, 3], "start_time": "2026-11-25T12:00:00-05:00"}` returns 201 with
3 stops and 2 legs (each with duration, steps and a line geometry) and a `total_minutes`; `GET /routes/{route_id}` returns the same body; another user gets 404; an unknown
place gives 404, 1 or 6 ids or duplicates give 422, a start time outside the feed window gives 422, OTP stopped gives 502; and nothing is saved on any failure.
This is the heaviest backend day and the end of the backend: protect it.

## PROGRESS ON WED NOV 25 (done so far)
- `schemas/route.py`: BUILT (RouteCreate with validators; StepOut, LineString, LegOut, StopOut, RouteOut).
- `services/otp_client.py`: BUILT (QUERY with variables, LegResult, two exceptions, decode_polyline, get_leg), checked live incl. OTP stopped.
- `services/route_builder.py`: BUILT (window check, ordered places, running clock, totals, one-transaction save), checked live.
- **REMAINING: `routers/routes.py`** (POST + GET, mapping the builder's exceptions to 404/422/502, building `RouteOut`), mount it in `main.py`, then try it in `/docs` and with `docker compose stop otp`.

## Where things stand (end of Tue Nov 24)
| Done | Notes |
|---|---|
| Docker stack: `db`, `api`, `otp` | OTP 2.10.0 serves the saved graph (`--load`); `scripts/otp_smoke_test.sh` passes |
| 6 tables, 765 places, `GET /places`, `GET /places/{place_id}` | |
| **Auth**: `/auth/register`, `/auth/login`, `/auth/me`; `get_current_user` | bcrypt + JWT; test account `me@example.com` / `longenough1` is in the dev DB |
| **Favorites**: POST (201/200), GET, DELETE (204) | checked, including that one user can't touch another's |
| **CORS** for `http://localhost:5173` | |
| Docs | SCHEDULE (Tue done), decisions, README progress and API tables, docstrings of every built file |

**Not done:** `/routes`, the frontend. The OTP facts you need (query, fields, polyline, error handling) are in the docstring of `services/otp_client.py`.

## Start-up checklist (5 min)
1. Docker Desktop running; `docker compose up -d`; `docker compose ps` (db healthy, api and otp running; otp takes about 15 s).
2. `./scripts/otp_smoke_test.sh` prints OK (the date inside it must stay inside 2026-11-01 .. 2027-05-15).
3. Log in once for a token to use in `/docs`: `POST /auth/login` with the test account.

## Plan (in this order; each file's docstring has the full spec)
| # | File | Est. | New idea |
|---|---|---|---|
| 1 | `schemas/route.py`: `RouteCreate`, `StepOut`, `LegOut`, `StopOut`, `RouteOut` | 40 min | **Nested models**, `Literal` types, a **validator** that rejects duplicate ids (`field_validator`), GeoJSON `LineString` as the leg geometry |
| 2 | `services/otp_client.py`: `get_leg`, `LegResult`, `NoRouteFoundError`, `RoutingUnavailableError` | 60 min | **httpx** POST to the GraphQL API, decoding an **encoded polyline** into points, turning every failure into your own two exceptions |
| 3 | `services/route_builder.py`: `build_route` | 60 min | The **running clock** (each leg is requested at its real departure time), totals, saving route + stops + legs in **one transaction** (`db.flush()` for ids) |
| 4 | `routers/routes.py`: `POST /routes`, `GET /routes/{route_id}`; mount it in `main.py` | 45 min | Mapping your exceptions to 404 / 422 / 502 (`HTTPException`), building `RouteOut` from rows (leg `geom` to GeoJSON with `ST_AsGeoJSON`), "404 not 403" for other users' routes |
| 5 | Try everything in `/docs` and with `docker compose stop otp` (expect 502) | 20 min | |

If the PostGIS-to-GeoJSON step or the polyline decoder eat the time, ask early rather than losing the afternoon. `fallback.py` is NOT needed (OTP works).

## Cut order if time runs short (see SCHEDULE.md; the frontend starts Thursday)
Steps display in the UI, then the Favorites page. Never drop: a 2-5 stop route with total time.

## Small loose ends (optional, 5 min each)
- Add `PYTHONDONTWRITEBYTECODE=1` to the `api` environment in compose.
- `main.py`: `/health` does not check the database yet.
- `alembic.ini` line `sqlalchemy.url = settings.database_url` is an unused placeholder.
- Decide: `UniqueConstraint('route_id','place_id')` on `route_stops` (needs a migration; the API already rejects duplicate ids).
- `schemas/favorite.py` still imports `EmailStr, Field` it doesn't use.

## After Wednesday (see SCHEDULE.md; the project must be done by Fri Nov 27, weekend = presentation)
Thu Nov 26 (Thanksgiving): frontend scaffold (Vite, Router), Leaflet map with markers, login page (3 h) · Fri Nov 27: favorites, route builder, route line, README, clean-clone test (4 h).
