"""backend/app/routers/places.py: browse art on the map. Public (no login needed).

router = APIRouter(prefix="/places", tags=["places"])

TO BUILD

GET /places?near=<lat>,<lng>&radius=<meters>&limit=<n>
    Query params (all optional):
        near    "lat,lng" string, e.g. "40.7794,-73.9632". Parse into two floats;
                lat must be -90..90 and lng -180..180 (better: inside the NYC bounding box).
        radius  meters, default 1000, max 20000. Only used when `near` is present.
        limit   default 500, max 1000. Safety cap.
    Does    : calls services/places_query.search_places(). With `near`: only places within
              `radius` meters, sorted nearest first, each with distance_m. Without `near`:
              ALL currently-on-view places (about 800 rows, fine for the map), distance_m = null.
              Expired temporary art is excluded in both cases.
    200     : list[PlaceOut]; an empty list [] when nothing matches (NOT a 404).
    422     : malformed `near` (not two numbers), radius <= 0 or > 20000.

GET /places/{place_id}
    Path    : place_id (int)
    200     : PlaceOut. Expired temporary art is still returned here (it exists, and users may
              have favorited it); only the LIST endpoint hides expired items.
    404     : {"detail": "Place not found"}
    422     : automatic when place_id isn't an integer.
"""
