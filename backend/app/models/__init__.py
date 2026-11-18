"""backend/app/models/__init__.py

Import every model class here (User, Place, Favorite, Route, RouteStop, RouteLeg) so that
`import app.models` registers ALL tables on Base.metadata. Alembic's autogenerate depends on this.
"""

from app.models.user import User
from app.models.favorite import Favorite
from app.models.place import Place
from app.models.route import Route
from app.models.route_leg import RouteLeg
from app.models.route_stop import RouteStop