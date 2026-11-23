"""backend/app/routers/places.py: browse art on the map. Public (no login needed).

STATUS: BUILT (Nov 19). Registered in main.py. Try it at http://localhost:8000/docs.

router = APIRouter(prefix="/places", tags=["places"])

GET /places?near=<lat>,<lng>&radius=<meters>&limit=<n>
    Query params (all optional):
        near    "lat,lng" string, e.g. "40.7794,-73.9632", parsed by parse_near() into two floats;
                lat must be -90..90 and lng -180..180.
        radius  meters, default 1000, 1..20000 (Query validation). Only used when `near` is present.
        limit   default 1000, 1..1000. Default is 1000 (not 500) so one call can load every marker (765 places).
    Does    : services/places_query.search_places(). With `near`: only places within `radius` meters, nearest first,
              each with distance_m. Without `near`: all places ordered by title, distance_m = null.
              (The on-view filter hides expired temporary art; all current data is permanent art.)
    200     : list[PlaceOut]; an empty list [] when nothing matches (NOT a 404).
    422     : malformed `near` (not two numbers, out of range): {"detail": "near must be 'lat,lng'"};
              radius <= 0 or > 20000, limit < 1 or > 1000: FastAPI's automatic validation error.

GET /places/{place_id}
    Path    : place_id (int)
    200     : PlaceOut (distance_m = null). Expired temporary art would still be returned here (users may have
              favorited it); only the LIST endpoint hides expired items.
    404     : {"detail": "Place not found"}
    422     : automatic when place_id isn't an integer.

Checked Nov 19 against the running server: radius 500 around the Met -> 9 places nearest first (207, 217, 222 m ...);
near=hello / one number / 999,999 -> 422; radius=0 / 99999 -> 422; limit=2 -> 2 places; /places/999999 -> 404.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.place import PlaceOut
from datetime import date
from app.services.places_query import get_place, search_places

router = APIRouter(prefix="/places", tags=["places"])


@router.get("/{place_id}", response_model=PlaceOut)
def read_place(place_id: int, db: Session = Depends(get_db)):
    place = get_place(db, place_id)
    if place is None:
        raise HTTPException(status_code=404, detail="Place not found")
    return place

def parse_near(near: str) -> tuple[float, float]:
    near = near.split(",")
    
    try:
        if len(near) != 2:
            raise ValueError
        lat, lng = float(near[0]), float(near[1])
    except ValueError:
        raise HTTPException(status_code=422, detail="near must be 'lat,lng'")
    if not (-90 <= lat <= 90 and -180 <= lng <= 180):
        raise HTTPException(status_code=422, detail="near must be 'lat,lng'")
    return (lat, lng)

@router.get("", response_model=list[PlaceOut])
def list_places(
    near: str | None = None,
    radius: int = Query(1000, gt=0, le=20000),
    limit: int = Query(1000, gt=0, le=1000),
    db: Session = Depends(get_db),
):
    near_point = parse_near(near) if near else None
    return search_places(db, near_point, radius, limit, date.today())
