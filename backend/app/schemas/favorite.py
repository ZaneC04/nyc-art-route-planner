"""backend/app/schemas/favorite.py: response shapes for /favorites.

TO BUILD
  FavoriteOut   { place_id: int, created_at: datetime }     <- returned by POST /favorites/{place_id}
  GET /favorites returns list[PlaceOut] (from schemas/place.py), newest favorite first.
  No request body schemas: place_id is in the URL, user comes from the token.
"""
