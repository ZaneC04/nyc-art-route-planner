// frontend/src/pages/MapPage.jsx: the main screen. Map + place details + route builder.
//
// TO BUILD
//   State: places[], selectedPlace, selectedForRoute[] (ordered, max 5), favoriteIds (Set), route (RouteOut|null)
//   On mount: getPlaces() -> markers (all on-view places, about 800; fine without clustering).
//             If logged in: getFavorites() -> favoriteIds.
//   Layout: <MapView> filling most of the screen, a side panel with <RouteBuilder>.
//   Behaviors:
//     - Click a marker -> popup (PlaceMarker) with title, artist, description and buttons:
//         <FavoriteButton> (only meaningful when logged in; otherwise prompts login)
//         "Add to route" / "Remove from route" (disabled once 5 are selected)
//     - Optional: "Search this area" button using the map center -> getPlaces({ near, radius }).
//     - When RouteBuilder returns a route, store it in `route`; MapView draws it and the panel shows
//       the timeline, steps and total.
//   Loading + error states for the places request ("Couldn't load places" with a retry button).
