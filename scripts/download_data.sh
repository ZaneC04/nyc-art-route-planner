#!/usr/bin/env bash
# scripts/download_data.sh
# ---------------------------------------------------------------------------
# PURPOSE
#   Download every external dataset into data/raw/ so the rest of the project
#   works from LOCAL copies (reproducible, offline-friendly, and the MTA bus
#   files change quarterly, so we keep our own copy).
#
# STATUS: BUILT for the MVP (Nov 18, extended Nov 23). Downloads three files into data/raw/ (all gitignored).
#
# WHAT IT DOES
#   - `fetch <destination> <url>` skips a file that already exists ("have <file>, skipping"), otherwise runs
#     `curl -L -f -o <file>.part <url> && mv <file>.part <file>`. The `.part` name means an interrupted download never
#     leaves a half-file under the real name (delete a stale `.part` by hand). Re-running is safe and cheap.
#   - `set -euo pipefail`; `cd "$(dirname "$0")/.."` (works from any folder); `mkdir -p data/raw`; lists data/raw/ at the end.
#   - Files:
#       data/raw/public_art_inventory.csv   553 KB, 780 rows     https://data.cityofnewyork.us/api/views/2pg3-gcaa/rows.csv?accessType=DOWNLOAD
#       data/raw/nyc-subway-gtfs.zip        5.4 MB (name must contain "gtfs")   https://rrgtfsfeeds.s3.amazonaws.com/gtfs_subway.zip
#       data/raw/new-york.osm.pbf           477 MB (slow)            https://download.geofabrik.de/north-america/us/new-york-latest.osm.pbf
#     Inside the api container the CSV is /data/raw/public_art_inventory.csv (compose mounts ./data at /data).
#   - Next steps after downloading: scripts/clip_osm.sh (clips the OSM file and copies the GTFS zip into otp/data/).
#
# NOT IMPLEMENTED (no `--force` option: delete the file you want to re-download)
#   - STRETCH: data/raw/temporary_art.csv  https://data.cityofnewyork.us/api/views/3r2x-bnmj/rows.csv?accessType=DOWNLOAD
#     (NOT the old data.gov "Directory of Temporary Public Art": its DNS is dead and zhrf-jnt6 is non-tabular),
#     Percent for Art CSV (gzdv-qiga), bus GTFS zips, Met API.
#
# EXIT CODE: 0 when every download worked; non-zero otherwise (curl -f stops the script at the first failing URL).

fetch() {   # usage: fetch <destination> <url>
  if [ -f "$1" ]; then
    echo "have $1, skipping"
    return
  fi
  curl -L -f -o "$1.part" "$2" && mv "$1.part" "$1"
}

set -euo pipefail 
cd "$(dirname "$0")/.."
mkdir -p data/raw
fetch data/raw/public_art_inventory.csv "https://data.cityofnewyork.us/api/views/2pg3-gcaa/rows.csv?accessType=DOWNLOAD"
fetch data/raw/nyc-subway-gtfs.zip "https://rrgtfsfeeds.s3.amazonaws.com/gtfs_subway.zip"
fetch data/raw/new-york.osm.pbf "https://download.geofabrik.de/north-america/us/new-york-latest.osm.pbf"
ls -lh data/raw/
exit 0

