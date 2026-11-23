"""backend/app/models/__init__.py

STATUS: BUILT (Nov 17).

Imports every model class (User, Favorite, Place, Route, RouteLeg, RouteStop) so that
`import app.models` registers ALL six tables on Base.metadata. Alembic's autogenerate depends on
this: a model that is not imported here is silently left out of migrations (migrations/env.py
does `import app.models`). Add a line here whenever a new model file is created.
"""

from app.models.user import User
from app.models.favorite import Favorite
from app.models.place import Place
from app.models.route import Route
from app.models.route_leg import RouteLeg
from app.models.route_stop import RouteStop