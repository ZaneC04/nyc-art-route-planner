"""backend/app/dependencies.py: shared FastAPI dependencies, mainly "who is logged in?"

Express comparison: this is your auth middleware (the function that reads the
Authorization header, verifies the JWT, and sets `req.user`). In FastAPI you attach it
to a route with `Depends(...)` instead of `app.use(...)`.

STATUS: BUILT (Nov 24). Checked by hand with a real user row and four cases (good token, no header, garbage token, unknown user).

BUILT
  bearer_scheme = HTTPBearer(auto_error=False)
      Reads `Authorization: Bearer <token>` and gives /docs an "Authorize" button where you paste a token.
      auto_error=False: a missing header gives `None` instead of FastAPI's own 403, so we answer with our own 401.
  get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme), db: Session = Depends(get_db)) -> User
        1. No credentials                      -> 401 {"detail": "Not authenticated"}
        2. Token invalid / expired / bad sig   -> 401 {"detail": "Invalid or expired token"}
           (services.security.decode_access_token raises InvalidToken for ANY problem)
        3. Token valid but user id not in DB   -> 401 {"detail": "User not found"}   (db.get(User, user_id) returned None;
           a valid token can outlive its user)
        4. Success -> returns the User model instance.
     Every 401 carries the header `WWW-Authenticate: Bearer`.
  Usage in a router:   `user: User = Depends(get_current_user)`   -> the route receives the User as an argument.
    Protected: all of /favorites and /routes, and GET /auth/me. Public: POST /auth/register, POST /auth/login, /places/*, /health.
"""
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.services.security import decode_access_token, InvalidToken


bearer_scheme = HTTPBearer(auto_error=False)

def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme), db: Session = Depends(get_db)) -> User:
  if not credentials:
    raise HTTPException(status_code=401, detail="Not authenticated", headers={"WWW-Authenticate": "Bearer"})
  
  try:
    user_id = decode_access_token(credentials.credentials)
  except InvalidToken:
    raise HTTPException(status_code=401, detail="Invalid or expired token", headers={"WWW-Authenticate": "Bearer"})

  curr_user = db.get(User, user_id)

  if not curr_user:
    raise HTTPException(status_code=401, detail='User not found', headers={"WWW-Authenticate": "Bearer"})
  
  return curr_user



