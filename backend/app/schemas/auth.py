"""backend/app/schemas/auth.py: request/response shapes for /auth.

Schemas are Pydantic classes. They validate incoming JSON and shape outgoing JSON
(Express comparison: Joi/Zod validation + deciding which fields `res.json()` includes).
Models = what is stored in the DB. Schemas = what crosses the HTTP boundary.
A bad request body automatically returns 422 with details; you don't write that code.

TO BUILD
  RegisterRequest   { email: EmailStr, password: str (min 8, max 72 chars; bcrypt ignores >72 bytes) }
  LoginRequest      { email: EmailStr, password: str }
  UserOut           { user_id: int, email: str, created_at: datetime }     <- NEVER include password_hash
  TokenOut          { access_token: str, token_type: "bearer" }
  Configure UserOut with from_attributes=True so it can be built from a User model.
"""
