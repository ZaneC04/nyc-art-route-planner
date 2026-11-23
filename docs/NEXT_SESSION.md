# Next session: Tue Nov 24 (est. 3 h): auth + favorites API (+ CORS)

**Goal:** register and log in from `/docs`, and use the token to add, list and remove favorites.
**Done when:** `POST /auth/register` and `POST /auth/login` work; `GET /auth/me` with the token returns your user; with the token you can
`POST /favorites/{place_id}`, `GET /favorites` (a list of `PlaceOut`) and `DELETE /favorites/{place_id}`; without a token those return 401;
`main.py` has the CORS middleware (the React dev server on `http://localhost:5173`).

## Where things stand (end of Mon Nov 23)
| Done | Notes |
|---|---|
| Docker stack: `db` + `api` + **`otp`** | `docker compose up -d`; otp serves the saved graph with `--load` on :8080 |
| 6 models + Alembic migration `3630a67b3ab6` | tables exist, `users` and `favorites` are empty |
| 765 permanent art places + `GET /places`, `GET /places/{place_id}` | checked live |
| **OTP spike: DONE, OTP works** | `scripts/otp_smoke_test.sh` prints `OK: 3 legs, 60 min, modes: WALK SUBWAY WALK`; `scripts/download_data.sh`, `scripts/clip_osm.sh` built; API facts for the Python client are in `services/otp_client.py`'s docstring |
| Docs | SCHEDULE rebased to finish Fri Nov 27; decisions has the OTP result and the `--build --save --serve` gotcha |

**Not done:** auth, favorites, `/routes` (needs `otp_client.py`, `route_builder.py`), the frontend. Temporary art and the pytest suite are stretch.

## Start-up checklist (5 min)
1. `cd /home/zane/Development/projects/nyc-art-route-planner`; Docker Desktop running.
2. `docker compose up -d` and `docker compose ps` (db healthy, api and otp running; otp takes about 15 s).
3. `./scripts/otp_smoke_test.sh` still prints OK (optional but quick); `http://localhost:8000/docs` opens.

## Plan (in this order; each file's docstring has the full spec)
| # | File | Est. | New idea |
|---|---|---|---|
| 1 | `services/security.py`: bcrypt hash/verify, create/decode a JWT | 30 min | Password hashing and JSON Web Tokens (`bcrypt`, `PyJWT`) |
| 2 | `schemas/auth.py`: `RegisterIn`, `LoginIn`, `TokenOut`, `UserOut` | 15 min | Request-body validation with Pydantic (`EmailStr`, min password length) |
| 3 | `dependencies.py`: `get_current_user` | 30 min | A FastAPI dependency that reads `Authorization: Bearer <token>` and loads the user (the nearest thing to Express auth middleware) |
| 4 | `routers/auth.py`: `POST /auth/register`, `POST /auth/login`, `GET /auth/me` | 40 min | Status codes (201, 401, 409), duplicate-email handling |
| 5 | `schemas/favorite.py` + `routers/favorites.py`: add, list, remove | 45 min | Joining favorites to places, `UniqueConstraint` as the "already favorited" rule |
| 6 | `main.py`: CORS middleware and the three new `include_router` lines | 15 min | Browsers block cross-origin requests unless the API says otherwise |

Try each in `/docs` (the "Authorize" button takes the token). Cut order if time is short: nothing here, auth + favorites are in the "never drop" list.

## Small loose ends (optional, 5 min each)
- Add `PYTHONDONTWRITEBYTECODE=1` to the `api` environment in compose.
- `main.py`: `/health` does not check the database yet.
- `alembic.ini` line `sqlalchemy.url = settings.database_url` is an unused placeholder (env.py overrides it).
- Decide: `UniqueConstraint('route_id','place_id')` on `route_stops` (needs a new migration if yes).
- `JWT_SECRET` in `.env` should be a real random value: `python3 -c "import secrets; print(secrets.token_hex(32))"`.

## After Tuesday (see SCHEDULE.md; the project must be done by Fri Nov 27, weekend = presentation)
Wed Nov 25: `otp_client.py` + `route_builder.py` + `POST /routes` / `GET /routes/{route_id}` (3-4.5 h) · Thu Nov 26 (Thanksgiving): frontend scaffold, map, login (3 h) ·
Fri Nov 27: favorites, route builder, route line, README, clean-clone test (4 h). About 3 h/day: see "Hours check" and the cut order in SCHEDULE.md.
