"""backend/app/models/user.py: `users` table.

Models are Python classes that map to DB tables (Express comparison: a Sequelize model).

TO BUILD: class `User(Base)`, __tablename__ = "users"
    user_id        integer, primary key
    email          string(255), UNIQUE, NOT NULL, indexed. Store lower-cased.
    password_hash  string, NOT NULL. A bcrypt hash. NEVER store or return the plain password.
    created_at     timestamptz, NOT NULL, default now() (server side)

  Relationships (optional but handy):
    favorites -> list of Favorite;  routes -> list of Route
  Deleting a user should cascade-delete their favorites and routes.
"""

from sqlalchemy import String, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base
from datetime import datetime

class User(Base):
  __tablename__ = 'users'
  user_id: Mapped[int] = mapped_column(primary_key=True)
  email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
  password_hash: Mapped[str] = mapped_column(String)
  created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
  


