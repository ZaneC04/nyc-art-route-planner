# backend/Dockerfile
# ---------------------------------------------------------------------------
# A Dockerfile is the RECIPE for the image that runs the API.
# (Express comparison: the steps you'd run by hand on a fresh machine:
#  install node, `npm install`, `node server.js`.)
#
# STATUS: BUILT (Nov 16). The steps, in order:
#   1. FROM python:3.12-slim
#   2. WORKDIR /app
#   3. COPY requirements.txt first, then `pip install --no-cache-dir -r requirements.txt`
#      (copying requirements BEFORE the code lets Docker cache the slow install layer, like copying
#       package.json before the rest of a Node app). No OS packages are needed (psycopg[binary]).
#   4. COPY the rest of the backend code (. .)
#   5. EXPOSE 8000, CMD uvicorn app.main:app on 0.0.0.0:8000
#      (docker-compose.yml overrides the command with --reload and bind-mounts ./backend over /app in development).
#
# NOTES
#   - Run Alembic migrations with:  docker compose exec api alembic upgrade head
#   - Run ingestion with:           docker compose exec api python -m ingest.run_ingest
#   - Not done: a non-root USER (optional hardening). The container creates root-owned __pycache__ folders in
#     backend/; consider PYTHONDONTWRITEBYTECODE=1 in the api environment.
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt . 
RUN pip install --no-cache-dir -r requirements.txt
COPY . . 
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]