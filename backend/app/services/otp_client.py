"""backend/app/services/otp_client.py: thin wrapper around the OpenTripPlanner HTTP API.

Isolates everything OTP-specific so the rest of the code deals with plain Python objects.
If OTP is dropped, only this file (and fallback.py) change.

STATUS: BUILT (Nov 25). Checked against the live OTP service: a real trip, a trip with no route, and OTP stopped.

VERIFIED ON NOV 23 (against the live OTP 2.10.0 service; scripts/otp_smoke_test.sh sends the same query)
  POST {settings.otp_base_url}/otp/gtfs/v1   (inside compose the host is `otp`, e.g. http://otp:8080), JSON body {"query": "..."}.
  The legacy REST /otp/routers/default/plan endpoint no longer exists. GraphQL returns HTTP 200 EVEN WHEN THE QUERY FAILED:
  always check the response for an `errors` key (an `errors` entry -> RoutingUnavailableError).
  Query (the departure needs a UTC offset, e.g. "2026-11-24T12:00:00-05:00"; use zoneinfo America/New_York, EST is -05:00 until Mar 2027):
      { planConnection(
          origin: {location:{coordinate:{latitude: <lat>, longitude: <lng>}}}
          destination: {location:{coordinate:{latitude: <lat>, longitude: <lng>}}}
          dateTime: {earliestDeparture: "<iso8601 with offset>"}
          first: 5      <- NOT 1: see "Itinerary choice" below
        ) { edges { node { start end duration
            legs { mode duration distance from{name lat lon} to{name lat lon} route{shortName}
                   legGeometry{points} steps{relativeDirection streetName distance} } } } } }
  Fields: `duration` is SECONDS (itinerary and leg); `mode` is WALK | SUBWAY (| BUS); `legGeometry.points` is an encoded polyline
  (precision 5, decodes to (lat, lng) pairs: swap to (lng, lat) for LegResult); transit legs have steps = [] and are described by
  from.name -> to.name plus route.shortName (the line, e.g. "C"); walking legs carry street steps. Zero edges -> NoRouteFoundError.
  Example: Met -> Brooklyn Bridge Park, Tue 12:00 -> WALK 1056 s, SUBWAY C 1590 s (86 St -> High St), WALK 946 s = 3592 s.
  The API needs the graph saved in otp/data/graph.obj and the service started with `--load` (see docker-compose.yml).

BUILT
  QUERY                the GraphQL text, using VARIABLES ($origin, $destination, $dateTime) instead of an f-string (a GraphQL query is full
                       of braces that clash with f-strings). Variable types are PlanLabeledLocationInput and PlanDateTimeInput.
  LegResult            @dataclass: duration_seconds: int, geometry: list[(lng, lat)] (>= 2 points), steps: list[dict]. Shared with fallback.py.
  NoRouteFoundError    OTP returned zero itineraries (-> HTTP 422 in route_builder / the router).
  RoutingUnavailableError  connection refused, timeout, 4xx/5xx, a non-JSON body or a GraphQL `errors` entry (-> HTTP 502).
  decode_polyline(encoded) -> list[(lng, lat)]
                       hand-written Google polyline decoder (checked with Google's example and real OTP legs).
  get_leg(from_lat, from_lng, to_lat, to_lng, depart_at) -> LegResult
      1. departure = depart_at.astimezone(ZoneInfo("America/New_York")).isoformat(timespec="seconds"). Pass a timezone-AWARE
         datetime: astimezone() on a naive one assumes the machine's own zone (UTC in the container).
      2. POST settings.otp_base_url + "/otp/gtfs/v1" with json={"query": QUERY, "variables": ...} and timeout=15; raise_for_status();
         response.json(). httpx.HTTPError and ValueError both become RoutingUnavailableError, as does a body containing "errors".
      3. Zero edges -> NoRouteFoundError. Otherwise the FASTEST of the (up to 5) itineraries, min(edges, key=duration) (see "Itinerary
         choice" below): ONE step per OTP leg (OTP gives subway legs no steps and
         walking legs many street steps), mode WALK or SUBWAY, line = route.shortName, instruction "Walk to <name>" or
         "Take the <line> from <A> to <B>", duration and distance rounded to ints. OTP names the trip ends "Origin" and
         "Destination"; route_builder may replace them with place titles. Geometry is every leg's decoded path, concatenated
         (adjacent legs repeat their shared point, which is harmless for drawing).
      4. Returns LegResult(duration_seconds=round(itinerary duration), geometry, steps).
  Checked Nov 25 (Met -> Brooklyn Bridge Park, noon): 3442 s, 332 points, steps WALK 1056 s, SUBWAY C 1440 s, WALK 946 s; a start
  point near Cape Cod -> NoRouteFoundError; with the otp container stopped -> RoutingUnavailableError.
  Itinerary choice (bug found Dec 1): OTP's list is NOT sorted best-first. For Upper West Side -> Harlem at noon it returned a 90 min
  walk-only itinerary FIRST and the 47 min subway options after it, so `first: 1` produced walking-only legs. Asking for 5 costs no
  extra time (0.2-0.8 s) and taking the minimum duration fixes it; a short hop still comes out as a walk because walking really is
  the fastest there.
  Not handled here: the GTFS feed window. An out-of-window date returns a long WALK-only itinerary and no error, so route_builder
  (or the router) must reject start times outside 2026-11-01 .. 2027-05-15.
"""
from dataclasses import dataclass
import httpx
from zoneinfo import ZoneInfo
from datetime import datetime
from app.config import settings

QUERY = """query Plan($origin: PlanLabeledLocationInput!, $destination: PlanLabeledLocationInput!, $dateTime: PlanDateTimeInput!) {
  planConnection(origin: $origin, destination: $destination, dateTime: $dateTime, first: 5) {
    edges { node { duration legs { mode duration distance from { name } to { name } route { shortName } legGeometry { points } } } }
  }
}"""

@dataclass
class LegResult:
    duration_seconds: int
    geometry: list[tuple[float, float]]
    steps: list[dict]

class NoRouteFoundError(Exception):
    """OTP answered normally but returned zero itineraries for the trip.

    route_builder turns this into an HTTP 422 ("No transit route found between ...") and saves nothing.
    """

class RoutingUnavailableError(Exception):
    """OTP could not give a usable answer: connection refused, timeout, a 4xx/5xx status, a body that is not JSON,
    or a GraphQL `errors` entry.

    route_builder turns this into an HTTP 502 ("Routing service unavailable") and saves nothing. httpx exceptions never
    escape this module; they are all converted into this one.
    """

def decode_polyline(encoded: str) -> list[tuple[float, float]]:

    lat, lng, idx = 0, 0, 0
    res = []
    while idx < len(encoded):
        deltas = []
        for _ in range(2):
            result, shift = 0, 0
            while True:
                b = ord(encoded[idx]) - 63
                idx += 1
                result |= (b & 0x1f) << shift
                shift += 5
                if b < 0x20:
                    break
            if result & 1:
                value = ~(result >> 1)
            else:
                value = result >> 1
            deltas.append(value)
        lat += deltas[0]
        lng += deltas[1]
        res.append((lng / 1e5, lat / 1e5))
    return res

def get_leg(from_lat, from_lng, to_lat, to_lng, depart_at: datetime) -> LegResult:
    try:
        departure = depart_at.astimezone(ZoneInfo("America/New_York")).isoformat(timespec="seconds")
        variables = {
            'origin': {'location': {'coordinate': {'latitude': from_lat, "longitude": from_lng}}},
            "destination": {'location': {'coordinate': {'latitude': to_lat, "longitude": to_lng}}},
            'dateTime': {'earliestDeparture': departure}
        }
        response = httpx.post(f"{settings.otp_base_url}/otp/gtfs/v1", json={"query": QUERY, "variables": variables}, timeout=15)
        response.raise_for_status()
        body = response.json()
    except httpx.HTTPError:
        raise RoutingUnavailableError()
    except ValueError:
        raise RoutingUnavailableError()
    if 'errors' in body:
        raise RoutingUnavailableError()
    edges = body["data"]["planConnection"]["edges"]
    if len(edges) < 1:
        raise NoRouteFoundError()
    best = min(edges, key=lambda e: e['node']['duration'])
    node = best['node']
    steps = []
    geometry = []

    for leg in node['legs']:
        if leg['mode'] == 'WALK':
            mode = "WALK"
        else:
            mode = 'SUBWAY'
        if leg['route']:
            line = leg["route"]["shortName"]
        else:
            line = None
        from_name = leg["from"]["name"]
        to_name = leg["to"]["name"]
        if mode == 'WALK': 
            instruction = f"Walk to {to_name}" 
        else: 
            instruction = f"Take the {line} from {from_name} to {to_name}"
        steps.append({
            'mode': mode,
            'instruction': instruction, 
            'duration_seconds': round(leg['duration']),
            'distance_m': round(leg['distance']), 
            'line': line,
            'from_name': from_name,
            'to_name': to_name
        })
        geometry.extend(decode_polyline(leg["legGeometry"]["points"]))
    return LegResult(duration_seconds=round(node["duration"]), geometry=geometry, steps=steps)
    

