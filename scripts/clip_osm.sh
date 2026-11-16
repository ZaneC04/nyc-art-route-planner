#!/usr/bin/env bash
# scripts/clip_osm.sh
# ---------------------------------------------------------------------------
# PURPOSE
#   Cut the whole-state New York OSM file down to NYC so OpenTripPlanner needs
#   far less memory to build its graph.
#
# TO BUILD
#   - `set -euo pipefail`; cd to the repo root.
#   - Require the `osmium` CLI (osmium-tool). If missing, print install help
#     (e.g. `sudo apt install osmium-tool`) and exit 1.
#   - Input : data/raw/new-york.osm.pbf
#   - Output: otp/data/nyc.osm.pbf   (name it .pbf; OTP requires that extension)
#   - Command idea: `osmium extract --bbox <min_lon,min_lat,max_lon,max_lat> -o <out> <in>`
#     Use a bounding box that covers the five boroughs, roughly:
#       min_lon=-74.30  min_lat=40.45  max_lon=-73.65  max_lat=40.95
#     (verify the box visually against the art points, which lie in lat 40.4-41.0, lon -74.4 to -73.6)
#   - Support `--force` to overwrite an existing output file.
#   - Also copy data/raw/nyc-subway-gtfs.zip -> otp/data/nyc-subway-gtfs.zip so one script
#     leaves otp/data/ ready for the container.
#
# SUCCESS: exit 0, otp/data/nyc.osm.pbf exists and is much smaller than the input.
# FAILURE: exit non-zero if inputs are missing (tell the user to run download_data.sh first).

echo "clip_osm.sh is not implemented yet" >&2
exit 1
