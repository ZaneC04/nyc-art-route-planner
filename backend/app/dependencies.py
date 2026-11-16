"""backend/app/dependencies.py: shared FastAPI dependencies, mainly "who is logged in?"

Express comparison: this is your auth middleware (the function that reads the
Authorization header, verifies the JWT, and sets `req.user`). In FastAPI you attach it
to a route with `Depends(...)` instead of `app.use(...)`.

TO BUILD
  - `bearer_scheme = HTTPBearer(auto_error=False)`: reads `Authorization: Bearer <token>`.
    Using HTTPBearer also gives /docs an "Authorize" button where you paste a token.
  - `def get_current_user(credentials = Depends(bearer_scheme), db = Depends(get_db)) -> User`
        1. No credentials                      -> 401 {"detail": "Not authenticated"}
        2. Token invalid / expired / bad sig   -> 401 {"detail": "Invalid or expired token"}
           (decode with services.security.decode_access_token)
        3. Token valid but user id not in DB   -> 401 {"detail": "User not found"}
        4. Success -> returns the User model instance.
     Always include the header `WWW-Authenticate: Bearer` on 401s.
  - Usage in a router:   `user: User = Depends(get_current_user)`   -> any protected route.
    Protected: all of /favorites and /routes. Public: /auth/*, /places/*, /health.
"""
