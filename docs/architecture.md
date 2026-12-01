# Architecture

How the NYC Art Route Planner is built. Scope and the reasons behind each choice are in [scope.md](scope.md) and [decisions.md](decisions.md).

## 1. Overview
The app lets a visitor browse 765 permanent public-art places from the NYC Public Art Inventory on a map, save favorites (after
creating an account), and pick 2-5 places to build a one-day route. For every pair of consecutive stops the backend asks
OpenTripPlanner (OTP) for the fastest trip by walking and subway, adds a flat 30 minutes at each stop, and returns the whole timeline:
arrival time per stop, minutes per leg, the walk/subway steps, a line to draw on the map, and the total time. Routes are saved per user.

## 2. System diagram
```
 Browser (React + Leaflet, Vite dev server :5173)
        |  JSON over HTTP, Authorization: Bearer <JWT>
        v
 +---------------------------- Docker Compose ----------------------------+
 |  api  (FastAPI :8000)  --SQL-->  db  (PostgreSQL 16 + PostGIS :5432)    |
 |     |                                                                    |
 |     +--GraphQL (planConnection)-->  otp  (OpenTripPlanner 2.10 :8080)    |
 |                                       reads a saved graph built from     |
 |                                       MTA subway GTFS + NYC OSM extract  |
 +--------------------------------------------------------------------------+
```
The frontend runs on the host with Vite, not in a container. It is the only thing that talks to the browser; the browser never talks to
OTP or the database. Compose services: `db`, `api`, `otp`.

## 3. Data flow
- **Ingestion (offline, run manually):** `scripts/download_data.sh` downloads the inventory CSV -> `python -m ingest.run_ingest` cleans it
  and upserts it into `places` (safe to re-run; 765 places). The API never calls the art sources.
- **Browse:** map page -> `GET /places` (all places, or `?near=lat,lng&radius=` with PostGIS `ST_DWithin` on `geography`, nearest first).
- **Route:** `POST /routes` -> `routers/routes.py` -> `services/route_builder.build_route`:
  1. reject a start time whose New York date is outside 2026-11-01 .. 2027-05-15 (the subway GTFS window; OTP would return a long walk instead);
  2. load the places one by one in the order given (the order is the itinerary);
  3. running clock: each stop arrives at `clock`, departs 30 min later, and the leg to the next stop is requested for that real
     departure time (train frequency depends on the time of day); `services/otp_client.get_leg` returns duration, geometry and steps;
  4. totals: `travel_minutes = round(sum(leg seconds) / 60)`, `total_minutes = travel_minutes + 30 * stops`;
  5. save the route, its stops and its legs in ONE transaction (all or nothing; any failure rolls back and saves nothing);
  6. `route_to_out` rebuilds the response and recomputes arrival/departure times from `start_time`, the visit minutes and the leg durations.
- **Fetch:** `GET /routes/{route_id}` -> the same `route_to_out`, only for the route's owner.

## 4. Data model
Six tables, created by Alembic migration `3630a67b3ab6`. Primary keys are named `<entity>_id` and the same names appear in URLs and JSON.
| Table | Purpose and notable columns |
|---|---|
| `users` | `user_id`, unique `email` (stored lower-case), `password_hash` (bcrypt), `created_at` |
| `places` | `place_id`, `title`, `artist`, `description`, `image_url`, `geom` (PostGIS point, GiST index `idx_places_geom`), `borough`, `artwork_type`, `source` + `source_id` (unique together, used for upserts), `is_temporary`, `installed_on`, `removed_on` |
| `favorites` | `favorite_id`, `user_id`, `place_id` (unique together: one favorite per user and place), `created_at`; deleted with the user or the place (CASCADE) |
| `routes` | `route_id`, `user_id`, `title`, `start_time`, `total_minutes`, `routing_mode` (`otp`), `created_at` |
| `route_stops` | composite key `(route_id, position)`, `place_id`, `visit_minutes` |
| `route_legs` | `leg_id`, `route_id`, `leg_index` (unique with `route_id`), `start_place_id`, `end_place_id` (must differ: check constraint), `duration_seconds`, `geom` (PostGIS LineString), `steps` (JSONB) |
Beyond the original proposal: `places.borough/artwork_type/is_temporary/installed_on/removed_on` and `routes.routing_mode`.
Arrival and departure times are NOT stored; they are recomputed from `start_time`, the visit minutes and the leg durations.
`route_stops` and `route_legs` reference places with RESTRICT, so a place used in a saved route cannot be deleted by accident; routes, stops, legs and
favorites are deleted with their user (CASCADE).

## 5. API
| Endpoint | Notes |
|---|---|
| `GET /health` | `{"status": "ok"}` (does not check the database) |
| `GET /places`, `GET /places/{place_id}` | public; `near`, `radius` (1-20000 m, default 1000), `limit` (1-1000, default 1000); 404 for an unknown id |
| `POST /auth/register`, `POST /auth/login`, `GET /auth/me` | 201 / 409 / 422; login returns `{access_token}`; one 401 message for a wrong email or password |
| `POST /favorites/{place_id}`, `GET /favorites`, `DELETE /favorites/{place_id}` | login required; POST is idempotent (201 then 200); GET is newest first; DELETE is 204 |
| `POST /routes` | login required; body `{place_ids: [2-5 distinct ids, in order], start_time, title?}`; 201 `RouteOut` (stops, legs with GeoJSON geometry and steps, `total_minutes`, `travel_minutes`); 404 unknown place; 422 bad input, start time outside the feed window, or no transit route; 502 OTP unavailable |
| `GET /routes/{route_id}` | login required; 404 for a missing route AND for another user's route |
Interactive docs: http://localhost:8000/docs. Per-endpoint detail is in the docstrings of `backend/app/routers/`.

## 6. Auth
- Passwords are hashed with bcrypt. Registration requires 8-72 characters (bcrypt 5 refuses more than 72 BYTES; the schema counts characters, so a
  72-character password made of multi-byte characters is a known edge case, see decisions.md).
- Login returns a JWT (HS256, 60 minutes, claims `sub` and `exp`; decoding requires both and pins the algorithm). Clients send it as
  `Authorization: Bearer <token>`. Every problem with a token (expired, tampered, missing claims, `alg: none`) is the same 401.
- `get_current_user` is a FastAPI dependency used by favorites and routes. A route that belongs to someone else is a 404, not a 403, so
  the API does not reveal that it exists.
- CORS allows only the React dev origin (`CORS_ORIGINS`, default http://localhost:5173) with `allow_credentials=False`, because auth is a
  header, not a cookie.
- The frontend keeps the token in `localStorage`. That is simple but readable by any script on the page, so an XSS bug would expose it
  (a trade-off recorded in decisions.md; the alternative was an HttpOnly cookie, which also needs CSRF protection).

## 7. Routing
- `services/otp_client.get_leg` sends one GraphQL `planConnection` request per leg to OTP (`/otp/gtfs/v1`), asking for up to 5
  itineraries for the given departure time, and keeps the FASTEST (OTP's list is not sorted best-first; see "Bug fix: routes came back walking-only" in decisions.md).
- Each OTP leg becomes one step: `WALK` ("Walk to X") or `SUBWAY` ("Take the 7 from A to B", line as plain text). Geometry is the
  decoded polyline of every OTP leg, concatenated, saved as a PostGIS LineString.
- A leg can be walk-only when walking is the fastest option (for example two nearby places).
- OTP errors never leak: connection problems, HTTP errors, bad JSON or a GraphQL `errors` entry become `RoutingUnavailableError` (502);
  zero itineraries become `NoRouteFoundError` (422). The `routing_mode` setting (`otp` | `fallback`) is stored on each route; the
  fallback estimator was designed but never needed because OTP works.
- Only the subway GTFS feed is loaded, so bus routes are not possible yet.

## 8. Frontend
React 19 + React Router + react-leaflet, built with Vite (`frontend/`).
| File | Role |
|---|---|
| `main.jsx` | mounts the app inside `BrowserRouter`; Leaflet CSS; explicit marker icon URLs (needed for production builds) |
| `App.jsx` | auth state (token in localStorage, user from `GET /auth/me`), top bar, routes `/`, `/login`, `/favorites` (protected) |
| `api/client.js` | the only code that calls the backend: a `fetch` wrapper (Bearer header, readable errors with `.status`) plus one function per endpoint |
| `pages/MapPage.jsx` | holds places, the selected stops (ordered, max 5), the built route and the favorite ids |
| `components/MapView.jsx`, `PlaceMarker.jsx`, `RouteLine.jsx` | the map, one marker + popup per place, the route polyline |
| `components/RouteBuilder.jsx`, `Steps.jsx` | side panel: stops, start time, Generate, errors, totals, timeline, expandable steps per leg |
| `pages/LoginPage.jsx`, `FavoritesPage.jsx` | log in / create account; the saved places list |
Coordinate order: places carry `lat`/`lng`; route geometry is GeoJSON `[lng, lat]` and is swapped to `[lat, lng]` for Leaflet in `RouteLine`.
The map shows "© OpenStreetMap contributors". No MTA logos, maps or line icons are used; subway lines are plain text.

## 9. Operations
- **Run:** see the README setup section. `docker compose up -d` starts `db`, `api` and `otp`; the frontend is `npm install && npm run dev` in `frontend/`.
- **Volumes:** `pgdata` (database), `./backend:/app` (code, so edits reload), `./data:/data` (downloads and ingest input), `./otp/data` (OTP inputs
  and the saved graph).
- **Migrations:** Alembic (`docker compose exec api alembic upgrade head`). `include_object` skips PostGIS's own tables.
- **OTP:** build the graph once with `docker compose run --rm otp --build --save` (about 3 minutes), then serve it with `--load`. Do not
  combine `--build --save --serve` (transit requests then fail). The big downloads and the graph are gitignored; a fresh clone must rebuild them.
- **Secrets:** `.env` is gitignored; `JWT_SECRET` has no default and the API refuses to start without it.

## 10. Testing approach
There is no automated suite in the repo (a stretch item). The MVP was checked manually, one piece at a time, and every file's docstring
records what was checked:
- backend: `curl`, FastAPI `/docs`, and `docker compose exec api python -c ...` loops against the live stack (including a second user,
  bad inputs, and `docker compose stop otp` for the 502);
- frontend: the real components were driven with throwaway jsdom scripts against the live API (clicking markers, typing into the login
  form, building routes, comparing the panel with the API's numbers) plus manual browser checks. Those scripts are not committed;
  real map tiles and marker appearance can only be judged in a browser.
- Bug found by using the app: walking-only legs (OTP lists a slow walk first). Issue, fix and how it was tested are in decisions.md ("Bug fix: routes came back walking-only").

## 11. Limitations and future work
Not built (all intentionally out of the MVP):
- Automated pytest suite, including a regression test for the OTP itinerary choice (mock OTP with a slow walk listed first)
- "Walk only vs subway" mode toggle (needs a mode option through the schema, `build_route` and `otp_client`)
- Bus routes (needs the bus GTFS feeds loaded)
- Parks Temporary Art Program as a second source (loader stub exists; the on-view filter is already built); Percent for Art; the Met
- Leg caching; per-place visit time; auto-optimized stop order; reordering stops in the UI
- Saved routes list and delete (`GET /routes`, `DELETE /routes/{route_id}`)
- Place-removal handling: delete routes left with fewer than 2 stops, otherwise renumber, reroute and recalculate (policy in decisions.md)
- Frontend: numbered markers for route stops, a retry button for failed place loading, "Search this area", auto-logout on a 401 after load
- Shareable links, cafes, live arrivals, accessibility filters
