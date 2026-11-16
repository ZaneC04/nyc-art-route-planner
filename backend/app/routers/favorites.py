"""backend/app/routers/favorites.py: a user's personal list of saved places.

router = APIRouter(prefix="/favorites", tags=["favorites"])
EVERY endpoint here requires login: `user: User = Depends(get_current_user)`.
All return 401 {"detail": "Not authenticated"} (or "Invalid or expired token") without a valid token.

TO BUILD

POST /favorites/{place_id}
    Does    : add the place to the current user's favorites. IDEMPOTENT: favoriting something
              already favorited is not an error (the React heart button can just call it).
    201     : FavoriteOut {place_id, created_at}   when newly created
    200     : FavoriteOut                           when it already existed
    404     : {"detail": "Place not found"}         unknown place_id
    401     : not logged in

GET /favorites
    Does    : lists the current user's favorites, newest first, joined to the places table.
    200     : list[PlaceOut]   ([] if none). Includes expired temporary art? Yes, include it
              (it's still theirs), and the frontend can grey it out using removed_on.
    401     : not logged in

DELETE /favorites/{place_id}
    Does    : removes the favorite for the current user only.
    204     : no body, removed
    404     : {"detail": "Favorite not found"}      the user hadn't favorited it
    401     : not logged in
    Security: ALWAYS filter by user_id from the token; never trust a user id from the URL/body.
"""
