// frontend/src/pages/FavoritesPage.jsx: the logged-in user's saved places. Protected route.
//
// TO BUILD
//   - On mount: getFavorites() -> list (title, artist, borough, type). Empty state: "No favorites yet. Find some on the map."
//   - Each row: title (link back to the map focused on that place, e.g. /?place=<place_id>), a remove button
//     (removeFavorite then drop it from the list without a full reload).
//   - (Stretch: only matters once temporary art is loaded.) Temporary art whose `removed_on` is in the past: show a small "No longer on view" label.
//   - Optional: "Add to route" next to each row, sending the user to the map with it selected.
//   - 401 -> App redirects to /login (handled by the client wrapper).
