# NYC Art Route Planner

Discover public art in NYC, save favorites, and build a 2-5 stop day route using public transit.

**Status (Nov 19):** in progress. Built: Docker stack (`db` + `api`), six database tables via Alembic, ingestion of the NYC Public
Art Inventory (765 permanent art places), and `GET /places` (nearby search) + `GET /places/{place_id}`. Not built yet: OTP routing,
auth, favorites, routes, the frontend. Files marked `STATUS: BUILT` in their docstring are done; the rest still contain only a
`TO BUILD` outline. Work through [docs/SCHEDULE.md](docs/SCHEDULE.md) day by day; the next step is in [docs/NEXT_SESSION.md](docs/NEXT_SESSION.md).

## Stack
React + Leaflet (frontend) · FastAPI (API) · PostgreSQL + PostGIS · OpenTripPlanner · JWT + bcrypt · Docker Compose

## Layout
```
backend/    FastAPI app, DB models, migrations, ingestion scripts, tests
frontend/   React + Leaflet single-page app
otp/        OpenTripPlanner config + (gitignored) GTFS/OSM data
scripts/    data download, OSM clipping, OTP smoke test
data/       raw/ (gitignored downloads), fixtures/ (small committed samples for tests)
docs/       schedule, architecture (written later), data sources, decision log
```

## Setup
Filled in at the end (Nov 25). Target: `cp .env.example .env && docker compose up`.

## Data attribution
Map data © OpenStreetMap contributors. Art data: NYC Open Data. Transit data: MTA static GTFS.
This project does not use MTA logos or maps.
