# Decision Log

Newest at the bottom. One entry per decision: what, why, date. Use this for the "challenges and
what I learned" slide.

## 2026-11-16: Monorepo
Backend, frontend, OTP config and scripts live in one repo. Simplest for a solo project and one `docker compose up`.

## 2026-11-16: MVP scope cut
Full proposal estimated at ~25-33 h against a ~15 h budget. Moved to stretch: Percent for Art, The Met,
bus GTFS, leg caching, saved-routes list/delete, per-place visit time. Kept: temporary art (cheap, shares ingest),
the fuller multi-page frontend. See SCHEDULE.md.

## 2026-11-16: Temporary art source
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

## 2026-11-16: `places` keys and deliberate denormalization
`places.id` is a surrogate key (what favorites/route_stops reference); `UNIQUE (source, source_id)` is the natural
candidate key used only by ingestion for idempotent upserts. Both determine the whole row, so the table is still BCNF
with respect to its keys. Deliberate shortcuts, kept for simplicity/speed: `is_temporary` is derivable from `source`,
`borough` from `geom`, `source` repeats as a string (no lookup table), and `artist` is a single text field (no
`artists` table; only the primary artist is ingested).
**Known limitation:** the inventory has no ID column, so `source_id` is a hash of title/address/coordinates. If the city
edits those fields, a re-ingest inserts a new place instead of updating the old one, orphaning favorites on the old row.
Acceptable for this project (one-time load); would need a stable upstream id or fuzzy matching in production.

## PENDING: OTP vs fallback (decide end of Nov 19)
Outcome of the 1-day spike: _fill in_ (OTP version/tag, API style GraphQL vs REST, graph build time/memory, or why fallback).

## PENDING: Routing API style
GraphQL (`/otp/gtfs/v1`) vs legacy REST, depends on the pinned OTP version. _fill in after the spike_
