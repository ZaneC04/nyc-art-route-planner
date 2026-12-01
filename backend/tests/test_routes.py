"""backend/tests/test_routes.py: POST /routes and GET /routes/{route_id}. Uses the `fake_router` fixture
(no real OTP calls).

TO BUILD (one test each)
  - POST with 3 valid places -> 201; stops has 3 items, legs has 2, positions are 0..2 in the order sent
  - total_minutes == sum(leg minutes) + 3 * default visit minutes
  - arrive_at/depart_at timeline is consistent: arrive[i+1] == depart[i] + leg i duration
  - 1 id, 6 ids, duplicate ids -> 422
  - unknown place id -> 404 and NOTHING saved
  - a leg with no itinerary (fake_router raises NoRouteFoundError) -> 422 and nothing saved
  - routing service down (RoutingUnavailableError) -> 502 and nothing saved
  - GET /routes/{route_id} by the owner -> 200, same body as the POST response
  - GET /routes/{route_id} by ANOTHER user -> 404 (not 403)
  - (model level) inserting a RouteLeg with start_place_id == end_place_id raises IntegrityError
  - both endpoints without a token -> 401
"""
