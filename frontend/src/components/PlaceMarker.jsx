// frontend/src/components/PlaceMarker.jsx: one marker + its popup.
//
// TO BUILD
//   Props: place, isFavorite, isInRoute, routeIndex (number|null), canAddToRoute, onToggleRoute, onToggleFavorite
//   - <Marker position={[place.lat, place.lng]}> with a simple icon (no MTA imagery).
//   - Popup content: title, artist (if any), artwork type + borough, description,
//     "Temporary: on view until <removed_on>" when is_temporary and removed_on exists (stretch: all MVP places are permanent).
//   - Buttons: <FavoriteButton /> and an "Add to route / Remove from route" toggle
//     (disabled with a tooltip "Max 5 stops" when canAddToRoute is false).
