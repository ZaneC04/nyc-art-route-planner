"""backend/app/schemas/auth.py: request/response shapes for /auth.

Schemas are Pydantic classes. They validate incoming JSON and shape outgoing JSON
(Express comparison: Joi/Zod validation + deciding which fields `res.json()` includes).
Models = what is stored in the DB. Schemas = what crosses the HTTP boundary.
A bad request body automatically returns 422 with details; you don't write that code.

STATUS: BUILT (Nov 24). Checked by hand with valid and invalid bodies and a stand-in User object.

BUILT (all `BaseModel` subclasses)
  RegisterRequest   { email: EmailStr, password: str = Field(min_length=8, max_length=72) }
                    EmailStr (from the email-validator package) rejects "nope" with a 422. The 72 limit counts CHARACTERS,
                    but bcrypt's limit is 72 BYTES: a 72-character emoji password would pass here and make hash_password
                    raise (known limitation, see docs/decisions.md). 7 characters -> 422, 73 -> 422, 72 -> accepted.
  LoginRequest      { email: EmailStr, password: str }
                    No length rules on purpose: a wrong or over-long password is just a failed login (verify_password
                    returns False), and the 422 must not reveal the password rules.
  UserOut           { user_id: int, email: EmailStr, created_at: datetime }     <- no password_hash field, so it can't leak
                    model_config = ConfigDict(from_attributes=True) lets Pydantic read a User model row (row.user_id, ...)
                    instead of requiring a dict. Checked: a User-like object that also has password_hash serializes
                    to just the three fields. `created_at` has no default: the database sets it (server_default now()).
  TokenOut          { access_token: str, token_type: str = "bearer" }
                    The default means the route only has to pass access_token.

Used by routers/auth.py: POST /auth/register takes RegisterRequest and returns UserOut (201); POST /auth/login takes
LoginRequest and returns TokenOut; GET /auth/me returns UserOut.
"""
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime

class RegisterRequest(BaseModel):
  email: EmailStr
  password: str = Field(min_length=8, max_length=72)


class LoginRequest(BaseModel):
  email: EmailStr
  password: str

class UserOut(BaseModel):
  model_config = ConfigDict(from_attributes=True)
  
  user_id: int
  email: EmailStr
  created_at: datetime

class TokenOut(BaseModel):
  access_token: str
  token_type: str = "bearer"