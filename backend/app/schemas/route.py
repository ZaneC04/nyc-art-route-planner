"""backend/app/schemas/route.py: request/response shapes for /routes. This is the contract the
React route builder is written against, so decide it carefully.

TO BUILD

  RouteCreate  (request body of POST /routes)
      place_ids:   list[int]   2 to 5 items, no duplicates, order = visiting order
                               (validate with min_length=2, max_length=5 + a validator that rejects dupes)
      start_time:  datetime    timezone-aware ISO 8601, e.g. "2026-12-05T10:00:00-05:00".
                               Interpreted in New York time if no offset is given.
                               Transit schedules depend on it; must fall inside the GTFS feed window.
      title:       str | None  optional. Default generated: "<first place title> -> ... -> <last place title>"

  StepOut
      mode: "WALK" | "SUBWAY" | "BUS"
      instruction: str                 e.g. "Walk to 86 St station", "Take the 4 toward Crown Hts"
      duration_seconds: int
      distance_m: int | None
      line: str | None                 e.g. "4"; text only (no MTA logos! licensing)
      from_name: str | None
      to_name: str | None

  LegOut
      leg_index: int
      start_place_id: int
      end_place_id: int
      duration_seconds: int
      geometry: GeoJSON LineString, NEVER null (built from route_legs.geom)   {"type": "LineString", "coordinates": [[lng, lat], ...]}
                                            (GeoJSON order = lng, lat. Leaflet wants lat, lng, so the
                                             frontend flips it)
      steps: list[StepOut]

  StopOut
      position: int
      place: PlaceOut
      visit_minutes: int
      arrive_at: datetime
      depart_at: datetime              <- arrive_at + visit_minutes (the "timeline")

  RouteOut  (response of POST /routes and GET /routes/{route_id})
      route_id: int
      title: str
      start_time: datetime
      total_minutes: int               <- sum(leg minutes) + sum(visit minutes)
      travel_minutes: int
      routing_mode: "otp" | "fallback"
      created_at: datetime
      stops: list[StopOut]             <- ordered by position, length = N
      legs: list[LegOut]               <- ordered by leg_index, length = N - 1

  STRETCH: RouteSummary for GET /routes (list), per-place visit minutes in RouteCreate.
"""
