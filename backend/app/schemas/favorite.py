"""backend/app/schemas/favorite.py: response shapes for /favorites.

STATUS: BUILT (Nov 24). Checked by building one from a Favorite-like object.

BUILT
  FavoriteOut   { place_id: int, created_at: datetime }     <- returned by POST /favorites/{place_id}
                model_config = ConfigDict(from_attributes=True) so it can be built straight from a Favorite model row.
                It deliberately leaves out favorite_id and user_id: the client only needs which place and when.
  GET /favorites does NOT use this class: it returns list[PlaceOut] (from schemas/place.py), newest favorite first, so the
  frontend has one place shape everywhere.
  No request body schemas: place_id is in the URL and the user comes from the token.
"""
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime

class FavoriteOut(BaseModel):
  model_config = ConfigDict(from_attributes=True)

  place_id: int
  created_at: datetime
