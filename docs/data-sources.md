# Data Sources

Link check run **2026-11-16**. Re-check terms before publishing publicly.

## Used in the MVP
| Source | Link | Verified | Notes |
|---|---|---|---|
| Public Art Inventory | https://data.cityofnewyork.us/d/2pg3-gcaa | 780 rows, 766 valid coordinates; **loaded Nov 18: 765 places** | Has Latitude/Longitude. Missing values are the string "NULL". No ID column. License field empty on the catalog: fine for a class/portfolio project; check terms before any commercial use |
| MTA subway GTFS | https://rrgtfsfeeds.s3.amazonaws.com/gtfs_subway.zip | 5.6 MB, valid 2026-11-01 to 2027-05-15 | Name the copy `nyc-subway-gtfs.zip` (must contain "gtfs") |
| Geofabrik NY OSM | https://download.geofabrik.de/north-america/us/new-york-latest.osm.pbf | ~499 MB, redirects to a dated file | Clip to NYC with osmium. Attribution: "© OpenStreetMap contributors" |
| OpenTripPlanner image | https://docs.opentripplanner.org/en/latest/Container-Image/ | Docs + Docker Hub reachable | Pin a release tag; don't use `latest`. Not yet pulled or run |
| MTA developer terms | https://www.mta.info/developers/terms-and-conditions | Page loads, not read | No MTA logos/maps/symbols without a license |

## Stretch (not used in the MVP)
| Source | Link | Notes |
|---|---|---|
| Parks Temporary Art Program (moved to stretch Nov 19) | https://data.cityofnewyork.us/d/3r2x-bnmj | 577 rows, 557 with coordinates. Has Installation/Removal dates (MM/DD/YYYY). Not downloaded yet; `scripts/download_data.sh` only fetches the inventory. Loader stub: `backend/ingest/temporary_art.py` |
| Percent for Art | https://data.cityofnewyork.us/d/gzdv-qiga | 431 rows, **no coordinates**: addresses only, needs geocoding |
| Census Geocoder | https://geocoding.geo.census.gov/geocoder/ | Works; some messy addresses won't match |
| The Met Collection API | https://collectionapi.metmuseum.org/public/collection/v1 | `objects/{id}` works on v1. **v1 `/search` was retired 2026-10-01**: use `/v1.1/search`. Only use images with `isPublicDomain: true` |
| MTA bus GTFS (m, b, q, bx, si) | https://rrgtfsfeeds.s3.amazonaws.com/gtfs_m.zip (etc.) | All respond; contents not inspected |
| MTA elevator status | https://www.mta.info/developers/display-elevators-NYCT | Loads |

## Data quirks (checked 2026-11-16)
- **Borough:** no blank values in the inventory or temporary art. Temporary art has 19 non-standard values
  (e.g. "the Bronx", "All boroughs", "Manhattan/Brooklyn"; 7 of them have coordinates), handled by `normalize_borough`.
- **Coordinates:** inventory 766/780 valid; temporary art 557/577 present. Rows without a usable point are skipped and counted.
- Missing values appear as the string `"NULL"` in the inventory.

## Dead / do not use
- `catalog-old.data.gov/dataset/directory-of-temporary-public-art`: DNS failure.
- NYC Open Data `zhrf-jnt6` ("Directory of Temporary Public Art"): non-tabular, no downloadable rows.
