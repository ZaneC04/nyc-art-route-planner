"""backend/ingest/run_ingest.py: command-line entry point for loading art data into the `places` table.

STATUS: BUILT for the inventory (Nov 18). The temporary-art source and the `--source` option are STRETCH.

Run (from the project root):
    docker compose exec api python -m ingest.run_ingest
    docker compose exec api python -m ingest.run_ingest --file-inventory /data/raw/other.csv
(Express comparison: a one-off seed script, like `node seed.js`.)

WHAT IT DOES
  - argparse option `--file-inventory` (default /data/raw/public_art_inventory.csv: compose mounts ./data at /data).
  - If the CSV is missing: prints a message telling you to run scripts/download_data.sh and exits with code 1.
  - Opens a session (SessionLocal), calls ingest.inventory.load(), always closes the session (try/finally) and prints
    the summary, e.g. "780 read, 0 inserted, 766 updated, 14 skipped". Exit code 0 on success.
  - Safe to run repeatedly: loads are upserts on (source, source_id).
The app only ever queries OUR database, never the NYC Open Data sources directly.

STRETCH (not built): `--source inventory|temporary|all` and `--file-temporary`, calling ingest.temporary_art.load();
add an "inventory:" prefix to the summary line when a second source exists; percent_for_art (needs geocoding) and met.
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