"""backend/app/models/route_leg.py: `route_legs` table (travel between two consecutive stops).

A route with N stops has N-1 legs. Each leg stores what the router (OTP or fallback)
returned, so reopening a route never calls OTP again.

TO BUILD: class `RouteLeg(Base)`, __tablename__ = "route_legs"
    id                integer, primary key
    route_id          FK -> routes.id, ON DELETE CASCADE, indexed
    leg_index         integer, 0-based (leg 0 = stop 0 -> stop 1)
    from_place_id     FK -> places.id
    to_place_id       FK -> places.id
    duration_seconds  integer, NOT NULL  <- total door-to-door travel time for this leg
    geometry          Geometry("LINESTRING", srid=4326), nullable
                      <- path to draw on the map. Null for fallback legs that only know
                         a straight line (store the straight line instead if easy).
    steps             JSONB, NOT NULL  <- list of step objects, see schema in schemas/route.py:
                      [{"mode": "WALK"|"SUBWAY"|"BUS", "instruction": str,
                        "duration_seconds": int, "distance_m": int|null,
                        "line": str|null,      # e.g. "A", from OTP route short name
                        "from_name": str|null, "to_name": str|null}]
  Unique: (route_id, leg_index)

  STRETCH: leg caching. A separate cache keyed by (from_place_id, to_place_id, departure
  hour bucket) so repeat legs skip OTP entirely.
"""
