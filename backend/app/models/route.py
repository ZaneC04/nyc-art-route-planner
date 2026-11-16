"""backend/app/models/route.py: `routes` table (one saved trip).

A route owns its stops (route_stop.py) and legs (route_leg.py).

TO BUILD: class `Route(Base)`, __tablename__ = "routes"
    id             integer, primary key
    user_id        FK -> users.id, ON DELETE CASCADE, NOT NULL, indexed
    title          string, NOT NULL      <- user-supplied, or auto "Stop A -> Stop B -> Stop C"
    start_time     timestamptz, NOT NULL <- when the user leaves the first stop's start
    total_minutes  integer, NOT NULL     <- travel minutes + visit minutes for ALL stops
    routing_mode   string, NOT NULL      <- "otp" | "fallback": records HOW it was computed,
                                            so the UI/slides can be honest about estimate quality
    created_at     timestamptz, NOT NULL, default now()

  Relationships: stops (ordered by position), legs (ordered by leg index);
  cascade delete so removing a route removes both.
"""
