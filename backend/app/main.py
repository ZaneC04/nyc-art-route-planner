"""backend/app/main.py: application entry point.

STATUS: PARTIALLY BUILT (Nov 16, router added Nov 19).

Express comparison: this is your `app.js` / `server.js`. It creates the app, attaches
middleware, mounts routers, and is what uvicorn runs (`uvicorn app.main:app`).

BUILT
  - `app = FastAPI(title="NYC Art Route Planner")`. FastAPI serves interactive docs at /docs
    (Swagger) and /redoc: use /docs to try every endpoint before the frontend exists.
  - `GET /health` -> 200 {"status": "ok"}  (a plain "is the API up?" check; it does NOT touch the DB)
  - `app.include_router(places.router)`  -> GET /places, GET /places/{place_id}

STILL TO BUILD
  1. CORS middleware (the `cors` npm package equivalent): allow `settings.cors_origin_list`
     (the React dev server, http://localhost:5173), credentials=False (Bearer header, not
     cookies), all methods, all headers. Needed before the frontend (Nov 23).
  2. Mount the other routers as they are written (Nov 21-22):
        app.include_router(auth.router)        # /auth/*
        app.include_router(favorites.router)   # /favorites/*
        app.include_router(routes.router)      # /routes/*
  3. Optional: make /health run `SELECT 1` (Depends(get_db)) and return 503
     {"status": "error", "db": "unreachable"} when the DB can't be reached.
  4. No business logic here. Keep this file short.
"""
from fastapi import FastAPI
from app.routers import places

app = FastAPI(title="NYC Art Route Planner")

@app.get('/health')
def health():
   return {'status': 'ok'}

app.include_router(places.router)


