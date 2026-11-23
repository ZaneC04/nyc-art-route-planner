"""backend/ingest/clean.py: small shared helpers for messy CSV values.

STATUS: PARTIALLY BUILT (Nov 18). Everything the inventory ingest needs is done and checked by hand
(including 766 of 780 real inventory rows giving a valid coordinate). `parse_date` is still a stub:
only the stretch temporary-art loader needs it.

Pure functions (no DB), used by ingest/inventory.py. Facts found while checking the real data (2026-11-16):
  - Missing values appear as the literal string "NULL" (and sometimes empty strings or spaces).
  - Latitude/Longitude arrive as TEXT; 14 of 780 inventory rows have none/invalid values.
  - Temporary art rows (stretch) can have blank coordinates and dates formatted MM/DD/YYYY.

BUILT
  STANDARD (dict)   lower-case borough name -> properly spelled borough, used by normalize_borough.
  clean_text(value) -> str | None
      strip + collapse internal whitespace; None for None, "", "NULL"/"null", "N/A" (case-insensitive).
  parse_coord(lat, lng) -> (lat, lng) | None
      clean_text, float(), try/except ValueError, and the NYC bounding box (lat 40.4-41.0, lng -74.4 to -73.6),
      which also rejects swapped values and zeros. Returns (lat, lng); callers build the point as (lng, lat).
  full_name(first, middle, last) -> str | None
      "First Middle Last", skipping missing parts ("NULL" included); None if all are missing.
  normalize_borough(value) -> str | None
      None if blank; strips a leading "the "; "/" or "," or the word "all" -> "Multiple boroughs"; the five standard
      boroughs get their proper capitalization; unknown single values are returned cleaned (a borough is never invented).
      The word check is on whole words so "Allston" is not treated as "all".
  make_source_id(*parts) -> str
      sha1 of the cleaned, lower-cased parts joined by "|" (missing parts keep their empty slot so positions
      can't shift), first 16 hex chars. Same input row -> same id on every run, which keeps upserts idempotent.

STILL TO BUILD (stretch)
  parse_date(value) -> date | None      MM/DD/YYYY -> date; None for blank/invalid. (Currently a stub: it always returns None.)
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

