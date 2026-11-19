#!/usr/bin/env bash
# scripts/download_data.sh
# ---------------------------------------------------------------------------
# PURPOSE
#   Download every external dataset into data/raw/ so the rest of the project
#   works from LOCAL copies (reproducible, offline-friendly, and the MTA bus
#   files change quarterly, so we keep our own copy).
#
# TO BUILD
#   - `set -euo pipefail`; cd to the repo root (derive from this script's path).
#   - mkdir -p data/raw
#   - Use `curl -L -f -o <dest> <url>` (follow redirects, fail on HTTP errors).
#   - Skip a download if the file already exists unless --force is passed.
#   - Files to fetch (verified working on 2026-11-16):
#       data/raw/public_art_inventory.csv
#         https://data.cityofnewyork.us/api/views/2pg3-gcaa/rows.csv?accessType=DOWNLOAD
#       data/raw/temporary_art.csv
#         https://data.cityofnewyork.us/api/views/3r2x-bnmj/rows.csv?accessType=DOWNLOAD
#         (NOT the old data.gov "Directory of Temporary Public Art": its DNS is dead and
#          the NYC Open Data version zhrf-jnt6 is non-tabular)
#       data/raw/nyc-subway-gtfs.zip
#         https://rrgtfsfeeds.s3.amazonaws.com/gtfs_subway.zip   (~5.6 MB; keep "gtfs" in name)
#       data/raw/new-york.osm.pbf
#         https://download.geofabrik.de/north-america/us/new-york-latest.osm.pbf
#         (~500 MB, redirects to a dated file; this is the slow one)
#   - Print the size of each file when done.
#
# SUCCESS: exit 0, all four files present in data/raw/.
# FAILURE: exit non-zero with the failing URL printed (curl -f handles HTTP errors).
#
# STRETCH (not MVP): Percent for Art CSV (gzdv-qiga), bus GTFS zips, Met API.

set -euo pipefail 
cd "$(dirname "$0")/.."
mkdir -p data/raw
curl -L -f -o data/raw/public_art_inventory.csv "https://data.cityofnewyork.us/api/views/2pg3-gcaa/rows.csv?accessType=DOWNLOAD"
ls -lh data/raw/
exit 0

