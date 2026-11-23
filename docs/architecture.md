# Architecture

> **Status: outline only. Write this on Nov 25-26, after the system exists.** Describe what was
> actually built (MVP) and list stretch items as future work. Scope is recorded in
> [SCHEDULE.md](SCHEDULE.md) and [decisions.md](decisions.md).

## Built so far (as of Nov 19), to reuse when writing the sections below
- **Stack:** `db` (PostGIS 16) + `api` (FastAPI) run with `docker compose up`; `otp` is not added yet (Nov 20 spike).
- **Schema:** six tables created by Alembic migration `3630a67b3ab6` (`users`, `places`, `favorites`, `routes`, `route_stops`, `route_legs`).
- **Data:** `python -m ingest.run_ingest` loads the NYC Public Art Inventory (permanent art) into `places`: 765 places, safe to re-run.
- **API:** `GET /health`, `GET /places` (nearby search, sorted by distance in meters), `GET /places/{place_id}`.
- **Not built yet:** auth, favorites, routes, OTP/fallback routing, the frontend, automated tests (stretch).

## Sections to write
1. **Overview**: what the app does, one paragraph.
2. **System diagram**: React (browser) -> FastAPI -> PostGIS, FastAPI -> OTP; Docker Compose services
   `db`, `api`, `otp` (frontend runs via Vite on the host). Draw it with plain boxes (no MTA logos).
3. **Data flow**
   - Ingestion: the NYC Open Data inventory CSV (`scripts/download_data.sh`) -> `backend/ingest` -> `places` table. The API never calls the art sources.
   - Browse: map -> `GET /places` -> PostGIS (ST_DWithin on geography, on-view filter).
   - Route: `POST /routes` -> `route_builder` -> `otp_client` (or `fallback`) per leg -> saved route/stops/legs.
4. **Data model**: users, places, favorites, routes, route_stops, route_legs. Primary keys are named
   `<entity>_id` (`user_id`, `place_id`, `favorite_id`, `route_id`, `leg_id`); `route_stops` uses the composite key
   `(route_id, position)`. The same names appear in URLs (`/places/{place_id}`) and JSON responses. Mention the additions
   beyond the proposal: `places.borough/artwork_type/is_temporary/installed_on/removed_on`,
   `routes.routing_mode`.
5. **API reference**: table of the MVP endpoints (see the docstrings in `backend/app/routers/`).
6. **Auth**: bcrypt password hashes, JWT Bearer tokens, 401 behaviour, "404 not 403" for others' routes.
7. **Routing**: how a leg is requested (departure time = running clock), OTP vs fallback, honest
   labelling of estimates, the Nov 20 spike result.
8. **Operations**: Docker volumes, migrations (Alembic), ingestion, data downloads, memory needs of OTP.
9. **Testing approach**: MVP is checked by hand (`docker compose exec api python -c ...` loops, `curl`, FastAPI `/docs`); the pytest suite
    (fixtures, fake router) is outlined in `backend/tests/` and is a stretch item.
10. **Limitations and future work (stretch list)**
    - Parks Temporary Art Program as a second source (loader stub exists; the on-view filter is already built)
    - Percent for Art source (needs geocoding + cache)
    - The Met as a place (use `/v1.1/search`)
    - Bus GTFS
    - Leg caching
    - Saved routes list + delete (`GET /routes`, `DELETE /routes/{route_id}`)
    - Place-removal handling: delete routes left with <2 stops, otherwise renumber, reroute and recalculate
      (policy and design in decisions.md)
    - Per-place visit time
    - Auto-optimized stop order, shareable links, cafes, live arrivals, accessibility filters
