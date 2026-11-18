"""backend/app/models/route_leg.py: `route_legs` table (travel between two consecutive stops).

A route with N stops has N-1 legs. Each leg stores what the router (OTP or fallback)
returned, so reopening a route never calls OTP again.

TO BUILD: class `RouteLeg(Base)`, __tablename__ = "route_legs"
    leg_id            integer, primary key
    route_id          FK -> routes.route_id, ON DELETE CASCADE, indexed
    leg_index         integer, 0-based (leg 0 = stop 0 -> stop 1)
    start_place_id    FK -> places.place_id, NO ondelete (RESTRICT, see docs/decisions.md)
    end_place_id      FK -> places.place_id, NO ondelete (RESTRICT)
    duration_seconds  integer, NOT NULL  <- total door-to-door travel time for this leg
    geom              Geometry("LINESTRING", srid=4326), NOT NULL
                      <- path drawn on the map, always present. OTP legs: the decoded route path.
                         Fallback legs: a straight line (origin -> station -> station -> destination, or
                         a 2-point origin -> destination line). Needs >= 2 points. Exposed in the API as
                         the GeoJSON field `geometry` (LegOut).
    steps             JSONB, NOT NULL  <- list of step objects, see schema in schemas/route.py:
                      [{"mode": "WALK"|"SUBWAY"|"BUS", "instruction": str,
                        "duration_seconds": int, "distance_m": int|null,
                        "line": str|null,      # e.g. "A", from OTP route short name
                        "from_name": str|null, "to_name": str|null}]
  Unique: (route_id, leg_index)
  CHECK : start_place_id <> end_place_id  (name "ck_route_legs_start_ne_end"). A leg from a place to
          itself is meaningless. The API already rejects duplicate place_ids; this is the DB safety net.

  STRETCH: leg caching. A separate cache keyed by (start_place_id, end_place_id, departure
  hour bucket) so repeat legs skip OTP entirely.
"""
from app.database import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, UniqueConstraint, CheckConstraint
from geoalchemy2 import Geometry
from geoalchemy2.elements import WKBElement
from sqlalchemy.dialects.postgresql import JSONB

class RouteLeg(Base):
  __tablename__ = 'route_legs'
  __table_args__ = (UniqueConstraint('route_id', 'leg_index'), CheckConstraint('start_place_id <> end_place_id', name='ck_route_legs_start_ne_end'))

  leg_id: Mapped[int] = mapped_column(primary_key=True)
  route_id: Mapped[int] = mapped_column(ForeignKey('routes.route_id', ondelete='CASCADE'), index=True)
  leg_index: Mapped[int]
  start_place_id: Mapped[int] = mapped_column(ForeignKey('places.place_id'))
  end_place_id: Mapped[int] = mapped_column(ForeignKey('places.place_id'))
  duration_seconds: Mapped[int]
  geom: Mapped[WKBElement] = mapped_column(Geometry('LINESTRING', srid=4326, spatial_index=False))
  steps: Mapped[list[dict]] = mapped_column(JSONB)
