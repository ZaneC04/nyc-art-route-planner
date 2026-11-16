// frontend/src/components/FavoriteButton.jsx: heart/star toggle.
//
// TO BUILD
//   Props: placeId, isFavorite, isLoggedIn, onChange(newState)
//   - Logged out: clicking shows "Log in to save favorites" with a link to /login (no API call).
//   - Logged in: optimistic update. Flip the state immediately, call addFavorite / removeFavorite,
//     and revert + show a short error if the request fails.
//   - Buttons need an accessible label ("Add to favorites" / "Remove from favorites").
