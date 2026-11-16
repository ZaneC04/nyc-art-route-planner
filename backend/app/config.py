"""backend/app/config.py: typed settings loaded from environment variables.

Express comparison: `require("dotenv").config()` + reading process.env, but with types and
validation. If a required variable is missing, the app fails at startup with a clear error
instead of failing mysteriously later.

TO BUILD
  - A `Settings` class using pydantic-settings (BaseSettings) with these fields,
    matching .env.example:
        database_url: str                 # DATABASE_URL
        jwt_secret: str                   # JWT_SECRET (required, no default!)
        jwt_algorithm: str = "HS256"
        access_token_expire_minutes: int = 60
        cors_origins: str                 # comma separated string, as in .env
                                          # (a list[str] field would require JSON in the env var)
        + a property `cors_origin_list` -> list[str] that splits cors_origins on commas
          and strips whitespace; main.py's CORS middleware uses that property
        routing_mode: Literal["otp", "fallback"] = "otp"
        otp_base_url: str = "http://otp:8080"
        default_visit_minutes: int = 30
  - A module-level singleton: `settings = Settings()`; import it everywhere:
        from app.config import settings
  - Do NOT read os.environ anywhere else in the code base.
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
