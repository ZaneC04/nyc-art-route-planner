"""backend/app/services/otp_client.py: thin wrapper around the OpenTripPlanner HTTP API.

Isolates everything OTP-specific so the rest of the code deals with plain Python objects.
If OTP is dropped, only this file (and fallback.py) change.

TO BUILD
  A small result type shared with fallback.py (a dataclass or TypedDict):
      LegResult { duration_seconds: int, geometry: list[(lng, lat)] (>= 2 points, never None), steps: list[dict] }
  where each step matches StepOut in schemas/route.py.

  get_leg(from_lat, from_lng, to_lat, to_lng, depart_at: datetime) -> LegResult
      1. Call OTP at settings.otp_base_url with an httpx client and a timeout (about 15 s).
         Which endpoint (GraphQL /otp/gtfs/v1 vs legacy REST plan) depends on the pinned
         OTP version, so settle it in the Nov 19 spike and note it in docs/decisions.md.
      2. Request: origin, destination, departure date + time (from depart_at, NYC local time),
         modes WALK + TRANSIT, request 1 itinerary (the best).
      3. Parse the first itinerary: sum duration; for each OTP leg build a step
         (mode, from/to names, duration, distance, route short name as `line`);
         decode the leg geometry (encoded polyline) into (lng, lat) points and concatenate.
      4. Return LegResult.

  Errors (define small exception classes, let route_builder translate them to HTTP):
      NoRouteFoundError(from, to)   OTP answered but with zero itineraries
                                    -> API 422 "No transit route found between ..."
      RoutingUnavailableError       connection refused / timeout / 5xx / unparseable response
                                    -> API 502 "Routing service unavailable"
  Never let httpx exceptions escape this module.
"""
