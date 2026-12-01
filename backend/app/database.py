"""backend/app/database.py: database engine, session factory, declarative Base and `get_db`.

STATUS: BUILT (Nov 16).

Express comparison: the file where you create and export your database connection.

WHAT IT CONTAINS
  engine        create_engine(settings.database_url, pool_pre_ping=True): the connection pool;
                pre-ping drops dead connections instead of failing the next request.
  SessionLocal  sessionmaker(bind=engine, autoflush=False): a factory for sessions. A session is
                one conversation with the DB: add/query objects, then commit (or roll back).
  Base          DeclarativeBase subclass. Every model inherits from it, and Alembic reads
                Base.metadata (via `import app.models`) to know which tables should exist.
  get_db()      FastAPI dependency (a generator): opens a session, yields it to the endpoint,
                always closes it afterwards (try/finally). Endpoints take it with
                `db: Session = Depends(get_db)`. (Express comparison: middleware that attaches
                `req.db` and cleans up after the response.)

Tables are NOT created here (no Base.metadata.create_all): Alembic owns the schema
(see migrations/).
"""
from app.config import settings
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy import create_engine

engine = create_engine(settings.database_url, pool_pre_ping=True)

SessionLocal = sessionmaker(bind=engine, autoflush=False)

class Base(DeclarativeBase):
  pass

def get_db():
  db = SessionLocal()
  try:
    yield db
  finally:
    db.close()
