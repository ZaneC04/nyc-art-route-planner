# Next session: Thu Nov 19 (est. 2.5 h)

**Goal:** `GET /places` (with nearby search) and `GET /places/{place_id}` work in FastAPI's `/docs` page.
**Done when:** `/docs` shows both endpoints; `GET /places?near=40.7794,-73.9632&radius=1000` returns places sorted nearest first with
`distance_m`; `GET /places/{place_id}` returns one place and `/places/999999` returns 404.
Optional if time remains: Temporary Art ingest (`3r2x-bnmj`). **Drop it first if behind.**

## Where things stand (end of Nov 18)
| Done | Notes |
|---|---|
| Docker Compose (`db` + `api`), `.env`, `config.py`, `database.py`, `/health` | `docker-compose.yml` also mounts `./data:/data` |
| All 6 models + Alembic migration `3630a67b3ab6` | tables in `public`; `idx_places_geom` |
| `scripts/download_data.sh` | downloads the inventory CSV only (temporary art, GTFS and OSM still to add) |
| `ingest/clean.py` | all helpers done except `parse_date` (needed for temporary art) |
| `ingest/inventory.py` + `ingest/run_ingest.py` | **765 places loaded**; `python -m ingest.run_ingest` is safe to re-run |
| Docs | SCHEDULE, decisions (Alembic gotchas, ingest details, tests moved to stretch) |

**Not done:** every endpoint, auth, OTP, frontend, temporary art, automated tests (stretch).

## Start-up checklist (5 min)
1. `cd /home/zane/Development/projects/nyc-art-route-planner`; Docker Desktop running (`docker version` shows Client and Server).
2. `docker compose up -d` then `docker compose ps` (db `healthy`, api `running`).
3. `select count(*) from places` should be 765: `docker compose exec db psql -U artroute -d artroute -c "select count(*) from places"`.

## Plan (in this order)
| # | File | Est. | New idea |
|---|---|---|---|
| 1 | `schemas/place.py`: `PlaceOut` | 15 min | **Pydantic response model**; `lat`/`lng` come from the query, not the table |
| 2 | `services/places_query.py`: `get_place`, then `search_places` | 60 min | **PostGIS in SQLAlchemy**: `ST_X/ST_Y`, `ST_DWithin`, `ST_Distance` with `geography` casts (meters, not degrees) |
| 3 | `routers/places.py`: the two routes; register the router in `main.py` | 40 min | **Query parameters** with validation, `Depends(get_db)`, `HTTPException(404)`, `response_model` |
| 4 | Try everything in `/docs` | 15 min | Swagger UI is your test client |
| 5 | (optional) `ingest/temporary_art.py` + `parse_date` | 60 min | Dates, "on view now" filter |

Each file's docstring has the full spec (params, status codes, the "on view" rule). Remember PostGIS points are `(lng, lat)`.
Check a query by hand first: `docker compose exec db psql ... -c "select title, ST_Distance(geom::geography, ST_SetSRID(ST_MakePoint(-73.9632, 40.7794),4326)::geography) as m from places order by m limit 5"`.

## Small loose ends (optional)
- `run_ingest.py` summary line: add the `inventory:` prefix and `(no valid coordinates)` per its docstring.
- Add `PYTHONDONTWRITEBYTECODE=1` to the `api` environment in compose; fix the `main.py` docstring CORS line.
- Decide: `UniqueConstraint('route_id','place_id')` on `route_stops` (needs a new migration if yes).

## After Nov 19 (see SCHEDULE.md)
Nov 20: OTP spike (1-day box; also extend `download_data.sh` for GTFS + OSM) · Nov 21: auth + favorites.
Reminder: the schedule needs about 3 h on Nov 21, 22, 24 and 25. See "Hours check".
