"""backend/app/schemas/place.py: response shape for places.

TO BUILD
  PlaceOut
      place_id: int
      title: str
      artist: str | None
      description: str | None
      image_url: str | None
      lat: float            <- derived from geom (ST_Y); the frontend never sees WKB/WKT
      lng: float            <- derived from geom (ST_X)
      borough: str                <- never null (NOT NULL column); may be "Multiple boroughs"
      artwork_type: str | None
      source: str
      is_temporary: bool
      installed_on: date | None
      removed_on: date | None
      distance_m: float | None   <- only set when the request used ?near=; otherwise null
  A PlaceOut is also embedded inside route stops (schemas/route.py) and /favorites responses.
  The ORM stores a geometry; build lat/lng in services/places_query.py with ST_X/ST_Y
  rather than in the schema.
"""
