"""backend/app/routers/routes.py: build and fetch transit routes between 2-5 places.

router = APIRouter(prefix="/routes", tags=["routes"])
Login required on every endpoint (Depends(get_current_user)).

TO BUILD (MVP: exactly two endpoints)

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
