// frontend/src/components/PlaceMarker.jsx: one marker + its popup.
//
// STATUS: PARTLY BUILT (Nov 30).
// BUILT
//   Props: place, isInRoute, canAddToRoute, onToggleRoute(place)
//   - <Marker position={[place.lat, place.lng]}> with Leaflet's default icon. The parent sets `key` (place.place_id).
//   - <Popup>: title, artist (if any), "artwork_type · borough" (null parts dropped), description (if any), and one button:
//     "Add to route" / "Remove from route", disabled with the tooltip "Max 5 stops" when the place is not selected and 5 are.
// STILL TO BUILD
//   Props: isFavorite, routeIndex (number|null), onToggleFavorite
//   - <FavoriteButton /> in the popup; a numbered icon (1-5) for places in the route.
//   - "Temporary: on view until <removed_on>" when is_temporary and removed_on exist (stretch: all MVP places are permanent).
import { Marker, Popup } from "react-leaflet";

const PlaceMarker = ({ place, isInRoute, canAddToRoute, onToggleRoute, isFavorite, onToggleFavorite, isLoggedIn }) => {
    const disabled = !isInRoute && !canAddToRoute
    return <Marker position={[place.lat, place.lng]}>
        <Popup>
        <strong>{place.title}</strong>
        {place.artist && <p>By {place.artist}</p> }
        <p>{[place.artwork_type, place.borough].filter(Boolean).join(" · ")}</p>
        {place.description && <p>{place.description}</p>}
        <button onClick={() => onToggleRoute(place)} disabled={disabled} title={disabled ? "Max 5 stops" : undefined}>
            {isInRoute ? "Remove from route" : "Add to route"}
        </button>
        {isLoggedIn ? <button onClick={() => 
            onToggleFavorite(place)}>{isFavorite ? "★ Remove favorite" : "☆ Favorite"}</button> : <p>Log in to save favorites.</p>}
        </Popup>
    </Marker>
}
export default PlaceMarker