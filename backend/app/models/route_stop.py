"""backend/app/models/route_stop.py: `route_stops` table (places in a route, in order).

TO BUILD: class `RouteStop(Base)`, __tablename__ = "route_stops"
    route_id       FK -> routes.route_id, ON DELETE CASCADE
    position       integer, 0-based order of the stop in the route
    place_id       FK -> places.place_id, NO ondelete (RESTRICT). A place used in a saved route can't be
                   deleted by the database; STRETCH services/place_removal.py repairs routes first
                   (<2 stops left: delete route; else renumber, reroute, recalc). See docs/decisions.md.
                   CASCADE here would delete the stop before any code could reroute.
    visit_minutes  integer, NOT NULL  <- MVP: always settings.default_visit_minutes (30)
  Primary key: COMPOSITE (route_id, position).
  Constraint: 2 <= number of stops <= 5 is enforced in the API layer (schemas/route.py),
  not here.

  STRETCH: per-place visit time (e.g. museums longer than statues).
"""
from app.database import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey

class RouteStop(Base):
  __tablename__ = 'route_stops'

  route_id: Mapped[int] = mapped_column(ForeignKey('routes.route_id', ondelete='CASCADE'), primary_key=True)
  position: Mapped[int] = mapped_column(primary_key=True)
  place_id: Mapped[int] = mapped_column(ForeignKey('places.place_id'))
  visit_minutes: Mapped[int]
