"""backend/app/main.py: application entry point.

Express comparison: this is your `app.js` / `server.js`. It creates the app, attaches
middleware, mounts routers, and is what uvicorn runs (`uvicorn app.main:app`).

TO BUILD
  1. Create `app = FastAPI(title="NYC Art Route Planner", version="0.1.0")`.
     FastAPI auto-generates interactive docs at /docs (Swagger) and /redoc. You will use
     /docs to test every endpoint before the frontend exists.
  2. CORS middleware (≈ the `cors` npm package): allow origins from
     settings.cors_origins (the React dev server, http://localhost:5173), allow
     credentials=False (we use a Bearer header, not cookies), all methods, all headers.
  3. Mount routers (≈ app.use("/auth", authRouter)):
        app.include_router(auth.router)        # /auth/*
        app.include_router(places.router)      # /places/*
        app.include_router(favorites.router)   # /favorites/*
        app.include_router(routes.router)      # /routes/*
  4. Health check endpoint:
        GET /health
        200 -> {"status": "ok", "db": "ok"}   (runs `SELECT 1` against the DB)
        503 -> {"status": "error", "db": "unreachable"}  when the DB can't be reached
     Handy for docker-compose healthchecks and for "is my stack up?" debugging.
  5. No business logic here. Keep this file short.

DAY: Nov 16 (hello world + health), routers get added as they are built.
"""
from fastapi import FastAPI

app = FastAPI(title="NYC Art Route Planner")

@app.get('/health')
def health():
   return {'status': 'ok'}
