"""backend/app/services/security.py: password hashing and JWT helpers. Pure functions, no DB.

Express comparison: the `bcrypt` and `jsonwebtoken` calls you'd normally scatter in route handlers,
collected in one place so they are easy to test.

STATUS: BUILT (Nov 24). All four functions and the exception are checked by hand.

BUILT
  hash_password(password: str) -> str
      bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()) decoded back to str, to store in users.password_hash.
      A random salt is part of the result, so the same password gives a different hash each time (60 chars, "$2b$12$...").
      bcrypt 5.0 RAISES ValueError for passwords over 72 bytes (older versions silently truncated), so the register
      schema must cap the password length; this function does not check it.

  verify_password(password: str, password_hash: str) -> bool
      bcrypt.checkpw on the two encoded values. A try/except ValueError returns False instead of raising for the two
      cases that make checkpw raise: a malformed/empty stored hash ("Invalid salt") and a password over 72 bytes.
      Checked: right password True; wrong password, 100-character password, "not-a-hash" and "" all False.

  create_access_token(user_id: int) -> str
      jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm). Claims: sub = str(user_id),
      iat = now, exp = now + settings.access_token_expire_minutes, using timezone-aware UTC datetimes
      (PyJWT turns them into numbers). Checked: 3 dot-separated parts, header HS256, exp - iat = 3600 s.
      The payload is only SIGNED, not encrypted: anyone can read it, so never put secrets in it.

  decode_access_token(token: str) -> int
      jwt.decode(..., algorithms=[settings.jwt_algorithm], options={"require": ["sub", "exp"]}) then int(payload["sub"]).
      Pinning `algorithms` rejects tokens that claim `alg: none` (no signature). `require` matters because plain
      jwt.decode ACCEPTS a token with no `exp` (it would never expire) or no `sub`.
      Every problem (expired, tampered, wrong secret, garbage, empty, no exp, no sub, non-numeric sub, alg none)
      raises the single exception InvalidToken; dependencies.get_current_user turns that into a 401.
      Checked with nine tokens: only the good one returns an id (7).

  class InvalidToken(Exception)
      Deliberately NOT named InvalidTokenError: PyJWT already has jwt.InvalidTokenError and mixing them up is confusing.
"""
import bcrypt
import jwt
from datetime import datetime, timedelta, timezone
from app.config import settings

class InvalidToken(Exception):
    """Raised for ANY problem with a token; dependencies.get_current_user turns it into a 401."""

def hash_password(password: str) -> str:
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    return hashed.decode('utf-8')

def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    except ValueError:
        return False

def create_access_token(user_id: int) -> str:
    curr_time = datetime.now(timezone.utc)
    
    payload = {
        'sub': str(user_id),
        "iat": curr_time,
        "exp": curr_time + timedelta(minutes=settings.access_token_expire_minutes)
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)

def decode_access_token(token: str) -> int:
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
            options={"require": ["sub", "exp"]},
        )
        return int(payload["sub"])
    except (jwt.InvalidTokenError, ValueError):
        raise InvalidToken()