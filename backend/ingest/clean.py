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
from datetime import date
import hashlib

STANDARD = {
    "manhattan": "Manhattan", 
    "brooklyn": "Brooklyn", 
    "queens": "Queens",
    "bronx": "Bronx", 
    "staten island": "Staten Island"
}

def clean_text(val: str | None) -> str | None:
    if not val:
        return None
    val = val.strip()
    val = " ".join(val.split())
    if len(val) < 1 or val.upper() == "NULL" or val.lower() == "null" or val.upper() == "N/A":
        return None
    return val

def parse_coord(lat: str|None, lng: str|None) -> tuple[float, float] | None:
    lat, lng = clean_text(lat), clean_text(lng)
    if not lat or not lng:
        return None
    try:
        lat_float, lng_float = float(lat), float(lng)
    except ValueError:
        return None
    if 40.4 <= lat_float <= 41.0 and -74.4 <= lng_float <= -73.6:
        return (lat_float, lng_float)
    return None

def parse_date(val: str | None) -> date | None:
    if not val:
        return None

def full_name(first, middle, last) -> str | None:
    name = [first, middle, last]
    name = [clean_text(word) for word in name]
    name = " ".join([word for word in name if word])
    if len(name) < 1:
        return None
    return name

def normalize_borough(value: str | None) -> str | None:
    value = clean_text(value)
    if not value:
        return None
    if value.lower().startswith("the "):
        value = value[4:]
    value_copy = value.lower()
    if "/" in value_copy or "," in value_copy or "all" in value_copy.split():
        return "Multiple boroughs"
    if value_copy in STANDARD:
        return STANDARD[value_copy]
    return value

def make_source_id(*parts: str) -> str:
    res = []
    for part in parts:
        part = clean_text(part) or ""
        res.append(part.lower())
    res = "|".join(res)
    res = hashlib.sha1(res.encode()).hexdigest()
    return res[:16]

