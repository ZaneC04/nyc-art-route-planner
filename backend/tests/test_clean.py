"""STRETCH (decided Nov 18): writing these as real pytest tests is deferred; this file is the written-down outline.
backend/tests/test_clean.py: unit tests for ingest/clean.py (pure functions: no DB, no network, no fixtures).

Each case below is one we ran by hand while writing the function on Nov 18, now written down so they run
automatically. Run:  docker compose exec api python -m pytest tests/test_clean.py -v
(Express comparison: a Jest file using test.each([...]).)

TO BUILD with @pytest.mark.parametrize("value, expected", [...]): one test function per helper, one row per case.
Parametrize = run the same test body once for every row, and show each row as its own pass/fail.

  clean_text(value) -> str | None
      None -> None | "" -> None | "  " -> None | "NULL" -> None | " null " -> None | "N/A" -> None
      "  Hello   world " -> "Hello world" | "a\nb" -> "a b" | "0" -> "0"   (real data must survive)

  parse_coord(lat, lng) -> (float, float) | None
      ("40.7", "-73.9") -> (40.7, -73.9) | (" 40.7 ", " -73.9 ") -> (40.7, -73.9)
      ("NULL", "NULL") -> None | (None, "-73.9") -> None | ("40.7", "") -> None
      ("abc", "1") -> None            (must not raise ValueError)
      ("0", "0") -> None              (outside the NYC box)
      ("-73.9", "40.7") -> None       (lat/lng swapped)

  full_name(first, middle, last) -> str | None
      ("Jane", "Q", "Doe") -> "Jane Q Doe" | ("Jane", None, "Doe") -> "Jane Doe"
      ("Jane", "NULL", "Doe") -> "Jane Doe"            (the "NULL" string is the common case in the CSV)
      ("  Jane ", " ", "Doe") -> "Jane Doe" | (None, None, "Doe") -> "Doe"
      (None, None, None) -> None | ("NULL", "NULL", "NULL") -> None | ("", "", "") -> None

  normalize_borough / make_source_id / parse_date: cases are listed in tests/test_ingest.py; move them here
  when you write each function.

  Real-data check (not a unit test; keep as a small script or a test marked to skip when the CSV is absent):
      all 780 rows of data/raw/public_art_inventory.csv -> 766 parse_coord results, 14 None.
"""
