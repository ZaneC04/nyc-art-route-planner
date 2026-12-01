"""backend/app/schemas/place.py: response shape for places.

STATUS: BUILT (Nov 19). Used by routers/places.py as `response_model`.

class `PlaceOut(BaseModel)` (Pydantic: validates and documents what the API returns; shown in /docs)
    place_id: int
    title: str
    artist: str | None
    description: str | None
    image_url: str | None
    lat: float             <- from ST_Y(geom) in services/places_query.py; the frontend never sees WKB/WKT
    lng: float             <- from ST_X(geom)
    borough: str           <- never null; may be "Multiple boroughs"
    artwork_type: str | None
    source: str
    is_temporary: bool
    installed_on: date | None
    removed_on: date | None
    distance_m: float | None = None   <- only set when the request used ?near=; otherwise null
  `model_config = ConfigDict(from_attributes=True)` lets Pydantic read a database Row (row.title, row.lat, ...)
  instead of requiring a dict. Only `distance_m` has a default: the nullable fields stay REQUIRED so a typo in a
  query shows up as an error instead of silently becoming null.
  PlaceOut will also be embedded in route stops (schemas/route.py) and /favorites responses.
"""

from datetime import date
from pydantic import BaseModel, ConfigDict

class PlaceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    place_id: int
    title: str
    artist: str | None
    description: str | None
    image_url: str | None
    lat: float
    lng: float
    borough: str
    artwork_type: str | None
    source: str
    is_temporary: bool
    installed_on: date | None
    removed_on: date | None
    distance_m: float | None = None