"""backend/app/routers/auth.py: account creation and login.

A router groups related endpoints (Express comparison: `express.Router()`), created with
`router = APIRouter(prefix="/auth", tags=["auth"])` and mounted in main.py.
Keep handlers thin: validate (schema) -> call a service -> return. Logic lives in services/.

STATUS: BUILT (Nov 24). Mounted in main.py. All three endpoints checked with curl against the running API (results below).

IMPLEMENTATION NOTES
  - register: body is a RegisterRequest (a Pydantic model parameter is read from the JSON body and validated first);
    lower-cases the email, looks it up with db.scalar(select(User).where(User.email == email)), 409 if found,
    otherwise User(email, password_hash=hash_password(...)), db.add, db.commit, db.refresh (refresh loads the
    database-generated user_id and created_at). response_model=UserOut keeps password_hash out of the response.
    The unique index on users.email is the backstop if two requests register the same email at the same moment.
  - login: body is a LoginRequest (no password length rules). ONE combined check, `user is None or not verify_password(...)`,
    so an unknown email and a wrong password give the identical 401. (An unknown email returns slightly faster because
    no hash is computed; accepted for this project.)
  - me: `current_user: User = Depends(get_current_user)`; the function just returns it.

CHECKED (Nov 24): register "Me@Example.com" -> 201, stored lower-case with a $2b$12$ hash; same email in another case -> 409;
  short password or bad email -> 422; login -> 200 with a bearer token (email matching is case-insensitive); wrong password,
  unknown email and a 1-character password -> the same 401; /auth/me with the token -> 200 UserOut, with no token ->
  401 "Not authenticated", with a bad token -> 401 "Invalid or expired token".

SPEC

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

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session 
from sqlalchemy import select
from app.database import get_db
from app.models.user import User
from app.schemas.auth import RegisterRequest, LoginRequest, UserOut, TokenOut
from app.services.security import hash_password, verify_password, create_access_token
from app.dependencies import get_current_user


router = APIRouter(prefix='/auth', tags=['auth'])

@router.post("/register", response_model=UserOut, status_code=201)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    email = body.email.lower()
    user = db.scalar(select(User).where(User.email == email))

    if user:
        raise HTTPException(status_code=409, detail="Email already registered")
    
    row = User(email=email, password_hash=hash_password(body.password))
    db.add(row)
    db.commit()
    db.refresh(row)
    return row

@router.post('/login', response_model=TokenOut, status_code=200)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    email = body.email.lower()
    user = db.scalar(select(User).where(User.email == email))
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    return TokenOut(access_token=create_access_token(user.user_id))

@router.get('/me', response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user



