# Scope and roadmap

What the project includes, what was deliberately left out, and why. Design reasons are in [decisions.md](decisions.md); how the pieces fit is in
[architecture.md](architecture.md).

## MVP (built)
- Auth: register and login (bcrypt + JWT)
- Places from the NYC Public Art Inventory (permanent art, 765 places) with a nearby search (PostGIS)
- Favorites (API, a toggle in each map popup, and a Favorites page)
- `POST /routes` (2-5 stops) through OpenTripPlanner and `GET /routes/{route_id}`
- React + Leaflet frontend: Login, Map and Favorites pages; a route builder that shows the route line, the walk and subway steps, and the total time
- Docker Compose services: `db` (PostGIS), `api`, `otp`

The MVP is subway-only (the MTA subway GTFS feed) and shows permanent art only.

## Stretch (not built)
- Parks Temporary Art Program (`3r2x-bnmj`) as a second place source: `ingest/temporary_art.py`, `parse_date` and a `scripts/download_data.sh` line.
  The "on view now" filter in `services/places_query.py` already exists, so loading temporary art needs no query changes.
- Percent for Art as a source (needs geocoding and a geocode cache)
- The Met as a place (use `/v1.1/search`; v1 search was retired)
- Bus routes (needs the bus GTFS feeds loaded) and a "walk only vs subway" mode toggle
- Leg-result caching in the database
- Saved-routes list page, `GET /routes` and `DELETE /routes/{route_id}`
- Per-place visit time (the MVP uses a flat 30 minutes per stop)
- Place-removal handling (`services/place_removal.py`): delete routes left with fewer than 2 stops, otherwise reroute and recalculate. The database
  uses RESTRICT on place foreign keys so this logic cannot be bypassed (see decisions.md).
- Automated pytest suite (`backend/tests/*`; the `test_clean.py` cases are written down as an outline). The MVP was verified manually:
  `docker compose exec api python -c ...` loops and the `/docs` page for endpoints.
- Auto-optimized stop order, shareable links, cafes, live arrivals, accessibility filters

The ordered "what to build next" list is in the README.

## Constraints
- Show "© OpenStreetMap contributors" on the map.
- No MTA logos, maps or line icons: subway lines are plain text.
- Only the MTA subway feed is loaded, and trips must start inside its service window (2026-11-01 to 2027-05-15).
