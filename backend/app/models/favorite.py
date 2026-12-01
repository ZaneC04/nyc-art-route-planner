"""backend/app/models/favorite.py: `favorites` table (a user's saved places).

STATUS: BUILT (Nov 17). Table created by migration 3630a67b3ab6; used by routers/favorites.py (Nov 21).

class `Favorite(Base)`, __tablename__ = "favorites"
    favorite_id integer, primary key (surrogate key, kept by decision; see docs/decisions.md)
    user_id     FK -> users.user_id,   ON DELETE CASCADE, NOT NULL
    place_id    FK -> places.place_id, ON DELETE CASCADE, NOT NULL
    created_at  timestamptz, NOT NULL, server default now()
  UNIQUE (user_id, place_id): "favorite the same place twice" is impossible at the database level,
  so the router can rely on it (an IntegrityError means "already a favorite").
  This is the only table that cascades from places: a deleted place just disappears from favorites.
"""

from app.database import Base
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime 
from sqlalchemy import DateTime, ForeignKey, func, UniqueConstraint


class Favorite(Base):
  __tablename__ = "favorites"
  __table_args__ = (UniqueConstraint('user_id', 'place_id'),)
  favorite_id: Mapped[int] = mapped_column(primary_key=True)
  user_id: Mapped[int] = mapped_column(ForeignKey('users.user_id', ondelete='CASCADE'))
  place_id: Mapped[int] = mapped_column(ForeignKey('places.place_id', ondelete='CASCADE'))
  created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


