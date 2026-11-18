"""backend/app/models/favorite.py: `favorites` table (a user's saved places).

TO BUILD: class `Favorite(Base)`, __tablename__ = "favorites"
    favorite_id integer, primary key (surrogate key)
    user_id     FK -> users.user_id,   ON DELETE CASCADE, NOT NULL
    place_id    FK -> places.place_id, ON DELETE CASCADE, NOT NULL
    created_at  timestamptz, NOT NULL, default now()
  UNIQUE (user_id, place_id). This makes "favorite the same place twice" impossible at the
  database level, so routers/favorites.py can rely on it. (Decision: favorite_id was kept as a
  surrogate PK; the unique constraint carries the real rule.)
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


