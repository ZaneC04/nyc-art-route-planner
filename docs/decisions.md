# Decision Log

One entry per decision or problem: what was decided or found, and why. Entries are grouped by topic, roughly in the order the system was built.

## Monorepo
Backend, frontend, OTP config and scripts live in one repo. Simplest for a small project and one `docker compose up`.

## MVP scope cut
The full proposal was larger than the time available, so these moved to stretch: Percent for Art, The Met, bus GTFS, leg caching,
saved-routes list/delete, per-place visit time (and, later, temporary art; see "/places design" below). Kept: the multi-page frontend.
See [scope.md](scope.md).

## Temporary art source (now STRETCH, see "/places design" below)
Parks Temporary Art Program (`3r2x-bnmj`) replaces the dead data.gov "Directory of Temporary Public Art".
Everything with coordinates is stored; "on view now" is filtered at query time.

## Small additions beyond the proposal's data model
`places.borough/artwork_type/is_temporary/installed_on/removed_on`, `routes.routing_mode` (records OTP vs fallback),
`GET /auth/me` (lets the frontend validate a stored token), `GET /health`.

## `places.title` (not `name`)
The place's text label is called `title` everywhere (column, `PlaceOut.title`, ingest, queries, frontend), matching
the "Title" column in both source CSVs. Note `routes.title` is a separate, unrelated field (the route's label).

## `places.borough` is NOT NULL, with normalization
Both sources have zero blank boroughs (inventory 780/780 standard; temporary art 577 non-blank). But 19 temporary-art
rows use non-standard values ("the Bronx", "All boroughs", "Manhattan/Brooklyn", ...) and 7 of those have coordinates,
so ingest runs `normalize_borough`: standard names stay, "the Bronx" -> "Bronx", multi-borough/"All boroughs" ->
"Multiple boroughs". A row that still ends up without a borough is skipped and counted.

## Primary keys named `<entity>_id`; `favorites` keeps a surrogate key
Primary keys are `user_id`, `place_id`, `favorite_id`, `route_id` and `leg_id` (instead of `id`), and the same names
are used in URL parameters (`/places/{place_id}`, `/routes/{route_id}`) and JSON fields (`PlaceOut.place_id`, ...), so the
frontend reads `place.place_id`. `favorites` keeps its own `favorite_id` primary key (nothing references it yet) and
enforces the real rule with `UNIQUE (user_id, place_id)`; the composite-PK alternative was considered and not used.

## `places` keys and deliberate denormalization
`places.place_id` is a surrogate key (what favorites/route_stops reference); `UNIQUE (source, source_id)` is the natural
candidate key used only by ingestion for idempotent upserts. Both determine the whole row, so the table is still BCNF
with respect to its keys. Deliberate shortcuts, kept for simplicity/speed: `is_temporary` is derivable from `source`,
`borough` from `geom`, `source` repeats as a string (no lookup table), and `artist` is a single text field (no
`artists` table; only the primary artist is ingested).
**Known limitation:** the inventory has no ID column, so `source_id` is a hash of title/address/coordinates. If the city
edits those fields, a re-ingest inserts a new place instead of updating the old one, orphaning favorites on the old row.
Acceptable for this project (one-time load); would need a stable upstream id or fuzzy matching in production.

## Place-removal policy (documented; built as a stretch feature)
If a place is ever removed, routes containing it are repaired, not left broken: a route that would drop below 2 stops
is deleted; otherwise the stop is removed, positions renumbered 0..N-1, legs re-requested (including the new leg
bridging the neighbours, e.g. stop 2 of 4 removed -> reroute 1 to 3), and `total_minutes`/titles recomputed.
**Consequence for the schema:** `route_stops.place_id` and `route_legs.start_place_id/end_place_id` use RESTRICT (no
`ondelete`), NOT CASCADE. CASCADE would let the database delete the stop before any code could reroute. Only
`favorites` cascades. The repair runs in one transaction in a future `services/place_removal.py`, deleting the place
last; if the router fails it rolls back and the place stays. Not in the MVP: nothing deletes places (ingestion only
inserts/updates), so the case can't occur without adding a delete path.

## `route_legs` naming and a mandatory path
`route_legs` columns are `start_place_id` / `end_place_id` (not from/to) and the path column is `geom` (matching
`places.geom`), exposed in the API as the GeoJSON field `LegOut.geometry`. `geom` is **NOT NULL**: every leg must
carry a line to draw, so the fallback router must also return one (straight segments, or a 2-point
origin -> destination line) and OTP legs always have the decoded path. Straight-line fallback geometry is drawn dashed in
the UI so it reads as an estimate. A CHECK constraint (`start_place_id <> end_place_id`) backs up the API's
"no duplicate place_ids" rule at the database level.

## Alembic setup and the problems it hit
First migration is `3630a67b3ab6` (creates `CREATE EXTENSION postgis` + six tables). Three things to remember:
1. **`include_object` ignores every table that has no model**, not just `spatial_ref_sys`. The `postgis/postgis` image also
   installs the Tiger geocoder and topology add-ons (36 tables in the `tiger` and `topology` schemas); the first
   autogenerate tried to drop all of them. Rule used: skip a table if it was found in the database (`reflected`) and is
   not in `target_metadata.tables`. Trade-off: deleting a model later will not auto-generate its `drop_table`; write it manually.
2. **GeoAlchemy2 creates the GiST index itself** when it creates a table with a `Geometry` column. Autogenerate also writes an
   explicit `op.create_index('idx_places_geom', ...)`, which fails with "relation already exists". Both that line and the
   matching `drop_index` in `downgrade()` were deleted. `route_legs.geom` has `spatial_index=False`, so it gets no index.
3. **`.env`: `DATABASE_URL`'s password must equal `POSTGRES_PASSWORD`.** Postgres only reads `POSTGRES_PASSWORD` the first time
   the `pgdata` volume is created, so editing it later does not change the stored password. Fix the URL, not the volume.
   Compose reads `.env` when a container is created: use `docker compose up -d --force-recreate api` after editing.
Also: run Alembic as `docker compose exec -u $(id -u):$(id -g) api alembic ...` so generated files are owned by the host user.
Check tables with `\dt public.*` (plain `\dt` also lists the `tiger`/`topology` add-on tables).

## Automated tests moved to stretch
Verification for the MVP is manual: `docker compose exec api python -c ...` loops (the way models and `clean.py` were checked) and
FastAPI's `/docs` page for endpoints. The test files under `backend/tests/` stay as outlines, and `test_clean.py` already lists every
case checked manually, so they can be turned into a pytest suite (`@pytest.mark.parametrize`) later. Reason: limited time.

## Inventory ingest details
- `source_id` = first 16 hex chars of sha1 over the lower-cased, cleaned `Title|Address|Latitude|Longitude` (empty parts keep their slot, so
  `('a','','1')` and `('a','1','')` differ). One pair of rows (Frederick Douglass Memorial) is identical, so the inventory yields **765** places from
  766 valid rows. A re-run reports 766 `updated` (both duplicates match an existing id) and the table stays at 765.
- 14 of 780 rows are skipped (no valid NYC coordinates); 483 of the 766 valid rows have an artist (491 counts all 780 rows).
- Points are stored with `WKTElement("POINT(lng lat)", srid=4326)`: longitude FIRST (checked: `Column of Jerash` -> `POINT(-73.842321 40.746509)`).
- The ingest runs inside the `api` container, so compose mounts `./data:/data` and the default CSV path is `/data/raw/public_art_inventory.csv`.
- `row_to_place` is separate from `load` so it can be checked against the CSV without a database.

## `/places` design, and temporary art moved to stretch
- **Scope:** the MVP map shows permanent art only (the 765 inventory places). Temporary art (`ingest/temporary_art.py`, `parse_date`, a
  `temporary_art.csv` download) is a stretch item. Nothing else changes: the `places` columns `is_temporary/installed_on/removed_on`, the
  `normalize_borough` helper and the "on view now" filter already exist, so adding it later is one loader plus one download line.
- **Response shape:** `PlaceOut` has `lat`/`lng` (from `ST_Y`/`ST_X` on `geom`) and `distance_m` (set only for `?near=`); the frontend never sees WKB.
  Routes return a database `Row` and Pydantic reads it with `from_attributes=True`.
- **Meters, not degrees:** distance and radius use `geom::geography` casts. On `geography`, PostgreSQL may not use the GiST index on
  `geom`; irrelevant at 765 rows.
- **`today` is a parameter** of `search_places`, so the on-view rule can be tried with any date.
- **`limit` default is 1000 (max 1000)**, changed from the planned 500, so one `GET /places` call can load every marker.
- **`near` is a `lat,lng` string**, parsed by `parse_near`; wrong shape or lat outside -90..90 / lng outside -180..180 -> 422.
- **Empty results** are `200 []`, not a 404. An unknown `place_id` is a 404 `Place not found`.

## OTP vs fallback: OTP works
- **Image:** `opentripplanner/opentripplanner:2.10.0` (plain release tag, 294 MB; the other tags on Docker Hub are timestamped rebuilds of 2.11.0).
- **Inputs:** `otp/data/nyc.osm.pbf` (104 MB, NY State clipped with `osmium extract --bbox -74.30,40.45,-73.65,40.95`; all 765 art points fall inside)
  and `nyc-subway-gtfs.zip` (5.4 MB; service window 2026-11-01 .. 2027-05-15). `build-config.json` / `router-config.json` stay `{}` (defaults).
- **Graph build:** about 3 minutes, and it fit inside `-Xmx4g`: 992 stops, 214 patterns, 8,562 walking transfers; `graph.obj` is 143 MB.
- **Test trip:** Met (40.7794, -73.9632) to Brooklyn Bridge Park (40.7000, -73.9967), Tue 2026-11-24 12:00: WALK 1056 s to 86 St, SUBWAY C 1590 s to High St,
  WALK 946 s; total 3592 s. So `ROUTING_MODE=otp` is the plan and `fallback.py` stays an unbuilt safety net.
- **GOTCHA: do not use `--build --save --serve` in one process.** The server then starts WITHOUT the Raptor transit layer and every request that
  uses transit fails with `Index N out of bounds for length 0` (walk-only requests still work). Build once with `--build --save`, then serve with
  `command: --load`. To rebuild after changing the inputs, run a one-off container with `--build --save`.


## Routing API style: GraphQL `planConnection`
The legacy REST `/otp/routers/default/plan` endpoint is gone. Use `POST http://otp:8080/otp/gtfs/v1` with the `planConnection` query (not `plan`).
Fields checked against the live schema: `Itinerary { start end duration legs }`, `Leg { mode duration distance from{name lat lon} to{name lat lon}
route{shortName} legGeometry{points} steps{relativeDirection streetName distance} }`. `duration` is in seconds; `legGeometry.points` is an encoded
polyline (precision 5). `dateTime: {earliestDeparture: "2026-11-24T12:00:00-05:00"}` needs a UTC offset (EST is -05:00 until Mar 2027).
Transit legs have `steps: []`: their `from`/`to` stop names and `route.shortName` become the step. Introspection with several `__type` in one query
is rejected as "bad faith"; ask for one type per request. GraphiQL is at `/graphiql`.

## Auth uses JWT Bearer tokens (not session cookies)
Login returns a JSON Web Token (a signed note `{sub: user_id, iat, exp}`, signed with `JWT_SECRET`); the frontend sends it as
`Authorization: Bearer <token>`, and `get_current_user` verifies the signature and expiry, so the server stores no sessions.
Considered: (1) **session cookies**: the React dev server (`:5173`) and the API (`:8000`) are different origins, so cookies would need CORS with
credentials, `fetch(..., credentials: "include")`, `SameSite` settings and CSRF protection; (2) **random tokens stored in a `sessions` table**: no JWT
and no cookies, but a new table, a migration and a database lookup on every request. JWT is the smallest change: CORS stays
`allow_credentials=False`, and the PyJWT code is two calls (`jwt.encode`, `jwt.decode`) in `services/security.py`. Passwords are hashed with bcrypt
(only the first 72 bytes count, so the register schema caps the password length). Tokens expire after `ACCESS_TOKEN_EXPIRE_MINUTES` (60); there is no refresh token
and no logout endpoint in the MVP (the frontend just forgets the token).
**Known limitation:** the register password limit is 8-72 CHARACTERS (`Field(min_length=8, max_length=72)`), but bcrypt's limit is 72 BYTES. A 72-character password of multi-byte characters (emoji) would pass the schema and make `hash_password` raise `ValueError` (a 500). Accepted for the MVP; the proper fix is a Pydantic validator that counts `len(password.encode("utf-8"))`. Login has no length rules: `verify_password` returns False for an over-long password, so it is just a failed login.

## Favorites API and CORS behaviour
- `POST /favorites/{place_id}` is idempotent: 201 the first time, 200 (same `created_at`) if it already exists, 404 for an unknown place. The status code is
  switched with a `response: Response` parameter. `DELETE` answers 204 with no body, or 404 `Favorite not found` (which is also what another user's favorite looks like).
- `GET /favorites` returns the places themselves (the `PlaceOut` shape, newest favorite first), so the frontend has one place shape; the query lives in
  `places_query.favorite_places()`. The user id always comes from the token, never from the URL or body.
- CORS: only `CORS_ORIGINS` (the React dev server, `http://localhost:5173`) may read responses; `allow_credentials=False` because tokens travel in the `Authorization` header.
- Auth responses: register and login failures never say which part was wrong (login uses one 401 for unknown email and wrong password).

## Routes API details
- `GET /routes/{route_id}` filters by route_id AND user_id in one query, so a missing route and someone else's route both return 404 (not 403).
- The response timeline (arrive_at / depart_at) is recomputed from `routes.start_time`, visit minutes and leg durations instead of being stored.
- `travel_minutes` is `round(sum(leg seconds) / 60)` in both `build_route` and `route_to_out`; floor division in one of them would differ from the stored `total_minutes` by a minute.
- Error mapping: PlaceNotFoundError 404, StartTimeOutOfRangeError 422, NoRouteFoundError 422, RoutingUnavailableError 502.

## Bug fix: routes came back walking-only (pick the fastest of 5 OTP itineraries, not the first of 1)

**Issue.** Routes built in the browser showed a single "Walk to Destination" step for some legs, with long walking times (for example an
86-90 min walk) even though a subway trip existed. Totals were inflated (a 3-stop route showed 220 min).

**Root cause.** `services/otp_client.py` asked OTP for `first: 1` itinerary and used it. OTP's `planConnection` does NOT return the best
itinerary first. For 307th Infantry Memorial Grove -> 369th Infantry Regiment Memorial at noon the list was: 90 min walk-only FIRST, then
47-52 min trips with a subway leg. The original design (and the docstring) wrongly assumed "the first itinerary is the best one".
It only affects some pairs (1 of the 6 pairs tried), which is why most routes looked fine.

**Fix.** Two edits in `otp_client.py`: the query asks for `first: 5`, and `get_leg` picks
`min(edges, key=lambda e: e["node"]["duration"])` (the fastest itinerary). A short hop between nearby places still comes out as a walk,
because walking really is the fastest option there. Asking for 5 costs no extra time (0.16-0.8 s per call, same as 1).

**How it was found and tested** (all manually against the live Docker stack; there is no automated suite yet):
1. Reproduced against OTP directly (GraphQL, `first: 5`) for the same pair at 12:00, 13:43 and 23:30: the 90 min walk-only itinerary was
   listed first every time, with 45-52 min subway itineraries after it. The Bronx -> 307th Grove pair had a subway trip first (no bug).
2. Compared `first: 1` and `first: 5` on 6 place pairs: same latency, and the minimum duration was equal or better (one pair 63 -> 62 min).
3. After the fix, called `get_leg` inside the `api` container for 4 pairs at 12:00 New York time: the problem pair became a 48 min trip
   (walk 20, subway line 3 for 16, walk 12); Bronx -> 307th Grove stayed 43 min (A train); Brooklyn -> Midtown 32 min (subway);
   two points about 300 m apart stayed a 6 min walk (correct).
4. Built the same 3-place route through the real `POST /routes`: 201, total 220 -> 178 min, `total_minutes == travel_minutes + visit minutes`,
   leg 2 went from an 86 min walk to a 44 min subway trip. The test route was deleted afterwards.
5. Checked manually in the browser (the walk, subway, walk steps show under each leg).
Routes saved before the fix keep their old slow legs (they are stored in the database); building them again gives the new result.

**Gaps / future work.**
- STRETCH: an automated regression test. A pytest with a mocked OTP response whose `edges` list has a slow walk first, asserting that
  `get_leg` returns the fastest. (The automated suite is already a stretch item, see "Automated tests moved to stretch".)
- STRETCH: a "walk only vs subway" toggle and bus routes. Only the subway GTFS feed is loaded, so bus is not possible yet.

## Frontend decisions
- **Stack:** Vite + React 19 + React Router + react-leaflet, plain `fetch` (no axios), plain `useState` (no Redux or Context library). One
  file, `api/client.js`, talks to the backend; snake_case JSON is converted to camelCase only at that boundary (`createRoute`).
- **Token in `localStorage`** (key `nyc_art_token`), sent as a Bearer header. Simple, but any script on the page can read it, so an XSS bug
  would expose it; an HttpOnly cookie avoids that but needs CSRF handling. Accepted for the MVP. Expiry (60 min) shows up as a 401 message;
  only the first `GET /auth/me` check logs the user out automatically.
- **State lives in `MapPage`:** the selected stops (place objects in picked order, max 5), the built route and the favorite ids, because the map,
  the popups and the side panel all need them. Changing the selection clears the route so a stale line and timeline never stay on screen.
- **Times:** the API returns UTC; the panel formats them in `America/New_York`. The start time input is a `datetime-local` string, sent without an
  offset, which the API reads as New York time.
- **Steps are collapsed** in a native `<details>` under each stop so the 320 px panel stays readable. Subway lines are plain text (no MTA icons).
- **Favorites:** the heart is part of `PlaceMarker`; a separate `FavoriteButton` component was not needed (its stub file is unused). It updates after the API call succeeds, and a
  failed call leaves it unchanged. Logged-out users see "Log in to save favorites." and the route button also asks them to log in.
- **Marker icons** are imported and set in `main.jsx`, because Vite inlines Leaflet's PNGs into the CSS in production builds and Leaflet then cannot guess
  the image path (markers would be broken images). `npm run dev` worked without it.
- **Lint:** `npm run lint` gives 0 errors and one intended warning (`RouteLine`'s effect re-frames the map only when a new route arrives).
- **Not built, by choice:** a walk-only vs subway toggle (needs a mode option through the API) and bus routes (only the subway feed is loaded).
