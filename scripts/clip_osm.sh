#!/usr/bin/env bash
# scripts/clip_osm.sh
# ---------------------------------------------------------------------------
# PURPOSE
#   Cut the whole-state New York OSM file down to NYC so OpenTripPlanner needs
#   far less memory to build its graph.
#
# STATUS: BUILT (Nov 23). Run from anywhere:   ./scripts/clip_osm.sh [--force]
#
# WHAT IT DOES
#   - `set -euo pipefail`, then `cd` to the repo root (works from any folder).
#   - Requires the `osmium` CLI (`sudo apt install osmium-tool`); prints install help and exits 1 if missing.
#   - Input : data/raw/new-york.osm.pbf (477 MB, from download_data.sh) and data/raw/nyc-subway-gtfs.zip.
#     If either is missing it says "Run scripts/download_data.sh first." and exits 1.
#   - Output: otp/data/nyc.osm.pbf (104 MB) made with
#       osmium extract --bbox -74.30,40.45,-73.65,40.95 --overwrite -o <out> <in>
#     (--bbox order is min_lon,min_lat,max_lon,max_lat. All 765 art points lie inside this box.)
#   - Skips the clip when the output already exists unless the first argument is `--force`.
#   - Copies the GTFS zip to otp/data/nyc-subway-gtfs.zip (the name must contain "gtfs") and lists otp/data/.
#
# EXIT CODE: 0 on success (or when it skipped because the output exists); 1 when a tool or input is missing.

set -euo pipefail
cd "$(dirname "$0")/.."

command -v osmium >/dev/null || { echo "osmium not found. Run: sudo apt install osmium-tool" >&2; exit 1; }

IN=data/raw/new-york.osm.pbf
OUT=otp/data/nyc.osm.pbf
GTFS=data/raw/nyc-subway-gtfs.zip

if [ ! -f "$IN" ] || [ ! -f "$GTFS" ]; then
  echo "Missing input. Run scripts/download_data.sh first." >&2
  exit 1
fi

if [ -f "$OUT" ] && [ "${1:-}" != "--force" ]; then
  echo "$OUT already exists (use --force to redo it)"
else
  osmium extract --bbox -74.30,40.45,-73.65,40.95 --overwrite -o "$OUT" "$IN"
fi

cp "$GTFS" otp/data/nyc-subway-gtfs.zip
ls -lh otp/data

