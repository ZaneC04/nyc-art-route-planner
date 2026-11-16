# NYC Art Route Planner

Discover public art in NYC, save favorites, and build a 2-5 stop day route using public transit.

**Status:** project skeleton. Every code file currently contains only a docstring/comment block
describing what to build. Work through [docs/SCHEDULE.md](docs/SCHEDULE.md) day by day.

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
