"""backend/app/services/otp_client.py: thin wrapper around the OpenTripPlanner HTTP API.

Isolates everything OTP-specific so the rest of the code deals with plain Python objects.
If OTP is dropped, only this file (and fallback.py) change.

STATUS: NOT BUILT YET (Nov 25). The OTP side is proven (Nov 23 spike): see the VERIFIED block below.

VERIFIED ON NOV 23 (against the live OTP 2.10.0 service; scripts/otp_smoke_test.sh sends the same query)
  POST {settings.otp_base_url}/otp/gtfs/v1   (inside compose the host is `otp`, e.g. http://otp:8080), JSON body {"query": "..."}.
  The legacy REST /otp/routers/default/plan endpoint no longer exists. GraphQL returns HTTP 200 EVEN WHEN THE QUERY FAILED:
  always check the response for an `errors` key (an `errors` entry -> RoutingUnavailableError).
  Query (the departure needs a UTC offset, e.g. "2026-11-24T12:00:00-05:00"; use zoneinfo America/New_York, EST is -05:00 until Mar 2027):
      { planConnection(
          origin: {location:{coordinate:{latitude: <lat>, longitude: <lng>}}}
          destination: {location:{coordinate:{latitude: <lat>, longitude: <lng>}}}
          dateTime: {earliestDeparture: "<iso8601 with offset>"}
          first: 1
        ) { edges { node { start end duration
            legs { mode duration distance from{name lat lon} to{name lat lon} route{shortName}
                   legGeometry{points} steps{relativeDirection streetName distance} } } } } }
  Fields: `duration` is SECONDS (itinerary and leg); `mode` is WALK | SUBWAY (| BUS); `legGeometry.points` is an encoded polyline
  (precision 5, decodes to (lat, lng) pairs: swap to (lng, lat) for LegResult); transit legs have steps = [] and are described by
  from.name -> to.name plus route.shortName (the line, e.g. "C"); walking legs carry street steps. Zero edges -> NoRouteFoundError.
  Example: Met -> Brooklyn Bridge Park, Tue 12:00 -> WALK 1056 s, SUBWAY C 1590 s (86 St -> High St), WALK 946 s = 3592 s.
  The API needs the graph saved in otp/data/graph.obj and the service started with `--load` (see docker-compose.yml).

TO BUILD
  A small result type shared with fallback.py (a dataclass or TypedDict):
      LegResult { duration_seconds: int, geometry: list[(lng, lat)] (>= 2 points, never None), steps: list[dict] }
  where each step matches StepOut in schemas/route.py.

  get_leg(from_lat, from_lng, to_lat, to_lng, depart_at: datetime) -> LegResult
      1. Call OTP at settings.otp_base_url with an httpx client and a timeout (about 15 s).
         Which endpoint (GraphQL /otp/gtfs/v1 vs legacy REST plan) depends on the pinned
         OTP version, so settle it in the Nov 20 spike and note it in docs/decisions.md.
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
