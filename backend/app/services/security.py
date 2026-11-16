"""backend/app/services/security.py: password hashing and JWT helpers. Pure functions, no DB.

Express comparison: the `bcrypt` and `jsonwebtoken` calls you'd normally scatter in route handlers,
collected in one place so they are easy to test.

TO BUILD
  hash_password(plain: str) -> str
      bcrypt hash with a per-password salt. Returns a str (decode the bytes) to store in users.password_hash.
      Remember bcrypt only uses the first 72 bytes: the schema caps password length for that reason.

  verify_password(plain: str, password_hash: str) -> bool
      True if it matches. Must not raise on a malformed hash, just return False.

  create_access_token(user_id: int) -> str
      JWT signed with settings.jwt_secret / settings.jwt_algorithm.
      Claims: sub = str(user_id), iat = now, exp = now + settings.access_token_expire_minutes.
      Use timezone-aware UTC datetimes.

  decode_access_token(token: str) -> int
      Verifies signature and expiry, returns the user id from `sub`.
      Raises a single custom exception (e.g. InvalidTokenError) for ANY problem
      (expired, tampered, wrong algorithm, missing sub), which dependencies.get_current_user turns into a 401.
      Pin `algorithms=[settings.jwt_algorithm]` when decoding. Never accept "none".
"""
