# Schedule Guide

Deadline: everything except slides done by Thanksgiving (Thu Nov 26, 2026).
Budget: 1-2 hours/day, ~1.5 h average, Nov 16 - Nov 25, Nov 26 is buffer.
Rule: nothing new starts after Nov 25.

## Progress log
- **Nov 16:** Part A done (Dockerfile, `docker compose up` with `db` + `api`, `config.py`, `database.py`, `main.py`
  with `/health`). Models done: `user.py`, `place.py` (13 columns, `idx_places_geom` confirmed). Still open from the
  Day 1 goal: the other four models, Alembic setup, first migration (tables not created yet).

## Scope

**MVP (must ship)**
- Auth: register/login (bcrypt + JWT)
- Places from NYC Public Art Inventory + Parks Temporary Art Program (filtered to on view), nearby search with PostGIS
- Favorites (API + favorites page)
- `POST /routes` (2-5 stops) via OpenTripPlanner (or fallback), `GET /routes/{id}`
- React + Leaflet frontend: Login, Map, Favorites pages; route builder showing route line, steps, total time
- Docker Compose: db (PostGIS), api, otp

**Stretch (moved out of MVP)**
- Percent for Art source (needs geocoding + geocode cache)
- The Met place (use /v1.1/search, v1 search was retired 2026-10-01)
- Bus GTFS (MVP is subway only)
- Leg-result caching in the database
- Saved routes list page, `GET /routes`, `DELETE /routes/{id}`
- Per-place visit time (MVP uses a flat 30 min per stop)
- Auto-optimized stop order, shareable links, cafes, live arrivals, accessibility filters

## Day-by-day

| Date | Goal | Done when |
|---|---|---|
| Mon Nov 16 | Docker Compose with PostGIS + FastAPI hello world; create tables (Alembic) | `docker compose up` serves `/docs`; tables exist; GiST index on `places.geom` |
| Tue Nov 17 | Ingest Public Art Inventory (`clean.py` + `inventory.py`) | ~766 places in DB; `"NULL"` strings and text lat/long handled; re-running doesn't duplicate (`source`, `source_id`) |
| Wed Nov 18 | Ingest Temporary Art (`3r2x-bnmj`, installed/removed dates); `GET /places?near=` and `GET /places/{id}` | Nearby query returns sorted results; expired temporary art hidden |
| Thu Nov 19 | **OTP spike (hard 1-day box)**: clip OSM to NYC, subway GTFS (`*gtfs*.zip` name), graph build, one test trip via `otp_smoke_test.sh` | One trip returns legs + geometry. If not: switch to `fallback.py`, log decision in `docs/decisions.md` |
| Fri Nov 20 | Auth: register/login, `get_current_user` dependency | Token from `/auth/login` unlocks a protected endpoint |
| Sat Nov 21 | Favorites API; React scaffold (Router), Leaflet map with markers from `/places` | Markers render; favorites endpoints work in `/docs` |
| Sun Nov 22 | `POST /routes` (OTP or fallback, flat visit time, totals, save route/stops/legs) and `GET /routes/{id}` | 2-5 place ids return a route with legs, steps and total minutes |
| Mon Nov 23 | Frontend: Login page, token handling, Favorites page + favorite button in popup | Log in, favorite a place, see it on the Favorites page |
| Tue Nov 24 | Frontend: route builder (select 2-5, submit), draw route line, steps, total time | End-to-end route visible on the map |
| Wed Nov 25 | Bug fixes, OSM attribution on map, README, clean `docker compose up` test | Fresh clone runs. **Feature freeze** |
| Thu Nov 26 | Buffer / presentation. Nothing new | |

## If you fall behind (drop in this order)
1. Temporary art (keep inventory only)
2. OTP, replaced by `fallback.py`
3. Steps display (keep line + total time)
4. Favorites page (keep the popup toggle)

Never drop: auth, places on map, favorites, a 2-5 stop route with total time.

## Checkpoints
- **End of Nov 18:** places queryable. If not, you are about a day behind: drop temporary art.
- **End of Nov 19:** OTP works or fallback chosen. No extending the box.
- **End of Nov 22:** `POST /routes` works in `/docs`. Frontend then has only 3 days, so protect this date.

## Data notes (from link check, Nov 16)
- Inventory: 780 rows, 766 with valid NYC coordinates; no ID column, so build `source_id` from a hash of title + address.
- Temporary Art: 577 rows, 557 with lat/long; use `Installation`/`Removal` for on-view filtering.
- Borough: no blanks in either source, so `places.borough` is NOT NULL. Temporary art has 19 non-standard values
  ("the Bronx", "All boroughs", "Manhattan/Brooklyn"...), normalized in `ingest/clean.py`.
- Column naming: the place label is `places.title` (not `name`) across the whole app.
- Subway GTFS feed valid 2026-11-01 to 2027-05-15. Use a trip date in that range when testing OTP.
- Geofabrik NY extract is ~499 MB; clip with osmium before OTP.
- Show "© OpenStreetMap contributors" on the map. Do not use MTA logos or maps.
