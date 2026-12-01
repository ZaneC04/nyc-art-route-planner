"""backend/ingest/temporary_art.py: load NYC Parks "Temporary Art Program" (dataset 3r2x-bnmj).

STATUS: STRETCH, NOT BUILT (moved out of the MVP on Nov 19: the MVP map shows permanent art only).
Needs, in order: a `temporary_art.csv` download in scripts/download_data.sh, `parse_date` in clean.py, this loader,
and a `--source temporary` option in run_ingest.py. Nothing in the API or `places_query.py` has to change: the
"on view now" filter and the places columns (is_temporary, installed_on, removed_on) already exist. About 1 hour.

Source : https://data.cityofnewyork.us/d/3r2x-bnmj   (local: data/raw/temporary_art.csv)
Checked: 577 rows; 557 have latitude/longitude. Years run through 2026.
Sample : data/fixtures/temporary_art_sample.csv (20 rows) for tests.
(The older data.gov "Directory of Temporary Public Art" is dead / non-tabular; do not use it.)

CSV columns (exact header names):
  Program/Initiative, Year, Title, Artist, Partner, Site Location, Borough, Site Type,
  Project Type, Latitude, Longitude, Installation, Removal

TO BUILD   load(db, csv_path) -> LoadSummary(read, inserted, updated, skipped)
  For each row:
    title        = clean_text(Title); skip if missing
    coords       = parse_coord(Latitude, Longitude); skip + count when None
                   (about 20 rows, e.g. "various streetlight poles": no single point to map)
    artist       = clean_text(Artist)
    description  = e.g. "<Project Type> at <Site Location>. Presented by <Partner> (<Program/Initiative>, <Year>)."
    artwork_type = clean_text(Project Type)
    borough      = normalize_borough(Borough)   <- needed here: 19 of 577 rows have values like
                   "the Bronx", "All boroughs", "Manhattan/Brooklyn" (7 of those have coordinates).
                   No blanks. Skip + count a row if the result is None (borough is NOT NULL).
    source       = "nyc_parks_temporary_art"
    source_id    = make_source_id(Title, Site Location, Installation, Latitude, Longitude)
    is_temporary = True
    installed_on = parse_date(Installation)      (MM/DD/YYYY)
    removed_on   = parse_date(Removal)           (blank = no end date known)
  Store EVERYTHING that has valid coordinates, including already-removed pieces.
  "On view now" is applied at QUERY time (services/places_query.py), so the data stays right as
  dates pass without re-ingesting.
  Same upsert behaviour as inventory.py.

  Heads-up when testing: a piece can have installed_on in the future (not yet on view), so
  the on-view rule needs BOTH bounds, not just removed_on.
  Cut this loader first if the schedule slips (see docs/SCHEDULE.md "If you fall behind").
"""
