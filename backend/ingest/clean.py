"""backend/ingest/clean.py: small shared helpers for messy CSV values.

Facts found while checking the real data on 2026-11-16:
  - Missing values appear as the literal string "NULL" (and sometimes empty strings or spaces).
  - Latitude/Longitude arrive as TEXT; 14 of 780 inventory rows have none/invalid values.
  - Temporary art rows can have blank coordinates (e.g. "various streetlight poles") and
    dates formatted MM/DD/YYYY.

TO BUILD (pure functions, no DB, easy to unit test with data/fixtures)
  clean_text(value: str | None) -> str | None
      strip; return None for "", "NULL", "null", "N/A"; collapse internal whitespace.

  parse_coord(lat: str|None, lng: str|None) -> tuple[float, float] | None
      Convert both to float. Return None if either is missing/unparseable OR the point is
      outside the NYC bounding box (lat 40.4-41.0, lng -74.4 to -73.6). This also catches
      swapped lat/lng and zeros. Returns (lat, lng); callers build the PostGIS point as (lng, lat).

  parse_date(value: str | None) -> date | None
      MM/DD/YYYY -> date; None for blank/invalid.

  full_name(first, middle, last) -> str | None
      "First Middle Last" skipping NULL parts; None if all parts missing.

  normalize_borough(value: str | None) -> str | None
      clean_text first; None if blank. Map to one of: "Manhattan", "Brooklyn", "Queens", "Bronx",
      "Staten Island". Strip a leading "the " ("the Bronx" -> "Bronx"), case-insensitive.
      Anything naming several boroughs or "All boroughs" (contains "/", ",", or "all") ->
      "Multiple boroughs". Unknown single values: return them cleaned, don't invent a borough.
      (places.borough is NOT NULL, so callers skip rows that return None.)

  make_source_id(*parts: str) -> str
      Stable id for sources with no id column: sha1 of the lower-cased, stripped parts joined by "|",
      first 16 hex chars. Same input row -> same id on every run (keeps upserts idempotent).
"""
