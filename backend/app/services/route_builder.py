"""backend/app/services/route_builder.py: turns a list of places into a full timed route.

The core business logic of the app. routers/routes.py calls build_route() and stores the result.

TO BUILD
  build_route(db, user, place_ids: list[int], start_time: datetime, title: str | None) -> Route

  Steps:
    1. Load places in the SAME ORDER as place_ids. Any missing id -> raise PlaceNotFoundError(id)
       (router returns 404).
    2. Pick the router function by settings.routing_mode: otp_client.get_leg or fallback.get_leg.
    3. Walk the timeline with a running clock:
           clock = start_time
           for i, place in enumerate(places):
               arrive_at[i] = clock
               depart_at[i] = clock + visit_minutes   (settings.default_visit_minutes in MVP)
               if i < last:
                   leg = get_leg(place -> next_place, depart_at=depart_at[i])
                   clock = depart_at[i] + leg.duration_seconds
       (Each leg is requested with its REAL departure time, because train frequency depends on time of day.)
    4. Totals:
           travel_minutes = round(sum(leg.duration_seconds) / 60)
           total_minutes  = travel_minutes + sum(visit_minutes)
    5. Title default: "A -> B -> C" using place titles (truncate if very long).
    6. Persist Route, RouteStops and RouteLegs in ONE db transaction; if any step raises, roll back
       so nothing partial is saved. Record routing_mode on the route.
    7. Return the saved Route (the router converts it to RouteOut).

  Error mapping (the router converts these to HTTP):
      PlaceNotFoundError            -> 404
      otp_client.NoRouteFoundError  -> 422
      RoutingUnavailableError       -> 502
  Do NOT swallow errors. Do NOT save anything on failure.

  Calls to OTP can be slow: legs for one route may be requested sequentially in the MVP
  (the clock depends on the previous leg, so they can't be parallel anyway).

  STRETCH: leg caching to skip OTP for repeated pairs, and per-place visit minutes.
  STRETCH: services/place_removal.py reuses this module's leg/timeline logic to repair routes when a
  place is removed (see docs/decisions.md).
"""
