// frontend/src/components/PlaceMarker.jsx: one marker + its popup.
//
// STATUS: BUILT. Checked in a simulated browser: full and null-field places, the route button in all four states, the favorite
//   toggle in and out of the database, and the logged-out prompt.
//   Props: place, isInRoute, canAddToRoute, onToggleRoute(place), isFavorite, onToggleFavorite(place), isLoggedIn.
//   - <Marker position={[place.lat, place.lng]}> with Leaflet's default icon (see main.jsx). The parent sets `key` (place_id).
//   - <Popup>: title, artist (if any), "artwork_type · borough" (null parts dropped), description (if any), then:
//       - "Add to route" / "Remove from route", disabled with the tooltip "Max 5 stops" when the place is not selected and 5 are.
//       - Logged in: "☆ Favorite" / "★ Remove favorite". Logged out: "Log in to save favorites." (no API call).
// NOT BUILT: numbered icons for places in the route; "Temporary: on view until <removed_on>" (stretch: all MVP places are permanent).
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