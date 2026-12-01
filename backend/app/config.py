"""backend/app/config.py: typed settings loaded from environment variables.

STATUS: BUILT (Nov 16).

Express comparison: `require("dotenv").config()` + reading process.env, but with types and
validation. If a required variable is missing or invalid, the app fails at startup with a clear
error instead of failing mysteriously later.

WHAT IT CONTAINS
  `Settings(BaseSettings)` (pydantic-settings) with one field per variable in .env.example
  (docker compose passes `.env` into the container with `env_file`):
      database_url, jwt_secret (required, no default), jwt_algorithm="HS256",
      access_token_expire_minutes=60, routing_mode: "otp" | "fallback" (default "otp"),
      otp_base_url="http://otp:8080", default_visit_minutes=30, cors_origins (comma separated str)
  Property `cors_origin_list` -> list[str]: splits `cors_origins` on commas. It is a plain string
  field because a list[str] field would need JSON inside the env var.
  `settings = Settings()` is created once at import; use `from app.config import settings`
  everywhere and never read os.environ anywhere else.

GOTCHAS
  - DATABASE_URL's password must equal POSTGRES_PASSWORD: the db container only reads
    POSTGRES_PASSWORD the first time the `pgdata` volume is created.
  - Compose reads `.env` when a container is created: after editing it run
    `docker compose up -d --force-recreate api`.
"""

from pydantic_settings import BaseSettings
from typing import Literal

class Settings(BaseSettings):
  database_url: str                 # DATABASE_URL
  jwt_secret: str                   # JWT_SECRET (required, no default!)
  jwt_algorithm: str = "HS256"
  routing_mode: Literal['otp', 'fallback'] = 'otp'
  otp_base_url: str = 'http://otp:8080'
  access_token_expire_minutes: int = 60
  default_visit_minutes: int = 30
  cors_origins: str

  @property
  def cors_origin_list(self) -> list[str]:
    return [o.strip() for o in self.cors_origins.split(',')]

settings = Settings()
