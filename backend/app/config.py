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
        cors_origins: list[str]           # comma separated in the env var -> list
        routing_mode: Literal["otp", "fallback"] = "otp"
        otp_base_url: str = "http://otp:8080"
        default_visit_minutes: int = 30
  - A module-level singleton: `settings = Settings()`; import it everywhere:
        from app.config import settings
  - Do NOT read os.environ anywhere else in the code base.
"""
