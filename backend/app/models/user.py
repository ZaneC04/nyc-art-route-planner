"""backend/app/models/user.py: `users` table.

STATUS: BUILT (Nov 16). Table created by migration 3630a67b3ab6; no rows until /auth/register exists.

Models are Python classes that map to DB tables (SQLAlchemy 2.0 `Mapped[]` + `mapped_column`).

class `User(Base)`, __tablename__ = "users"
    user_id        integer, primary key
    email          String(255), UNIQUE, indexed (`ix_users_email`), NOT NULL
    password_hash  string, NOT NULL. A bcrypt hash. NEVER store or return the plain password.
    created_at     timestamptz, NOT NULL, server default now()

NOTES
  - Lower-casing the email before saving is the job of routers/auth.py (not enforced here).
  - No `relationship()` attributes are defined (kept simple, avoids circular imports); other
    models point here with foreign keys. Deleting a user cascades to their favorites and routes
    at the DATABASE level (ON DELETE CASCADE on favorites.user_id and routes.user_id).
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
  


