"""backend/app/routers/favorites.py: a user's personal list of saved places.

router = APIRouter(prefix="/favorites", tags=["favorites"])
EVERY endpoint here requires login: `user: User = Depends(get_current_user)`.
All return 401 {"detail": "Not authenticated"} (or "Invalid or expired token") without a valid token.

STATUS: BUILT (Nov 24). Mounted in main.py. All three endpoints checked with curl, including a second user (results below).

IMPLEMENTATION NOTES
  - GET /favorites calls services/places_query.favorite_places(db, user.user_id): a join of places and favorites filtered by the
    token's user id, newest favorite first, returning the same columns as PlaceOut (distance_m stays null).
  - POST uses a `response: Response` parameter so the function can override the decorator's default 201 with 200 when the
    favorite already exists (`response.status_code = 200`). It checks the place exists first (get_place), then looks for an
    existing row with both conditions (user and place). The UNIQUE (user_id, place_id) constraint is the backstop if the
    same request arrives twice at once.
  - DELETE has status_code=204 and no response_model (a 204 has no body); it looks up the row by (token user, place_id),
    so a user can never delete someone else's favorite: it just looks like "Favorite not found".

CHECKED (Nov 24): POST 1 -> 201, again -> 200 (same created_at), place 999999 -> 404; POST 2 then GET -> [place 2, place 1]
  with lat/lng; a second user gets [] and a 404 when trying to DELETE the first user's favorite; DELETE -> 204 with an empty
  body, again -> 404; no token -> 401 "Not authenticated", bad token -> 401 "Invalid or expired token".

SPEC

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
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session 
from sqlalchemy import select
from app.database import get_db
from app.models.user import User
from app.models.favorite import Favorite
from app.schemas.favorite import FavoriteOut
from app.schemas.place import PlaceOut
from app.dependencies import get_current_user
from app.services.places_query import get_place, favorite_places

router = APIRouter(prefix="/favorites", tags=["favorites"])

@router.get('', response_model=list[PlaceOut])
def favorites(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return favorite_places(db, user.user_id)

@router.post('/{place_id}', response_model=FavoriteOut, status_code=201)
def favorite_place(place_id: int, response: Response, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    place = get_place(db, place_id)
    if not place:
        raise HTTPException(status_code=404, detail="Place not found")
    favorite = db.scalar(select(Favorite).where(Favorite.user_id == user.user_id, Favorite.place_id == place_id))
    if favorite:
        response.status_code = 200
        return favorite
    favorite = Favorite(user_id=user.user_id, place_id=place_id)
    db.add(favorite)
    db.commit()
    db.refresh(favorite)
    return favorite

@router.delete('/{place_id}', status_code=204)
def delete_place(place_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    favorite = db.scalar(select(Favorite).where(Favorite.user_id == user.user_id, Favorite.place_id == place_id))
    if not favorite:
        raise HTTPException(status_code=404, detail="Favorite not found")
    db.delete(favorite)
    db.commit()