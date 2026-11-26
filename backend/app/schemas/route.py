"""backend/app/schemas/route.py: request/response shapes for /routes. This is the contract the
React route builder is written against, so decide it carefully.

STATUS: BUILT (Nov 25). Checked by hand: RouteCreate with 1/6 ids, duplicates, times with/without an offset (winter and summer), a UTC time,
a bad time; RouteOut built from a sample dict (accepted) and from bad ones (unknown step mode, missing geometry, a Point instead of a
LineString, unknown routing_mode: all rejected with a 422-style error). Classes are defined bottom-up because a class must exist before
another uses it as a field type: RouteCreate, StepOut, LineString, LegOut, StopOut, RouteOut.

IMPLEMENTATION NOTES
  - RouteCreate: `place_ids` is `list[int] = Field(min_length=2, max_length=5)` (for a list these count ITEMS); a @field_validator rejects
    duplicates with ValueError (becomes a 422; the validator must return the value); a second validator on `start_time` attaches
    ZoneInfo("America/New_York") to a naive datetime (datetime.replace returns a NEW object, so the result is reassigned) so "12:00" means
    New York noon, with daylight saving applied (-05:00 in winter, -04:00 in summer). A time with an offset (or Z) is kept as given.
  - StepOut: `mode` is Literal["WALK", "SUBWAY", "BUS"]; distance_m, line, from_name, to_name default to None (a walking step has no
    line). `steps` may be an empty list in the schema, but route_builder must ALWAYS produce at least one step per leg (OTP returns
    steps = [] for subway legs, so the builder writes one from the stop names and the route's short name).
  - LineString is a small nested model {type: Literal["LineString"], coordinates: list[list[float]]} so /docs shows the exact shape.
    LegOut exposes it as `geometry` (the database column is `geom`); coordinates are GeoJSON order [lng, lat].
  - StopOut nests a full PlaceOut. RouteOut.travel_minutes is not a column: the builder/router derives it from the legs.
  - No model uses from_attributes: responses are assembled from dictionaries by routers/routes.py.

SPEC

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
from datetime import datetime
from zoneinfo import ZoneInfo
from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Literal
from app.schemas.place import PlaceOut

class RouteCreate(BaseModel):

    place_ids: list[int] = Field(min_length=2, max_length=5)
    start_time: datetime 
    title: str | None = None

    @field_validator('place_ids')
    @classmethod
    def validate_id(cls, val):
        if len(set(val)) != len(val):
            raise ValueError('place ids must not contain duplicates.')
        return val

    @field_validator("start_time")
    @classmethod
    def validate_start_time(cls, val):
        if not val.tzinfo:
            val = val.replace(tzinfo=ZoneInfo("America/New_York"))
        return val 


class StepOut(BaseModel):
    mode: Literal['WALK', "SUBWAY", 'BUS']
    instruction: str
    duration_seconds: int
    distance_m: int | None = None
    line: str | None = None
    from_name: str | None = None
    to_name: str | None = None

class LineString(BaseModel):
    type: Literal["LineString"]
    coordinates: list[list[float]]

class LegOut(BaseModel):
    leg_index: int
    start_place_id: int
    end_place_id: int
    duration_seconds: int
    geometry: LineString
    steps: list[StepOut]

class StopOut(BaseModel):
    position: int
    place: PlaceOut
    visit_minutes: int
    arrive_at: datetime
    depart_at: datetime


class RouteOut(BaseModel):
    route_id: int
    title: str
    start_time: datetime
    total_minutes: int
    travel_minutes: int
    routing_mode: Literal['otp', 'fallback']
    created_at: datetime
    stops: list[StopOut]
    legs: list[LegOut]


