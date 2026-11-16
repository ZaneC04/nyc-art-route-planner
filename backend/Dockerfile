# backend/Dockerfile
# ---------------------------------------------------------------------------
# A Dockerfile is the RECIPE for the image that runs the API.
# (Express comparison: the steps you'd run by hand on a fresh machine:
#  install node, `npm install`, `node server.js`.)
#
# TO BUILD (one instruction per step, in this order):
#   1. FROM a slim Python image (python:3.12-slim or similar; pin the version).
#   2. WORKDIR /app
#   3. Install OS packages only if a Python dependency needs them
#      (psycopg[binary] usually needs none; skip unless the build fails).
#   4. COPY requirements.txt first, then RUN pip install --no-cache-dir -r requirements.txt
#      (copying requirements BEFORE the code lets Docker cache the slow install layer,
#       like copying package.json before the rest of your Node app).
#   5. COPY the rest of the backend code (. .).
#   6. EXPOSE 8000
#   7. CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
#      (docker-compose overrides this with --reload in development.)
#
# NOTES
#   - Run Alembic migrations with:  docker compose exec api alembic upgrade head
#   - Run ingestion with:           docker compose exec api python -m ingest.run_ingest
#   - Consider a non-root USER once everything works (optional).
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt . 
RUN pip install --no-cache-dir -r requirements.txt
COPY . . 
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]