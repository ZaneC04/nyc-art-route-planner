"""backend/app/routers/auth.py: account creation and login.

A router groups related endpoints (Express comparison: `express.Router()`), created with
`router = APIRouter(prefix="/auth", tags=["auth"])` and mounted in main.py.
Keep handlers thin: validate (schema) -> call a service -> return. Logic lives in services/.

TO BUILD

POST /auth/register                                 (public)
    Body    : RegisterRequest {email, password}
    Does    : lower-case the email; reject if already registered; bcrypt-hash the password
              (services/security.hash_password); insert the user.
    201     : UserOut {user_id, email, created_at}
    409     : {"detail": "Email already registered"}
    422     : automatic. Invalid email, or password shorter than 8 characters.
    Notes   : do NOT log the password. Do NOT auto-login; the client calls /auth/login next.

POST /auth/login                                    (public)
    Body    : LoginRequest {email, password}
    Does    : look up user by lower-cased email; verify password with bcrypt; create a JWT
              (services/security.create_access_token) whose `sub` is the user id.
    200     : TokenOut {access_token, token_type: "bearer"}
    401     : {"detail": "Incorrect email or password"}
              SAME message and status whether the email is unknown or the password is wrong
              (so attackers can't discover which emails exist).
    422     : automatic validation errors.

GET /auth/me                                        (protected, small bonus endpoint)
    Does    : returns the current user; the React app uses it on page load to check
              "is my stored token still valid?"
    200     : UserOut
    401     : from get_current_user (see dependencies.py)
"""
