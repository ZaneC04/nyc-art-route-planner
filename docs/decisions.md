# Decision Log

Newest at the bottom. One entry per decision: what, why, date. Use this for the "challenges and
what I learned" slide.

## 2026-11-16: Monorepo
Backend, frontend, OTP config and scripts live in one repo. Simplest for a solo project and one `docker compose up`.

## 2026-11-16: MVP scope cut
Full proposal estimated at ~25-33 h against a ~15 h budget. Moved to stretch: Percent for Art, The Met,
bus GTFS, leg caching, saved-routes list/delete, per-place visit time. Kept: the fuller multi-page frontend (temporary art was kept on
Nov 16 but moved to stretch on Nov 19, see below). See SCHEDULE.md.

## 2026-11-16: Temporary art source (now STRETCH, see 2026-11-19)
Parks Temporary Art Program (`3r2x-bnmj`) replaces the dead data.gov "Directory of Temporary Public Art".
Everything with coordinates is stored; "on view now" is filtered at query time.

## 2026-11-16: Small additions beyond the proposal's data model
`places.borough/artwork_type/is_temporary/installed_on/removed_on`, `routes.routing_mode` (records OTP vs fallback),
`GET /auth/me` (lets the frontend validate a stored token), `GET /health`.

## 2026-11-16: `places.title` (not `name`)
The place's text label is called `title` everywhere (column, `PlaceOut.title`, ingest, queries, frontend), matching
the "Title" column in both source CSVs. Note `routes.title` is a separate, unrelated field (the route's label).

## 2026-11-16: `places.borough` is NOT NULL, with normalization
Both sources have zero blank boroughs (inventory 780/780 standard; temporary art 577 non-blank). But 19 temporary-art
rows use non-standard values ("the Bronx", "All boroughs", "Manhattan/Brooklyn", ...) and 7 of those have coordinates,
so ingest runs `normalize_borough`: standard names stay, "the Bronx" -> "Bronx", multi-borough/"All boroughs" ->
"Multiple boroughs". A row that still ends up without a borough is skipped and counted.

## 2026-11-17: Primary keys named `<entity>_id`; `favorites` keeps a surrogate key
Primary keys are `user_id`, `place_id`, `favorite_id`, `route_id` and `leg_id` (instead of `id`), and the same names
are used in URL parameters (`/places/{place_id}`, `/routes/{route_id}`) and JSON fields (`PlaceOut.place_id`, ...), so the
frontend reads `place.place_id`. `favorites` keeps its own `favorite_id` primary key (nothing references it yet) and
enforces the real rule with `UNIQUE (user_id, place_id)`; the composite-PK alternative was considered and not used.

## 2026-11-16: `places` keys and deliberate denormalization
`places.place_id` is a surrogate key (what favorites/route_stops reference); `UNIQUE (source, source_id)` is the natural
candidate key used only by ingestion for idempotent upserts. Both determine the whole row, so the table is still BCNF
with respect to its keys. Deliberate shortcuts, kept for simplicity/speed: `is_temporary` is derivable from `source`,
`borough` from `geom`, `source` repeats as a string (no lookup table), and `artist` is a single text field (no
`artists` table; only the primary artist is ingested).
**Known limitation:** the inventory has no ID column, so `source_id` is a hash of title/address/coordinates. If the city
edits those fields, a re-ingest inserts a new place instead of updating the old one, orphaning favorites on the old row.
Acceptable for this project (one-time load); would need a stable upstream id or fuzzy matching in production.

## 2026-11-17: Place-removal policy (documented now, built as a stretch feature)
If a place is ever removed, routes containing it are repaired, not left broken: a route that would drop below 2 stops
is deleted; otherwise the stop is removed, positions renumbered 0..N-1, legs re-requested (including the new leg
bridging the neighbours, e.g. stop 2 of 4 removed -> reroute 1 to 3), and `total_minutes`/titles recomputed.
**Consequence for the schema:** `route_stops.place_id` and `route_legs.start_place_id/end_place_id` use RESTRICT (no
`ondelete`), NOT CASCADE. CASCADE would let the database delete the stop before any code could reroute. Only
`favorites` cascades. The repair runs in one transaction in a future `services/place_removal.py`, deleting the place
last; if the router fails it rolls back and the place stays. Not in the MVP: nothing deletes places (ingestion only
inserts/updates), so the case can't occur without adding a delete path. Estimated 2-3 h.

## 2026-11-17: `route_legs` naming and a mandatory path
`route_legs` columns are `start_place_id` / `end_place_id` (not from/to) and the path column is `geom` (matching
`places.geom`), exposed in the API as the GeoJSON field `LegOut.geometry`. `geom` is **NOT NULL**: every leg must
carry a line to draw, so the fallback router must also return one (straight segments, or a 2-point
origin -> destination line) and OTP legs always have the decoded path. Straight-line fallback geometry is drawn dashed in
the UI so it reads as an estimate. A CHECK constraint (`start_place_id <> end_place_id`) backs up the API's
"no duplicate place_ids" rule at the database level.

## 2026-11-17: Alembic setup and the problems it hit
First migration is `3630a67b3ab6` (creates `CREATE EXTENSION postgis` + six tables). Three things to remember:
1. **`include_object` ignores every table that has no model**, not just `spatial_ref_sys`. The `postgis/postgis` image also
   installs the Tiger geocoder and topology add-ons (36 tables in the `tiger` and `topology` schemas); the first
   autogenerate tried to drop all of them. Rule used: skip a table if it was found in the database (`reflected`) and is
   not in `target_metadata.tables`. Trade-off: deleting a model later will not auto-generate its `drop_table`; write it by hand.
2. **GeoAlchemy2 creates the GiST index itself** when it creates a table with a `Geometry` column. Autogenerate also writes an
   explicit `op.create_index('idx_places_geom', ...)`, which fails with "relation already exists". Both that line and the
   matching `drop_index` in `downgrade()` were deleted. `route_legs.geom` has `spatial_index=False`, so it gets no index.
3. **`.env`: `DATABASE_URL`'s password must equal `POSTGRES_PASSWORD`.** Postgres only reads `POSTGRES_PASSWORD` the first time
   the `pgdata` volume is created, so editing it later does not change the stored password. Fix the URL, not the volume.
   Compose reads `.env` when a container is created: use `docker compose up -d --force-recreate api` after editing.
Also: run Alembic as `docker compose exec -u $(id -u):$(id -g) api alembic ...` so generated files are owned by you.
Check tables with `\dt public.*` (plain `\dt` also lists the `tiger`/`topology` add-on tables).

## 2026-11-18: Automated tests moved to stretch
Verification for the MVP is manual: `docker compose exec api python -c ...` loops (the way models and `clean.py` were checked) and
FastAPI's `/docs` page for endpoints. The test files under `backend/tests/` stay as outlines, and `test_clean.py` already lists every
case checked by hand, so they can be turned into a pytest suite (`@pytest.mark.parametrize`) later. Reason: time budget (about 22 h of
MVP work against 9 days).

## 2026-11-18: Inventory ingest details
- `source_id` = first 16 hex chars of sha1 over the lower-cased, cleaned `Title|Address|Latitude|Longitude` (empty parts keep their slot, so
  `('a','','1')` and `('a','1','')` differ). One pair of rows (Frederick Douglass Memorial) is identical, so the inventory yields **765** places from
  766 valid rows. A re-run reports 766 `updated` (both duplicates match an existing id) and the table stays at 765.
- 14 of 780 rows are skipped (no valid NYC coordinates); 483 of the 766 valid rows have an artist (491 counts all 780 rows).
- Points are stored with `WKTElement("POINT(lng lat)", srid=4326)`: longitude FIRST (checked: `Column of Jerash` -> `POINT(-73.842321 40.746509)`).
- The ingest runs inside the `api` container, so compose mounts `./data:/data` and the default CSV path is `/data/raw/public_art_inventory.csv`.
- `row_to_place` is separate from `load` so it can be checked against the CSV without a database.

## 2026-11-19: `/places` design, and temporary art moved to stretch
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

## 2026-11-23: Schedule rebased to finish Fri Nov 27
Nov 20-22 were not worked, so nothing from the OTP spike, auth or routes exists. New target: the whole project is done by Fri Nov 27 (through
Thanksgiving), and the weekend Nov 28-29 is for presentation prep only. Days: Mon spike, Tue auth + favorites, Wed routes, Thu frontend part 1,
Fri frontend part 2 + README. About 15-17 h in 5 days (~3 h/day, vs the original 1-2 h/day). The pre-agreed cut order (OTP -> fallback,
steps display, Favorites page) applies immediately if a day is lost; the frontend (about 7 h on Thu + Fri) is the tightest spot.

## 2026-11-23: OTP vs fallback: OTP WORKS (spike result)
- **Image:** `opentripplanner/opentripplanner:2.10.0` (plain release tag, 294 MB; the other tags on Docker Hub are timestamped rebuilds of 2.11.0).
- **Inputs:** `otp/data/nyc.osm.pbf` (104 MB, NY State clipped with `osmium extract --bbox -74.30,40.45,-73.65,40.95`; all 765 art points fall inside)
  and `nyc-subway-gtfs.zip` (5.4 MB; service window 2026-11-01 .. 2027-05-15). `build-config.json` / `router-config.json` stay `{}` (defaults).
- **Graph build:** about 3 minutes, and it fit inside `-Xmx4g`: 992 stops, 214 patterns, 8,562 walking transfers; `graph.obj` is 143 MB.
- **Test trip:** Met (40.7794, -73.9632) to Brooklyn Bridge Park (40.7000, -73.9967), Tue 2026-11-24 12:00: WALK 1056 s to 86 St, SUBWAY C 1590 s to High St,
  WALK 946 s; total 3592 s. So `ROUTING_MODE=otp` is the plan and `fallback.py` stays an unbuilt safety net.
- **GOTCHA: do not use `--build --save --serve` in one process.** The server then starts WITHOUT the Raptor transit layer and every request that
  uses transit fails with `Index N out of bounds for length 0` (walk-only requests still work). Build once with `--build --save`, then serve with
  `command: --load`. To rebuild after changing the inputs, run a one-off container with `--build --save`.


## 2026-11-23: Routing API style: GraphQL `planConnection`
The legacy REST `/otp/routers/default/plan` endpoint is gone. Use `POST http://otp:8080/otp/gtfs/v1` with the `planConnection` query (not `plan`).
Fields checked against the live schema: `Itinerary { start end duration legs }`, `Leg { mode duration distance from{name lat lon} to{name lat lon}
route{shortName} legGeometry{points} steps{relativeDirection streetName distance} }`. `duration` is in seconds; `legGeometry.points` is an encoded
polyline (precision 5). `dateTime: {earliestDeparture: "2026-11-24T12:00:00-05:00"}` needs a UTC offset (EST is -05:00 until Mar 2027).
Transit legs have `steps: []`: their `from`/`to` stop names and `route.shortName` become the step. Introspection with several `__type` in one query
is rejected as "bad faith"; ask for one type per request. GraphiQL is at `/graphiql`.

## 2026-11-24: Auth uses JWT Bearer tokens (not session cookies)
Login returns a JSON Web Token (a signed note `{sub: user_id, iat, exp}`, signed with `JWT_SECRET`); the frontend sends it as
`Authorization: Bearer <token>`, and `get_current_user` verifies the signature and expiry, so the server stores no sessions.
Considered: (1) **session cookies**: the React dev server (`:5173`) and the API (`:8000`) are different origins, so cookies would need CORS with
credentials, `fetch(..., credentials: "include")`, `SameSite` settings and CSRF protection; (2) **random tokens stored in a `sessions` table**: no JWT
and no cookies, but a new table, a migration and a database lookup on every request (about +30 min). JWT is the smallest change: CORS stays
`allow_credentials=False`, and the PyJWT code is two calls (`jwt.encode`, `jwt.decode`) in `services/security.py`. Passwords are hashed with bcrypt
(only the first 72 bytes count, so the register schema caps the password length). Tokens expire after `ACCESS_TOKEN_EXPIRE_MINUTES` (60); there is no refresh token
and no logout endpoint in the MVP (the frontend just forgets the token).
**Known limitation:** the register password limit is 8-72 CHARACTERS (`Field(min_length=8, max_length=72)`), but bcrypt's limit is 72 BYTES. A 72-character password of multi-byte characters (emoji) would pass the schema and make `hash_password` raise `ValueError` (a 500). Accepted for the MVP; the proper fix is a Pydantic validator that counts `len(password.encode("utf-8"))`. Login has no length rules: `verify_password` returns False for an over-long password, so it is just a failed login.

## 2026-11-24: Favorites API and CORS behaviour
- `POST /favorites/{place_id}` is idempotent: 201 the first time, 200 (same `created_at`) if it already exists, 404 for an unknown place. The status code is
  switched with a `response: Response` parameter. `DELETE` answers 204 with no body, or 404 `Favorite not found` (which is also what another user's favorite looks like).
- `GET /favorites` returns the places themselves (the `PlaceOut` shape, newest favorite first), so the frontend has one place shape; the query lives in
  `places_query.favorite_places()`. The user id always comes from the token, never from the URL or body.
- CORS: only `CORS_ORIGINS` (the React dev server, `http://localhost:5173`) may read responses; `allow_credentials=False` because tokens travel in the `Authorization` header.
- Auth responses: register and login failures never say which part was wrong (login uses one 401 for unknown email and wrong password).
