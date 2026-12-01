"""backend/tests/conftest.py: shared pytest fixtures (Express comparison: Jest setup file + helpers).

TO BUILD
  - `db` fixture: a SQLAlchemy session against a TEST database (separate from dev data,
    e.g. DATABASE_URL pointing at db name "artroute_test"). Create schema once per session
    (alembic upgrade head or Base.metadata.create_all with postgis enabled);
    wrap each test in a transaction and roll back afterwards so tests don't leak into each other.
  - `client` fixture: FastAPI `TestClient(app)` with the `get_db` dependency overridden
    (app.dependency_overrides[get_db] = lambda: db).
  - `seeded_places` fixture: loads data/fixtures/inventory_sample.csv (and temporary_art_sample.csv once that stretch loader exists)
    through the real ingest loaders (so fixtures test ingestion too).
  - `auth_headers` fixture: registers a user, logs in, returns {"Authorization": "Bearer <token>"}.
  - `fake_router` fixture: monkeypatches the routing function so route tests never call a real OTP.
"""
