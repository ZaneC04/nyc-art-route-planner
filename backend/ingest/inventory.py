"""backend/ingest/inventory.py: load the NYC Public Design Commission Outdoor Public Art Inventory.

Source : https://data.cityofnewyork.us/d/2pg3-gcaa   (local copy: data/raw/public_art_inventory.csv)
Checked: 780 rows; 766 have valid NYC coordinates. 491 have an artist.
         Manhattan 369, Brooklyn 152, Queens 109, Bronx 86, Staten Island 64.
Sample : data/fixtures/inventory_sample.csv (20 rows) for tests.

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
    borough      = normalize_borough(Borough); borough is NOT NULL, so skip + count a row without one
                   (0 expected: all 780 rows have a standard borough)
    source       = "nyc_pdc_inventory"
    source_id    = make_source_id(Title, Address, Latitude, Longitude)   <- the CSV has no id column
    image_url    = None (no images in this dataset)
    is_temporary = False
  Upsert (INSERT .. ON CONFLICT (source, source_id) DO UPDATE) so re-running refreshes values
  and never duplicates.
  Duplicate Title+Address+coords rows inside the CSV would collapse into one place via
  source_id: that is acceptable; report it as `updated`.

  Success: returns counts. Failure: raise on unreadable file/missing required columns with a
  clear message (don't half-load: whole source in one transaction).
"""
