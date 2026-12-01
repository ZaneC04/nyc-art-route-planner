"""backend/tests/test_ingest.py: ingestion + cleaning tests (use data/fixtures, never the network).

TO BUILD (one test each)
  clean.py  -> the unit tests for these now live in tests/test_clean.py (full case lists written Nov 18).
            The list below is the original outline; move each helper's cases there as you write it.
    - clean_text("NULL") is None; clean_text("  Hi   there ") == "Hi there"
    - parse_coord: valid pair parses; ("", "") -> None; swapped lat/lng -> None; (0, 0) -> None
    - parse_date("09/24/2026") == date(2026, 9, 24); parse_date("") is None
    - normalize_borough: "the Bronx" -> "Bronx"; "All boroughs", "Manhattan/Brooklyn" and
      "Queens, Manhattan, Bronx, and Brooklyn" -> "Multiple boroughs"; "NULL"/"" -> None
    - make_source_id is stable across calls and differs when any part differs
  inventory.py (BUILT Nov 18; checked by hand: 780 read, 765 inserted, 1 updated, 14 skipped; re-run: 0 inserted, 766 updated)
  / temporary_art.py (STRETCH, not built) (with the 20-row fixtures)
    - rows with bad coordinates are skipped and counted
    - loading twice gives the same row count (idempotent), second run reports updates not inserts
    - artist is None (not the string "NULL") when the source has no artist
    - temporary rows get is_temporary=True and parsed installed_on/removed_on
"""
