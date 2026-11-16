"""backend/app/database.py: database engine, session, and declarative Base.

Express comparison: the file where you create your Sequelize/Knex instance and export it.

TO BUILD
  - `engine = create_engine(settings.database_url, pool_pre_ping=True)`
  - `SessionLocal = sessionmaker(bind=engine, autoflush=False)`: a factory for sessions.
    A session ≈ one "conversation" with the DB: you add/query objects, then commit.
  - `class Base(DeclarativeBase)`: all models inherit from this; Alembic reads
    Base.metadata to know which tables should exist.
  - `def get_db()`: a FastAPI DEPENDENCY (generator):
        opens a session -> yields it to the endpoint -> always closes it afterwards
        (try/finally). Endpoints receive it with `db: Session = Depends(get_db)`.
        (Express comparison: middleware that attaches `req.db` and cleans up after.)
  - Do not create tables here (no Base.metadata.create_all). Alembic owns the schema.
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
