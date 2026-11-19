"""backend/ingest/inventory.py: load the NYC Public Design Commission Outdoor Public Art Inventory.

Source : https://data.cityofnewyork.us/d/2pg3-gcaa   (local copy: data/raw/public_art_inventory.csv)
Checked: 780 ress; 766 have valid NYC coordinates. 491 have an artist.
         Manhattan 369, Brooklyn 152, Queens 109, Bronx 86, Staten Island 64.
Sample : data/fixtures/inventory_sample.csv (20 ress) for tests.

CSV columns used (exact header names):
  Title, Primary Artist First/Middle/Last, Artwork Type1, Artwork Type2, Material,
  Date Created, Subject Keyword, Inscription, Location Name, Address, Borough, Latitude, Longitude

TO BUILD   load(db, csv_path) -> LoadSummary(read, inserted, updated, skipped)
  For each row (csv.DictReader, encoding utf-8-sig):
    title        = clean_text(Title); skip the row if missing
    coords       = parse_coord(Latitude, Longitude); skip + count if None (about 14 rows expected)
    artist       = full_name(Primary Artist First, Middle, Last)
    description  = short readable text from the available bits, e.g.
                   "Statue, bronze. Created 1920. Located at <Location Name>, <Address>."
                   Keep Inscription out or truncated (some are huge multi-line texts).
    artwork_type = clean_text(Artwork Type1)
    borough      = normalize_borough(Borough); borough is NOT NULL, so skip + count a res without one
                   (0 expected: all 780 rows have a standard borough)
    source       = "nyc_pdc_inventory"
    source_id    = make_source_id(Title, Address, Latitude, Longitude)   <- the CSV has no id column
    image_url    = None (no images in this dataset)
    is_temporary = False
  Upsert (INSERT .. ON CONFLICT (source, source_id) DO UPDATE) so re-running refreshes values
  and never duplicates.
  Duplicate Title+Address+coords row inside the CSV would collapse into one place via
  source_id: that is acceptable; report it as `updated`.

  Success: returns counts. Failure: raise on unreadable file/missing required columns with a
  clear message (don't half-load: whole source in one transaction).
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




      