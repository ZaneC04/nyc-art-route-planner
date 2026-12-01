"""backend/app/models/route.py: `routes` table (one saved trip).

STATUS: BUILT (Nov 17). Table created by migration 3630a67b3ab6; filled by POST /routes (Nov 22).

A route owns its stops (route_stop.py) and legs (route_leg.py); both point back here with ON DELETE CASCADE.

class `Route(Base)`, __tablename__ = "routes"
    route_id       integer, primary key
    user_id        FK -> users.user_id, ON DELETE CASCADE, NOT NULL, indexed (`ix_routes_user_id`)
    title          string, NOT NULL      <- user-supplied, or auto "Stop A -> Stop B -> Stop C"
    start_time     timestamptz, NOT NULL <- when the user leaves the first stop's start
    total_minutes  integer, NOT NULL     <- travel minutes + visit minutes for ALL stops
    routing_mode   string, NOT NULL      <- "otp" | "fallback": records HOW it was computed, so the UI
                                            can say honestly whether times are estimates
    created_at     timestamptz, NOT NULL, server default now()

No `relationship()` attributes are defined: services query stops and legs by route_id (ordered by
position / leg_index).
"""
from app.database import Base
from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column


class Route(Base):
  __tablename__ = 'routes'

  route_id: Mapped[int] = mapped_column(primary_key=True)
  user_id: Mapped[int] = mapped_column(ForeignKey('users.user_id', ondelete="CASCADE"), index=True)
  title: Mapped[str]
  start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
  total_minutes: Mapped[int]
  routing_mode: Mapped[str] 
  created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
