# Schedule Guide

Deadline: everything except slides done by Thanksgiving (Thu Nov 26, 2026).
Budget: 1-2 hours/day, ~1.5 h average, Nov 16 - Nov 25, Nov 26 is buffer.
Rule: nothing new starts after Nov 25.

## Progress log
- **Nov 16:** Part A done (Dockerfile, `docker compose up` with `db` + `api`, `config.py`, `database.py`, `main.py`
  with `/health`). Models done: `user.py`, `place.py` (13 columns, `idx_places_geom` confirmed). Still open from the
  Day 1 goal: the other four models, Alembic setup, first migration (tables not created yet).
- **Nov 17:** all six models done (`favorite`, `route`, `route_stop`, `route_leg` + `models/__init__.py`). Alembic set up
  (`env.py`: URL from settings, `target_metadata`, `include_object`), first migration `3630a67b3ab6` applied.
  `public` has the six tables + `alembic_version` + `spatial_ref_sys`; `idx_places_geom` (gist) confirmed.
  Gotchas hit: `.env` `DATABASE_URL` password must equal `POSTGRES_PASSWORD`; the PostGIS image adds `tiger`/`topology`
  tables that autogenerate wants to drop; GeoAlchemy2 creates the geometry index itself. See decisions.md.
- **Nov 18:** `scripts/download_data.sh` (inventory CSV, 780 rows). `ingest/clean.py` done except `parse_date`
  (clean_text, parse_coord, full_name, normalize_borough, make_source_id; checked by hand: 766/780 valid coordinates).
  Pytest tests moved to stretch (see Stretch list); `tests/test_clean.py` stays as an outline of the cases.
  Inventory ingest done: `ingest/inventory.py` (`row_to_place` + upsert `load`) and `ingest/run_ingest.py`
  (`docker compose exec api python -m ingest.run_ingest`). First load: 780 read, 765 inserted, 1 updated, 14 skipped;
  re-run: 0 inserted, 766 updated, table stays at 765. `docker-compose.yml` now mounts `./data:/data` for the `api` service.

## Scope

**MVP (must ship)**
- Auth: register/login (bcrypt + JWT)
- Places from NYC Public Art Inventory + Parks Temporary Art Program (filtered to on view), nearby search with PostGIS
- Favorites (API + favorites page)
- `POST /routes` (2-5 stops) via OpenTripPlanner (or fallback), `GET /routes/{route_id}`
- React + Leaflet frontend: Login, Map, Favorites pages; route builder showing route line, steps, total time
- Docker Compose: db (PostGIS), api, otp

**Stretch (moved out of MVP)**
- Percent for Art source (needs geocoding + geocode cache)
- The Met place (use /v1.1/search, v1 search was retired 2026-10-01)
- Bus GTFS (MVP is subway only)
- Leg-result caching in the database
- Saved routes list page, `GET /routes`, `DELETE /routes/{route_id}`
- Per-place visit time (MVP uses a flat 30 min per stop)
- Place-removal handling (`services/place_removal.py`): delete routes left with <2 stops, otherwise reroute and
  recalculate. See docs/decisions.md. DB uses RESTRICT on place FKs so this logic can't be bypassed
- Automated pytest suite (`backend/tests/*`; the `test_clean.py` cases are already written down as an outline). MVP verification is
  manual: `docker compose exec api python -c ...` loops (as used for models and `clean.py`) and `/docs` for endpoints.
  Decided Nov 18 to defer. Do it if time is left on Nov 26, or after submission
- Auto-optimized stop order, shareable links, cafes, live arrivals, accessibility filters

## Day-by-day

*Rebalanced Nov 16 evening.* Day 1 finished Part A plus 2 of 6 models, so the models/Alembic work moved to Nov 17 and
everything after shifted. Hours are estimates for coding by hand. Days marked with more than 2 h are where the plan
needs extra time (see "Hours check" below).

| Date | Est. | Goal | Done when |
|---|---|---|---|
| Mon Nov 16 | done | Docker Compose (`db` + `api`), config, database, `/health`; models `user.py` + `place.py` | `docker compose up` works; `idx_places_geom` confirmed on the model. **See Progress log** |
| Tue Nov 17 | done | Remaining models (`favorite`, `route`, `route_stop`, `route_leg`, `models/__init__`); Alembic setup, `env.py`, first migration with `CREATE EXTENSION postgis`, `alembic upgrade head` | All 6 tables + `idx_places_geom` exist in `psql` (`\d places`). **Confirmed. See Progress log** |
| Wed Nov 18 | done | Ingest Public Art Inventory (`clean.py`, `inventory.py`, `run_ingest.py`) | ~766 places in DB; `"NULL"` and text lat/long handled; boroughs clean; re-running doesn't duplicate (`source`, `source_id`). **Confirmed: 765 places (1 duplicate row in the CSV collapses). See Progress log** |
| Thu Nov 19 | 2.5 h | `GET /places?near=` and `GET /places/{place_id}` (PostGIS). Then, if time remains, Temporary Art ingest (`3r2x-bnmj`) with `normalize_borough` | Nearby query returns results sorted by distance in meters. **Temporary art is optional today; drop it first if behind** |
| Fri Nov 20 | 2 h | **OTP spike (hard 1-day box)**: clip OSM to NYC, subway GTFS (`*gtfs*.zip` name), graph build, one test trip via `otp_smoke_test.sh` | One trip returns legs + geometry. If not: switch to `fallback.py`, log decision in `docs/decisions.md` |
| Sat Nov 21 | 3 h | Auth (`security.py`, schemas, `/auth/*`, `get_current_user`) + Favorites API | Token from `/auth/login` unlocks `/favorites`; all favorites endpoints work in `/docs` |
| Sun Nov 22 | 3 h | `POST /routes` (OTP or fallback, flat visit time, totals, save route/stops/legs) and `GET /routes/{route_id}` | 2-5 place ids return a route with legs, steps and total minutes. **Backend feature-complete** |
| Mon Nov 23 | 2 h | Frontend scaffold (Vite, Router), Leaflet map with markers from `/places` (+ OSM attribution) | Markers render on the map |
| Tue Nov 24 | 3 h | Frontend: Login page + token handling, favorite button/Favorites page, route builder (select 2-5, submit) | Log in, favorite a place, generate a route from the UI |
| Wed Nov 25 | 3 h | Frontend: draw route line, Steps, total time; bug fixes; README; clean `docker compose up` test | Fresh clone runs end to end. **Feature freeze** |
| Thu Nov 26 | buffer | Presentation / buffer. Nothing new | |

**Hours check:** the table totals about 22 h of remaining work. At a strict 1-2 h/day (9 days, 9-18 h) it does NOT fit.
It works only if Nov 21, 22, 24 and 25 get ~3 h each (weekend plus the last two days). If you can't spare that, use the
cut order below early. Don't wait until Nov 24.

## If you fall behind (drop in this order)
1. Temporary art (keep inventory only)
2. OTP, replaced by `fallback.py`
3. Steps display (keep line + total time)
4. Favorites page (keep the popup toggle)

Never drop: auth, places on map, favorites, a 2-5 stop route with total time.

## Checkpoints
- **End of Nov 17:** tables exist via Alembic. If Alembic is still fighting you, ask for help rather than losing the whole next day.
- **End of Nov 19:** places queryable (`/places` works). If not, drop temporary art and start the OTP spike anyway.
- **End of Nov 20:** OTP works or fallback chosen. No extending the box.
- **End of Nov 22:** `POST /routes` works in `/docs`. The frontend then has only 3 days (about 8 h), so protect this date.
  If it slips past Nov 22, drop OTP for the fallback and cut the Favorites page (keep only the popup toggle).

## Data notes (from link check, Nov 16)
- Inventory: 780 rows, 766 with valid NYC coordinates; no ID column, so build `source_id` from a hash of title + address.
- Temporary Art: 577 rows, 557 with lat/long; use `Installation`/`Removal` for on-view filtering.
- Borough: no blanks in either source, so `places.borough` is NOT NULL. Temporary art has 19 non-standard values
  ("the Bronx", "All boroughs", "Manhattan/Brooklyn"...), normalized in `ingest/clean.py`.
- Column naming: the place label is `places.title` (not `name`) across the whole app.
- Subway GTFS feed valid 2026-11-01 to 2027-05-15. Use a trip date in that range when testing OTP.
- Geofabrik NY extract is ~499 MB; clip with osmium before OTP.
- Show "© OpenStreetMap contributors" on the map. Do not use MTA logos or maps.
