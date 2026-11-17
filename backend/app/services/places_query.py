"""backend/app/services/places_query.py: PostGIS queries for places. The "spatial database" showcase.

TO BUILD
  search_places(db, near: tuple[float, float] | None, radius_m: int, limit: int, today: date) -> list[PlaceOut-like rows]

    Base filter ("on view now"):
        NOT is_temporary OR (installed_on <= today AND (removed_on IS NULL OR removed_on >= today))
        Use `today` as a PARAMETER (not date.today() inside) so tests can control it.

    Without `near`:
        select the places + lat/lng (ST_Y(geom), ST_X(geom)), order by title, apply limit. distance_m = NULL.

    With `near=(lat, lng)`:
        point = ST_SetSRID(ST_MakePoint(lng, lat), 4326)    <- NOTE: lng FIRST
        Filter with ST_DWithin(geom::geography, point::geography, radius_m)
            (cast to geography so the radius is in METERS, not degrees; raw geometry/4326 uses degrees)
        distance_m = ST_Distance(geom::geography, point::geography)
        ORDER BY distance_m ASC, apply limit.
        The GiST index on places.geom speeds up ST_DWithin on geometry; if the geography cast
        prevents index use, check with EXPLAIN and consider ST_DWithin on geometry with a bbox
        pre-filter. ~800 rows means correctness matters more than micro-optimization.

  get_place(db, place_id: int) -> row | None     (same lat/lng derivation, NO on-view filter)

  nearest_station(db, lat, lng) -> (name, lat, lng, distance_m)       [used by fallback.py]
      Needs subway station coordinates. Decide at fallback time: either a small `stations` table
      loaded from the GTFS stops.txt (location_type=1 rows, ~500 stations) or a bundled JSON.
      Only build if the fallback is actually triggered (see docs/decisions.md).
"""
