"""backend/app/services/fallback.py: routing estimate used when OTP isn't available.

Same function signature and return type as otp_client.get_leg(), so route_builder can swap
between them with settings.routing_mode and nothing else changes.

NOT BUILT, and not needed so far: OpenTripPlanner works (see docs/decisions.md). This stub outlines the planned fallback
should OTP ever be unavailable.

TO BUILD
  get_leg(from_lat, from_lng, to_lat, to_lng, depart_at) -> LegResult   (same shape as otp_client)
      Estimate, not real routing:
        1. walk_in  = distance from origin to its nearest subway station / walking speed (~80 m/min)
        2. ride     = straight-line distance station-to-station / average subway speed (~30 km/h)
                      plus a flat transfer/wait allowance (e.g. 8 min)
        3. walk_out = destination's nearest station to destination / walking speed
        Short trips (e.g. under ~1 km total): just walk, skip the subway.
      duration_seconds = sum of the parts.
      steps: [WALK to <station>, SUBWAY "estimated ride", WALK to destination]
      geometry: straight lines origin -> station -> station -> destination. NEVER None, because
                route_legs.geom is NOT NULL; if no stations are usable, return the 2-point
                line origin -> destination.
      Uses places_query.nearest_station().
  Mark clearly in the UI that this is an estimate (routes.routing_mode == "fallback").
  Never raises NoRouteFoundError: it can always produce some estimate.
"""
