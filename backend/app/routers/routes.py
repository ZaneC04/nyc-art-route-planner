"""backend/app/routers/routes.py: build and fetch transit routes between 2-5 places.

router = APIRouter(prefix="/routes", tags=["routes"])
Login required on every endpoint (Depends(get_current_user)).

STATUS: BUILT (Nov 26). Both endpoints were checked live: 201 with 3 stops and 2 legs (total = travel + visits), GET own route 200,
another user's route 404, unknown route 404, unknown place 404, date outside the feed window 422, duplicate ids / 1 place 422,
no token 401, and OTP stopped 502. Test users and routes were deleted afterwards. The NoRouteFoundError -> 422 branch was not
triggered (no easy real input); it is a one-line mapping like the others.

BUILT
  route_to_out(db, route) -> RouteOut: shared helper. Loads the stops (by position) and legs (by leg_index; geom read with
    ST_AsGeoJSON and parsed with json.loads), then recomputes the timeline (stop 0 arrives at route.start_time; depart = arrive +
    visit_minutes; next arrival = depart + leg duration). travel_minutes = round(sum(leg seconds) / 60), the same formula as
    build_route, so total_minutes == travel_minutes + visit minutes.
  create_route (POST /routes) and get_route (GET /routes/{route_id}); paths are "" and "/{route_id}" because the router has prefix.
  Error mapping in create_route: PlaceNotFoundError -> 404, StartTimeOutOfRangeError -> 422, NoRouteFoundError -> 422,
    RoutingUnavailableError -> 502.
  get_route queries by route_id AND user_id in one select, so "missing" and "someone else's" are the same 404.

SPEC (as built)

POST /routes
    Body    : RouteCreate {place_ids: [2-5 distinct ids, in visiting order], start_time, title?}
    Does    : 1. load the places (all must exist)
              2. services/route_builder.build_route(): for each consecutive pair, ask the router
                 (OTP or fallback, per settings.routing_mode) for the trip departing at the
                 running clock; add visit_minutes at each stop; compute arrive/depart times and
                 totals (see route_builder.py for the timeline rules)
              3. save route + stops + legs in ONE transaction (all or nothing)
    201     : RouteOut (full route with stops, legs, steps, geometry, total_minutes)
    401     : not logged in
    404     : {"detail": "Place not found: <place_id>"} some place_id doesn't exist
    422     : automatic for <2 or >5 ids, duplicate ids, bad start_time;
              also {"detail": "No transit route found between '<A>' and '<B>'"} when the router
              returns no itinerary for a leg (e.g. start_time outside the GTFS feed window).
              Nothing is saved in that case.
    502     : {"detail": "Routing service unavailable"} OTP unreachable or returned an error.
              (Tip for the frontend: show a retry message; the API stays up.)

GET /routes/{route_id}
    Does    : fetch one saved route with stops and legs, only if it belongs to the current user.
    200     : RouteOut
    404     : {"detail": "Route not found"}  both when the route_id doesn't exist AND when it belongs
              to someone else (don't reveal that other users' routes exist)
    401     : not logged in

STRETCH (do NOT build in the MVP; document in docs/architecture.md as future work)
    GET    /routes        list the user's saved routes (RouteSummary[])
    DELETE /routes/{route_id}   204 on success, 404 if not found/owned
"""
import json
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.route import Route
from app.models.route_stop import RouteStop
from app.models.route_leg import RouteLeg
from app.schemas.place import PlaceOut
from app.schemas.route import RouteCreate, RouteOut, StopOut, LegOut
from app.services.places_query import get_place
from app.services.route_builder import build_route, PlaceNotFoundError, StartTimeOutOfRangeError
from app.services.otp_client import NoRouteFoundError, RoutingUnavailableError


router = APIRouter(prefix="/routes", tags=["routes"])

def route_to_out(db, route) -> RouteOut:
    route_stops = db.scalars(select(RouteStop).where(RouteStop.route_id == route.route_id).order_by(RouteStop.position)).all()
    stmt = select(RouteLeg.leg_index, RouteLeg.start_place_id, RouteLeg.end_place_id, RouteLeg.duration_seconds, func.ST_AsGeoJSON(RouteLeg.geom).label("geometry"), RouteLeg.steps).where(RouteLeg.route_id == route.route_id).order_by(RouteLeg.leg_index)
    leg_rows = db.execute(stmt).all()
    clock = route.start_time
    stops = []
    for i, stop in enumerate(route_stops):
        arrive = clock
        departure = clock + timedelta(minutes=stop.visit_minutes) 
        stops.append(StopOut(position=stop.position, place=PlaceOut.model_validate(get_place(db, stop.place_id)), visit_minutes=stop.visit_minutes, arrive_at=arrive, depart_at=departure))
        if i < len(leg_rows):
            clock = departure + timedelta(seconds=leg_rows[i].duration_seconds)
    legs = [LegOut(leg_index=row.leg_index, start_place_id=row.start_place_id, end_place_id=row.end_place_id, duration_seconds=row.duration_seconds, geometry=json.loads(row.geometry), steps=row.steps) for row in leg_rows]        
    travel_minutes = round(sum(r.duration_seconds for r in leg_rows) / 60)
    return RouteOut(route_id=route.route_id, title=route.title, start_time=route.start_time, total_minutes=route.total_minutes, travel_minutes=travel_minutes, routing_mode=route.routing_mode, created_at=route.created_at, stops=stops, legs=legs)


@router.post("", response_model=RouteOut, status_code=201) 
def create_route(body: RouteCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        route = build_route(db, user, body.place_ids, body.start_time, body.title)
    except PlaceNotFoundError as e:
        raise HTTPException(status_code=404, detail=f"Place not found: {e.args[0]}")
    except StartTimeOutOfRangeError:
        raise HTTPException(status_code=422, detail="Start time must be between 2026-11-01 and 2027-05-15.")
    except NoRouteFoundError:
        raise HTTPException(status_code=422, detail="No transit route found for this trip")
    except RoutingUnavailableError:
        raise HTTPException(status_code=502, detail="Routing service unavailable")
    return route_to_out(db, route)

@router.get("/{route_id}", response_model=RouteOut)
def get_route(route_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    route = db.scalar(select(Route).where(Route.route_id == route_id, Route.user_id == user.user_id))
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")
    return route_to_out(db, route)