# Next session: Wed Nov 18 (est. 2 h)

**Goal:** the Public Art Inventory is loaded into `places` by an ingest script you can re-run safely.
**Done when:** `docker compose exec api python -m ingest.run_ingest` prints about
`inventory: 780 read, 766 inserted, 0 updated, 14 skipped`, a second run inserts 0 (updates ~766), and
`select count(*), borough from places group by borough` looks right (Manhattan about 369, Brooklyn 152, ...).

## Where things stand (end of Nov 17)
| Done | Notes |
|---|---|
| Docker Compose (`db` + `api`), `.env`, `config.py`, `database.py`, `/health` | `.env` `DATABASE_URL` password now matches `POSTGRES_PASSWORD` |
| All 6 models + `models/__init__.py` | user, place, favorite, route, route_stop, route_leg |
| Alembic + first migration `3630a67b3ab6` applied | 6 tables in `public`; `idx_places_geom` (gist) on `places` |
| Docs | SCHEDULE progress log, decisions (Alembic gotchas), NEXT_SESSION |

**Not done / open:** ingest, every endpoint, auth, OTP, frontend. `data/raw/` is empty and `scripts/download_data.sh` is
still a stub that exits 1, so you must fetch the CSV first (step 1). Branch is `feature/backend`; check `git status`
and commit the Nov 16-17 work (see loose ends).

## Start-up checklist (5 min)
1. `cd /home/zane/Development/projects/nyc-art-route-planner`
2. Docker Desktop running? `docker version` shows Client **and** Server.
3. `docker compose up -d` then `docker compose ps` (db `healthy`, api `running`).
4. `http://localhost:8000/health` returns `{"status":"ok","db":"ok"}`.
5. `docker compose exec api alembic current` shows `3630a67b3ab6 (head)`.

## Plan (in this order)
| # | What | Est. | New idea |
|---|---|---|---|
| 1 | Get the CSV into `data/raw/public_art_inventory.csv` (write `scripts/download_data.sh` for the inventory, or download it by hand from https://data.cityofnewyork.us/d/2pg3-gcaa and save as that name) | 15 min | `curl -L -o`; the `raw/` folder is gitignored |
| 2 | `ingest/clean.py`: `clean_text`, `parse_coord`, `parse_date`, `full_name`, `normalize_borough`, `make_source_id` | 40 min | Pure functions, easy to test with `data/fixtures/inventory_sample.csv` |
| 3 | `ingest/inventory.py`: read CSV with `csv.DictReader`, build a Place per row, **upsert** with `INSERT ... ON CONFLICT (source, source_id) DO UPDATE` | 45 min | PostgreSQL upsert via `sqlalchemy.dialects.postgresql.insert`; geometry via `ST_SetSRID(ST_MakePoint(lng, lat), 4326)` (lng first!) |
| 4 | `ingest/run_ingest.py`: argparse, call `load`, print the summary, exit 1 if the CSV is missing | 20 min | `python -m ingest.run_ingest` |

**Tests:** automated pytest tests are a STRETCH item (decided Nov 18). Check helpers by hand with `docker compose exec api python -c "..."` loops. The cases are written down in `backend/tests/test_clean.py` (outline) for later.

Test the helpers first on their own: `docker compose exec api python -c "from ingest.clean import parse_coord; print(parse_coord('40.7','-73.9'))"`.
Each file's docstring has the full spec (rules, counts to expect).

## Small loose ends (optional, 5 min each)
- Delete the leftovers from Alembic init: `backend/alembic.ini.stub` and `backend/migrations_stub/`.
- **Commit** the work (nothing from Nov 16-17 is committed yet).
- Add `PYTHONDONTWRITEBYTECODE=1` to the `api` environment in compose (root-owned `__pycache__` in `backend/`).
- `main.py` docstring still says `settings.cors_origins`; the property is `cors_origin_list`.
- Pin the remaining unpinned packages in `requirements.txt` if any are left.
- Decide: add `UniqueConstraint('route_id','place_id')` to `route_stops`? (needs a new migration if yes)

## After Nov 18 (see SCHEDULE.md)
Nov 19: `/places` endpoints (+ temp art if time) · Nov 20: OTP spike (1-day box) · Nov 21: auth + favorites.
Reminder: the schedule needs about 3 h on Nov 21, 22, 24 and 25. See "Hours check".
