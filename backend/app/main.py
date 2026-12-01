"""backend/app/main.py: application entry point.

STATUS: BUILT (Nov 16, routers added Nov 19-26). All four routers are mounted: places, auth, favorites, routes.

BUILT
  - `app = FastAPI(title="NYC Art Route Planner")`. FastAPI serves interactive docs at /docs (Swagger) and /redoc: use /docs
    to try every endpoint (its Authorize button takes a token from POST /auth/login).
  - `GET /health` -> 200 {"status": "ok"}  (a plain "is the API up?" check; it does NOT touch the DB)
  - Routers: places (GET /places, GET /places/{place_id}), auth (POST /auth/register, POST /auth/login, GET /auth/me),
    favorites (POST/GET/DELETE /favorites...), routes (POST /routes, GET /routes/{route_id}; Nov 26). Each is added with `app.include_router(...)`.
  - CORS middleware (Nov 24): `app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origin_list,
    allow_credentials=False, allow_methods=["*"], allow_headers=["*"])`. The allowed origin is the React dev server
    (http://localhost:5173, from CORS_ORIGINS in .env). allow_credentials=False because auth is a Bearer header, not cookies.
    Checked with curl: a preflight from localhost:5173 gets access-control-allow-origin and allow-headers: authorization; a request
    from another origin gets no access-control-allow-origin header, so a browser would not let that page read it.

STILL TO BUILD
  Optional: make /health run `SELECT 1` (Depends(get_db)) and return 503
     {"status": "error", "db": "unreachable"} when the DB can't be reached.
  No business logic here. Keep this file short.
"""
from fastapi import FastAPI
from app.routers import places, auth, favorites, routes
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings

app = FastAPI(title="NYC Art Route Planner")

@app.get('/health')
def health():
   return {'status': 'ok'}

app.include_router(places.router)
app.include_router(auth.router)
app.include_router(favorites.router)
app.include_router(routes.router)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origin_list, allow_credentials=False, allow_methods=['*'], allow_headers=["*"])
