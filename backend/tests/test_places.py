"""backend/tests/test_places.py: places + favorites tests (with seeded_places fixture).

TO BUILD (one test each)
  places
    - GET /places returns the seeded places; expired temporary art is excluded  (the temporary-art cases are STRETCH)
    - GET /places?near=lat,lng&radius=500 returns only nearby places, sorted by distance_m ascending
    - radius is in METERS: a place ~300 m away appears at radius=500 but not radius=100
    - near with a malformed value ("abc", "40.7") -> 422; radius=0 -> 422
    - GET /places/{place_id} -> 200; unknown id -> 404; an expired temporary place by id -> still 200
  favorites
    - POST /favorites/{place_id} -> 201, again -> 200 (idempotent), unknown place -> 404
    - GET /favorites lists only the current user's favorites (create a second user to prove isolation)
    - DELETE /favorites/{place_id} -> 204, again -> 404
    - all three without a token -> 401
"""
