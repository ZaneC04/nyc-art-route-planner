"""backend/app/services/places_query.py: PostGIS queries for places. The "spatial database" showcase.

STATUS: PARTIALLY BUILT (Nov 19, favorites added Nov 24). `get_place`, `search_places` and `favorite_places` are done and checked against the live API.

BUILT
  _place_columns()   the 13 selected columns, shared by both queries: the table columns plus
                     func.ST_Y(geom).label("lat") and func.ST_X(geom).label("lng"). (PostGIS: X = longitude, Y = latitude.)
  get_place(db, place_id) -> Row | None
      One place, NO on-view filter (an expired temporary piece still exists and may be favorited).
  search_places(db, near, radius_m, limit, today) -> list[Row]
      `near` is (lat, lng) or None. `today` is a PARAMETER (not date.today() inside) so any date can be tried.
      Base filter ("on view now"): NOT is_temporary OR (installed_on <= today AND (removed_on IS NULL OR
      removed_on >= today)). It is built inside the function because it depends on `today`.
      near is None : ordered by title, limited. distance_m is not selected.
      near given   : point = ST_SetSRID(ST_MakePoint(lng, lat), 4326)  <- lng FIRST
                     here/point are cast to `geography`, so ST_DWithin(radius_m) and ST_Distance are in METERS
                     (plain geometry in SRID 4326 measures degrees). Adds `distance_m`, ordered nearest first, limited.
      Checked Nov 19 around the Met (40.7794, -73.9632): radius 500 -> 9 places at 207, 217, 222 ... 481 m;
      radius 20000 -> 702 places; radius 50 -> []. The geography cast may stop PostgreSQL from using the GiST
      index; irrelevant at 765 rows (use EXPLAIN and a bbox pre-filter if it ever matters).

  favorite_places(db, user_id) -> list[Row]                                              (added Nov 24, used by GET /favorites)
      select(*_place_columns()) joined to favorites (`.join(Favorite, Favorite.place_id == Place.place_id)`), filtered with
      `.where(Favorite.user_id == user_id)` (the id always comes from the logged-in user, never from the request) and
      `.order_by(Favorite.created_at.desc())`, newest favorite first. No on-view filter: a favorited piece stays in the list.
      Rows have the same fields as get_place (so they fit PlaceOut); distance_m is not selected.

STILL TO BUILD
  nearest_station(db, lat, lng) -> (name, lat, lng, distance_m)       [used only by fallback.py]
      Needs subway station coordinates (a small `stations` table loaded from the GTFS stops.txt, location_type=1,
      about 500 stations, or a bundled JSON). Only build if the OTP spike fails (see docs/decisions.md).
"""
from sqlalchemy import select, func, or_, and_, cast
from sqlalchemy.orm import Session
from geoalchemy2 import Geography
from app.models.place import Place
from datetime import date
from app.models.favorite import Favorite

def _place_columns():
    return [
        Place.place_id, Place.title, Place.artist, Place.description, Place.image_url, Place.borough, Place.artwork_type, Place.source, Place.is_temporary, Place.installed_on, Place.removed_on,
        func.ST_Y(Place.geom).label("lat"),
        func.ST_X(Place.geom).label("lng")
    ]

def get_place(db, place_id):
    
    stmt = select(*_place_columns()).where(Place.place_id == place_id)
    
    return db.execute(stmt).one_or_none()

def search_places(db, near, radius_m, limit, today):
    
    on_view = or_(
    Place.is_temporary.is_(False),
    and_(
        Place.installed_on <= today,
        or_(Place.removed_on.is_(None), Place.removed_on >= today),
    ),
    )

    if near is None:
        stmt = select(*_place_columns()).where(on_view).order_by(Place.title).limit(limit)
    else:
        lat, lng = near
        point = cast(func.ST_SetSRID(func.ST_MakePoint(lng, lat), 4326), Geography)
        here = cast(Place.geom, Geography)
        distance = func.ST_Distance(here, point).label("distance_m")
        within = func.ST_DWithin(here, point, radius_m)

        stmt = (select(*_place_columns(), distance).where(on_view, within).order_by(distance).limit(limit))
    
    return db.execute(stmt).all()

def favorite_places(db, user_id):
    stmt = select(*_place_columns()).join(Favorite, Favorite.place_id == Place.place_id).where(Favorite.user_id == user_id).order_by(Favorite.created_at.desc())
    return db.execute(stmt).all()
