"""backend/ingest/run_ingest.py: entry point for loading art data into the `places` table.

Run:   docker compose exec api python -m ingest.run_ingest
(Express comparison: a one-off seed script, like `node seed.js`.)

The app only ever queries OUR database, never the NYC Open Data sources directly.

TO BUILD
  - Optional CLI args (argparse): `--source inventory|temporary|all` (default all),
    `--file-inventory PATH`, `--file-temporary PATH` (defaults: data/raw/*.csv;
    tests pass data/fixtures/*.csv instead).
  - For each selected source call its `load(db, csv_path)` and print a summary:
        "inventory: 780 read, 766 inserted, 0 updated, 14 skipped (no valid coordinates)"
        "temporary: 577 read, ... skipped (no coordinates), ... skipped (already removed)?"
    Whether to skip expired temporary art at ingest or only filter at query time:
    decided = STORE everything, FILTER at query time (the data stays correct as dates pass).
  - Exit 0 on success. Exit 1 if a CSV is missing (tell the user to run scripts/download_data.sh).
  - Safe to run repeatedly (upsert on (source, source_id)); never create duplicates.
  - One transaction per source, commit at the end of each.

STRETCH sources (not MVP): percent_for_art (needs geocoding), met.
"""
import argparse 
import sys
from pathlib import Path

from app.database import SessionLocal
from ingest.inventory import load

DEFAULT_INVENTORY = '/data/raw/public_art_inventory.csv'

def main():
  parser = argparse.ArgumentParser(description="Load art data into the places table")
  parser.add_argument("--file-inventory", default=DEFAULT_INVENTORY, help="path to the inventory CSV")
  args = parser.parse_args()

  path = Path(args.file_inventory)
  if not path.exists():  
    print(f"Missing {path}. Run scripts/download_data.sh.")
    sys.exit(1)
  db = SessionLocal()
  try:
    summary = load(db, str(path))
  finally:
    db.close()
  print(f'{summary.read} read, {summary.inserted} inserted, {summary.updated} updated, {summary.skipped} skipped')

if __name__ == "__main__":
  main()