"""backend/app/models/route_stop.py: `route_stops` table (places in a route, in order).

TO BUILD: class `RouteStop(Base)`, __tablename__ = "route_stops"
    route_id       FK -> routes.id, ON DELETE CASCADE
    position       integer, 0-based order of the stop in the route
    place_id       FK -> places.id (RESTRICT: a place used in a saved route shouldn't vanish silently)
    visit_minutes  integer, NOT NULL  <- MVP: always settings.default_visit_minutes (30)
  Primary key: COMPOSITE (route_id, position).
  Constraint: 2 <= number of stops <= 5 is enforced in the API layer (schemas/route.py),
  not here.

  STRETCH: per-place visit time (e.g. museums longer than statues).
"""
