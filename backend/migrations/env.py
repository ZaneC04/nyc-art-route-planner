"""backend/migrations/env.py

Alembic's runtime hook. Alembic imports this file every time you run a migration command.

TO BUILD (this is mostly the file `alembic init` generates, with 3 edits):
  1. Database URL: set it from `app.config.settings.database_url` instead of alembic.ini,
     e.g. config.set_main_option("sqlalchemy.url", settings.database_url).
  2. target_metadata: import `Base` from app.database and import app.models so every
     model class is registered, then set target_metadata = Base.metadata.
     Without this, `--autogenerate` sees no tables and generates empty migrations.
  3. PostGIS: Alembic autogenerate tries to manage PostGIS's own internal tables
     (spatial_ref_sys, etc.). Add an `include_object` filter that ignores them, and make sure the
     FIRST migration runs `CREATE EXTENSION IF NOT EXISTS postgis;`.

FIRST MIGRATION (generate after models exist, then hand-check it):
  - creates the postgis extension
  - creates users, places, favorites, routes, route_stops, route_legs
  - creates a GiST index on places.geom (the nearby search is slow without it)
  - unique constraint on places (source, source_id) so ingestion can be re-run safely
"""
