# Schedule Guide

Deadline (revised Nov 23): the project is done by the end of the week, **Fri Nov 27, 2026**, even though that runs through Thanksgiving
(Thu Nov 26). The weekend (Nov 28-29) is for the presentation only.
Budget: Nov 16-19 ran at 1-2 h/day. Nov 20-22 were not worked, so the remaining ~16 h are squeezed into Nov 23-27 (about 3 h/day).
Rule: nothing new starts after Fri Nov 27; the weekend is slides, not features.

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
- **Nov 19:** `/places` done. `schemas/place.py` (`PlaceOut`), `services/places_query.py` (`get_place`, `search_places` with the on-view filter
  and PostGIS `ST_DWithin`/`ST_Distance` on `geography`), `routers/places.py` (`GET /places`, `GET /places/{place_id}`), router registered in
  `main.py`. Checked live: radius 500 m around the Met returns 9 places nearest first (207, 217, 222 m ...); bad `near`/`radius` -> 422; unknown id -> 404;
  `limit` default raised to 1000 so the map can load all 765 places. Temporary art moved to stretch (permanent art only for the MVP).
- **Nov 23 (spike):** OTP works. Downloads (GTFS + OSM), `clip_osm.sh`, `otp` compose service (image 2.10.0), one real subway trip via GraphQL `planConnection`;
  see decisions.md for the result and the `--build --save --serve` gotcha (use `--load`). `scripts/otp_smoke_test.sh` done (checks 3 failure modes).
- **Nov 24:** auth, favorites and CORS done. `services/security.py` (bcrypt + JWT, `InvalidToken`), `schemas/auth.py`, `dependencies.py` (`get_current_user`),
  `routers/auth.py` (register, login, me), `schemas/favorite.py`, `routers/favorites.py` (POST idempotent 201/200, GET newest first, DELETE 204),
  `favorite_places()` in `places_query.py`, CORS middleware in `main.py`. All checked by hand; JWT chosen over sessions (decisions.md).
- **Nov 25-26:** routes done. `schemas/route.py`, `services/otp_client.py`, `services/route_builder.py`, `routers/routes.py` (POST + GET, `route_to_out`
  helper), router mounted. Checked live on Nov 26: 201, own 200, other user 404, unknown place 404, bad date / duplicates / 1 place 422, no token 401,
  OTP stopped 502. **Backend feature-complete.**
- **Nov 27-Dec 1:** frontend built (Vite + React Router + Leaflet): login, map with 765 markers and popups, route selection (max 5),
  route builder (times, totals, steps, route line), favorites (heart + page). Bug found in the browser and fixed Dec 1: routes came back
  walking-only because `otp_client` took the first of one OTP itinerary; now it takes the fastest of five (details, tests and the
  stretch regression test are in decisions.md, 2026-12-01).
- **Nov 20-22:** not worked. On Nov 23 the schedule was rebased onto Nov 23-27 (see Day-by-day). Nothing from the OTP spike, auth or routes exists yet.

## Scope

**MVP (must ship)**
- Auth: register/login (bcrypt + JWT)
- Places from the NYC Public Art Inventory (permanent art, 765 places), nearby search with PostGIS
- Favorites (API + favorites page)
- `POST /routes` (2-5 stops) via OpenTripPlanner (or fallback), `GET /routes/{route_id}`
- React + Leaflet frontend: Login, Map, Favorites pages; route builder showing route line, steps, total time
- Docker Compose: db (PostGIS), api, otp

**Stretch (moved out of MVP)**
- Parks Temporary Art Program (`3r2x-bnmj`) as a second place source: `ingest/temporary_art.py` + `parse_date`, plus `scripts/download_data.sh`
  support. Moved to stretch on Nov 19 (MVP is permanent art only). The "on view now" filter in `services/places_query.py` is already built
  and tested against permanent art, so loading temporary art later needs no query changes. About 1 h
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
  Decided Nov 18 to defer. Do it only if time is left after Fri Nov 27, or after submission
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
| Thu Nov 19 | done | `GET /places?near=` and `GET /places/{place_id}` (PostGIS): `PlaceOut`, `services/places_query.py`, `routers/places.py` | Nearby query returns results sorted by distance in meters. **Confirmed (13 requests checked). Temporary art moved to stretch. See Progress log** |
| ~~Fri Nov 20~~ | not done | (moved to Mon Nov 23) | |
| ~~Sat Nov 21~~ | not done | (moved to Tue Nov 24) | |
| ~~Sun Nov 22~~ | not done | (moved to Wed Nov 25) | |
| Mon Nov 23 | done | **OTP spike (hard box)**: download GTFS + OSM, clip OSM to NYC, `otp` service in compose (pinned tag), graph build, one test trip via `otp_smoke_test.sh`; decide OTP vs fallback | One trip returns legs + geometry. **Confirmed: OTP works (Met to Brooklyn Bridge Park: WALK, SUBWAY C, WALK, 60 min); `fallback.py` not needed. See Progress log** |
| Tue Nov 24 | done | Auth (`security.py`, schemas, `/auth/*`, `get_current_user`) + Favorites API; add CORS to `main.py` | Token from `/auth/login` unlocks `/favorites`; all favorites endpoints work in `/docs`. **Confirmed (curl, incl. a second user). See Progress log** |
| Wed Nov 25 | done (finished Thu Nov 26) |  `POST /routes` (OTP or fallback, flat visit time, totals, save route/stops/legs) and `GET /routes/{route_id}`. If the spike failed, also build `fallback.py` + `nearest_station()` (+1.5 h) | 2-5 place ids return a route with legs, steps and total minutes. **Backend feature-complete. Confirmed. See Progress log** |
| Thu Nov 26 (Thanksgiving) | 3 h | Frontend scaffold (Vite, Router), Leaflet map with markers from `/places` (+ OSM attribution), Login page + token handling | Markers render; you can log in from the UI |
| Fri Nov 27 | 4 h | Frontend: favorite button + Favorites page, route builder (select 2-5, submit), draw route line, Steps, total time; README; clean `docker compose up` test | Log in, favorite a place, build a route from the UI; fresh clone runs end to end. **Feature freeze** |
| Sat-Sun Nov 28-29 | slides | Presentation prep only. Nothing new in the code | |

**Hours check (rebased Nov 23):** about 15-17 h of work remain for Nov 23-27 (OTP spike 2.5, auth + favorites 3, routes 3-4.5, frontend about 7).
That is ~3 h/day, double the original 1-2 h/day, and Thursday is Thanksgiving. The tightest spot is the frontend (7 h on Thu + Fri).
If a day is lost, use the cut order below immediately; don't wait until Friday.

## If you fall behind (drop in this order)
1. OTP, replaced by `fallback.py`
2. Steps display (keep line + total time)
3. Favorites page (keep the popup toggle)

(Temporary art is already cut: it is in the stretch list.)

Never drop: auth, places on map, favorites, a 2-5 stop route with total time.

## Checkpoints
- **End of Nov 17:** tables exist via Alembic. If Alembic is still fighting you, ask for help rather than losing the whole next day.
- **End of Nov 19:** places queryable (`/places` works). **Reached.** Temporary art was cut to stretch instead of being a Nov 19 extra.
- **End of Mon Nov 23:** OTP works or fallback chosen. **Reached: OTP works.**
- **End of Wed Nov 25:** `POST /routes` works in `/docs`. **Reached Nov 26 (a day late).** The frontend then has only Thu + Fri (about 7 h), so protect this date.
  If it slips, drop OTP for the fallback and cut the Favorites page (keep only the popup toggle).

## Data notes (from link check, Nov 16)
- Inventory: 780 rows, 766 with valid NYC coordinates; no ID column, so build `source_id` from a hash of title + address.
- Temporary Art (stretch): 577 rows, 557 with lat/long; use `Installation`/`Removal` for on-view filtering.
- Borough: no blanks in either source, so `places.borough` is NOT NULL. Temporary art (stretch) has 19 non-standard values
  ("the Bronx", "All boroughs", "Manhattan/Brooklyn"...); `normalize_borough` in `ingest/clean.py` already handles them.
- Column naming: the place label is `places.title` (not `name`) across the whole app.
- Subway GTFS feed valid 2026-11-01 to 2027-05-15. Use a trip date in that range when testing OTP.
- Geofabrik NY extract is ~499 MB; clip with osmium before OTP.
- Show "© OpenStreetMap contributors" on the map. Do not use MTA logos or maps.
