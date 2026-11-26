"""backend/app/services/route_builder.py: turns a list of places into a full timed route.

The core business logic of the app. routers/routes.py calls build_route() and stores the result.

STATUS: BUILT (Nov 25). Checked against the live OTP service and the database: a 3-place route saved correctly (route, 3 stops,
2 legs with LineString geometry and steps) and was deleted again; a custom title is kept; a missing place and an out-of-range date
raised the right errors and saved nothing.

BUILT: build_route(db, user, place_ids: list[int], start_time: datetime, title: str | None) -> Route
  Exceptions defined here: PlaceNotFoundError(place_id) -> router 404; StartTimeOutOfRangeError -> router 422.
  Module constants: FIRST_ALLOWED_DATE = 2026-11-01 and LAST_ALLOWED_DATE = 2027-05-15 (the subway GTFS feed window).
  Steps:
    0. Reject a start time outside the feed window. The date is taken in NEW YORK time (start_time.astimezone(ZoneInfo(
       "America/New_York")).date()), so a UTC time like 2027-05-16T01:00Z, which is still May 15 in New York, is allowed.
       OTP itself would not fail for a date outside the feed: it returns a long walking-only itinerary.
    1. Load the places ONE BY ONE in the order given with get_place() (a single IN query would return them in an arbitrary
       order, and the order is the itinerary). The rows carry lat and lng. A missing id raises PlaceNotFoundError(id).
    2. No fallback switch: it always calls otp_client.get_leg (OTP works; fallback.py was never needed). The route records
       settings.routing_mode ("otp") so a saved route says how it was computed.
    3. Running clock: clock = start_time; each stop arrives at `clock` and departs after settings.default_visit_minutes (30);
       the leg to the next stop is requested with that REAL departure time (train frequency depends on the time of day) and
       the clock then moves by timedelta(seconds=leg.duration_seconds). All OTP calls happen BEFORE anything is added to the
       session, so a routing failure saves nothing.
    4. Totals: travel_minutes = round(sum(leg seconds) / 60); total_minutes = travel_minutes + default_visit_minutes * stops.
    5. Title: the given title, else the place titles joined with " -> "; capped at 200 characters.
    6. Saving, in ONE transaction: Route is added and db.flush()ed (flush sends the INSERT inside the open transaction so
       route.route_id exists), then a RouteStop per place (position = index, flat visit minutes) and a RouteLeg per leg
       (leg_index, start/end place ids, duration, steps as JSONB, geom = WKTElement("LINESTRING(lng lat, ...)", srid=4326)).
       db.commit() and db.refresh(route); any exception triggers db.rollback() and is re-raised.
    7. Returns the saved Route.
  NOT stored: arrive_at / depart_at. routers/routes.py recomputes the timeline for the response: stop 0 arrives at
  routes.start_time; depart = arrive + visit_minutes; the next arrival = depart + that leg's duration_seconds.
  OTP's names for the trip ends ("Origin", "Destination") are kept in the steps as they are.

  Error mapping (routers/routes.py converts these to HTTP):
      PlaceNotFoundError             -> 404
      StartTimeOutOfRangeError       -> 422
      otp_client.NoRouteFoundError   -> 422
      otp_client.RoutingUnavailableError -> 502
  Errors are never swallowed and nothing is saved on failure. Legs are requested one after another (the clock depends on the
  previous leg, so they cannot run in parallel).

  STRETCH: leg caching to skip OTP for repeated pairs, and per-place visit minutes.
  STRETCH: services/place_removal.py reuses this module's leg/timeline logic to repair routes when a
  place is removed (see docs/decisions.md).
"""
from datetime import date, datetime, timedelta
from sqlalchemy.orm import Session
from geoalchemy2 import WKTElement
from app.config import settings
from app.models.user import User
from app.models.place import Place
from app.models.route import Route
from app.models.route_stop import RouteStop
from app.models.route_leg import RouteLeg
from app.services.otp_client import get_leg, NoRouteFoundError, RoutingUnavailableError
from app.services.places_query import get_place
from zoneinfo import ZoneInfo

FIRST_ALLOWED_DATE = date(2026, 11, 1)

LAST_ALLOWED_DATE = date(2027, 5, 15)

class PlaceNotFoundError(Exception):
   """A requested place_id does not exist. Raised with the missing id as its argument (e.args[0]).

   routers/routes.py turns it into HTTP 404 {"detail": "Place not found: <place_id>"}; nothing is saved.
   """

class StartTimeOutOfRangeError(Exception):
   """The start time is outside the GTFS feed window (FIRST_ALLOWED_DATE .. LAST_ALLOWED_DATE).

   OTP would not fail here: it returns a long walking-only itinerary instead, so the builder rejects the date itself.
   routers/routes.py turns it into HTTP 422; nothing is saved.
   """

def build_route(db, user, place_ids: list[int], start_time: datetime, title: str | None) -> Route:
   
   if not FIRST_ALLOWED_DATE <= start_time.astimezone(ZoneInfo("America/New_York")).date() <= LAST_ALLOWED_DATE:
      raise StartTimeOutOfRangeError()
   places = []
   for place_id in place_ids:
      place = get_place(db, place_id)
      if not place:
         raise PlaceNotFoundError(place_id)
      places.append(place)
   
   clock = start_time
   arrive_at, depart_at, legs = [], [], []

   for i, place in enumerate(places):
      arrive_at.append(clock)
      departure = clock + timedelta(minutes=settings.default_visit_minutes)
      if i < len(places) - 1:
         leg = get_leg(place.lat, place.lng, places[i+1].lat, places[i+1].lng, departure)
         legs.append(leg)
         clock = departure + timedelta(seconds=leg.duration_seconds)
      depart_at.append(departure)
   travel_minutes = round(sum(l.duration_seconds for l in legs) / 60)
   total_minutes  = travel_minutes + settings.default_visit_minutes * len(places)

   route_title = (title or " -> ".join(p.title for p in places))[:200]

   try:
      
      route = Route(user_id=user.user_id, title=route_title, start_time=start_time, total_minutes=total_minutes, routing_mode=settings.routing_mode)
      db.add(route)
      db.flush()
      
      for i, place in enumerate(places):
         db.add(RouteStop(route_id=route.route_id, position=i, place_id=place.place_id, visit_minutes=settings.default_visit_minutes))
      
      for i, leg in enumerate(legs):
         line = "LINESTRING(" + ", ".join(f"{lng} {lat}" for lng, lat in leg.geometry) + ")"
         db.add(RouteLeg(route_id=route.route_id, leg_index=i, start_place_id=places[i].place_id, end_place_id=places[i + 1].place_id, duration_seconds=leg.duration_seconds, geom=WKTElement(line, srid=4326), steps=leg.steps))
      
      db.commit()
      db.refresh(route)
   
   except Exception:
      db.rollback()
      raise
   return route

   

