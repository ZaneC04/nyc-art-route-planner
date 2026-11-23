"""backend/ingest/inventory.py: load the NYC Public Design Commission Outdoor Public Art Inventory into `places`.

STATUS: BUILT (Nov 18). Result of the first load: 780 read, 765 inserted, 1 updated, 14 skipped.
Re-running: 0 inserted, 766 updated, 14 skipped, and the table stays at 765 rows.

Source : https://data.cityofnewyork.us/d/2pg3-gcaa   (local copy: data/raw/public_art_inventory.csv,
         fetched by scripts/download_data.sh; inside the api container it is /data/raw/...)
Checked: 780 rows; 766 have valid NYC coordinates; 483 of those 766 have an artist (491 counts all 780 rows).
         One pair of rows (Frederick Douglass Memorial) is identical, so they share one source_id and one place.
Sample : data/fixtures/inventory_sample.csv (20 rows).

WHAT IT CONTAINS
  SOURCE = "nyc_pdc_inventory"
  LoadSummary        dataclass(read, inserted, updated, skipped)
  row_to_place(row)  one CSV row (dict from csv.DictReader) -> dict ready for the `places` table, or None to skip it.
                     Skips a row with no title, no valid coordinates (about 14), or no borough (0 today). Runs the
                     values through clean.py. `description` is built from type + material, "Created <date>", and
                     "Located at <location>, <address>", skipping any part that is missing; Inscription is left out
                     (some are huge). source_id = make_source_id(raw Title, Address, Latitude, Longitude).
                     Returns "coords" as (lat, lng); load() turns it into the PostGIS point.
                     Kept separate from load() so it can be checked against the CSV without a database.
  load(db, csv_path) -> LoadSummary
                     One transaction: commit at the end, roll back and re-raise on any error. For each row it builds
                     the point with WKTElement("POINT(lng lat)", srid=4326) (lng FIRST) and runs
                     INSERT ... ON CONFLICT (source, source_id) DO UPDATE, so re-running refreshes and never duplicates.
                     `existing` (the source_ids already in the table, read once before the loop) decides whether a row
                     counts as inserted or updated.
"""
from ingest.clean import clean_text, parse_coord, full_name, normalize_borough, make_source_id
from geoalchemy2 import WKTElement
from sqlalchemy.dialects.postgresql import insert
from dataclasses import dataclass
from sqlalchemy import select
from app.models.place import Place
import csv

SOURCE = "nyc_pdc_inventory"
@dataclass
class LoadSummary:
  read: int = 0
  inserted: int = 0
  updated: int = 0
  skipped: int = 0


def row_to_place(row):
    if not row:
      return None
    count = 0
    res = {}
    
    res['title'] = clean_text(row["Title"])
    if not res['title']:
        return None
    
    res['coords'] = parse_coord(row['Latitude'], row['Longitude']) 
    if not res['coords']:
        return None
    
    res['artist'] = full_name(row['Primary Artist First'], row['Primary Artist Middle'], row['Primary Artist Last'])
    
    res['artwork_type'] = clean_text(row['Artwork Type1'])
    
    res['borough'] = normalize_borough(row['Borough'])
    if not res['borough']:
        return None
    
    res['source'] = SOURCE
    
    kind = ", ".join(p for p in (res['artwork_type'], clean_text(row['Material'])) if p)
    created = clean_text(row['Date Created'])
    where = ", ".join(p for p in (clean_text(row['Location Name']), clean_text(row['Address'])) if p)

    sentences = []
    if kind:
        sentences.append(f"{kind}.")
    if created:
        sentences.append(f"Created {created}.")
    if where:
        sentences.append(f"Located at {where}.")
    
    res['description'] = " ".join(sentences) or None

    res['source_id'] = make_source_id(row["Title"], row["Address"], row["Latitude"], row['Longitude'])
    
    res['image_url'] = None
    
    res['is_temporary'] = False
    return res

def load(db, csv_path):
  summary = LoadSummary()
  existing = set(db.execute(select(Place.source_id).where(Place.source == SOURCE)).scalars())
  try:
    with open(csv_path, encoding="utf-8-sig", newline="") as f:
      for row in csv.DictReader(f):
        summary.read += 1
        place = row_to_place(row)
        if not place:
          summary.skipped += 1
          continue
        lat, lng = place.pop("coords")
        place["geom"] = WKTElement(f"POINT({lng} {lat})", srid=4326)
        stmt = insert(Place).values(**place)
        stmt = stmt.on_conflict_do_update(
          index_elements=["source", "source_id"],
          set_={col: stmt.excluded[col] for col in place if col not in ("source", "source_id")},)
        db.execute(stmt)
        if place['source_id'] in existing:
          summary.updated += 1
        else:
          summary.inserted += 1
          existing.add(place['source_id'])
      db.commit()
  except Exception:
      db.rollback()
      raise
  return summary




      