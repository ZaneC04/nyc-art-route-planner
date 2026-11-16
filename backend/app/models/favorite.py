"""backend/app/models/favorite.py: `favorites` table (a user's saved places).

TO BUILD: class `Favorite(Base)`, __tablename__ = "favorites"
    user_id     FK -> users.id,  ON DELETE CASCADE
    place_id    FK -> places.id, ON DELETE CASCADE
    created_at  timestamptz, NOT NULL, default now()
  Primary key: COMPOSITE (user_id, place_id). This makes "favorite the same place twice"
  impossible at the database level, so routers/favorites.py can rely on it.
"""
