"""backend/app/models/user.py: `users` table.

Models are Python classes that map to DB tables (Express comparison: a Sequelize model).

TO BUILD: class `User(Base)`, __tablename__ = "users"
    id             integer, primary key
    email          string(255), UNIQUE, NOT NULL, indexed. Store lower-cased.
    password_hash  string, NOT NULL. A bcrypt hash. NEVER store or return the plain password.
    created_at     timestamptz, NOT NULL, default now() (server side)

  Relationships (optional but handy):
    favorites -> list of Favorite;  routes -> list of Route
  Deleting a user should cascade-delete their favorites and routes.
"""
