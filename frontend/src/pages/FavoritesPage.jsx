// frontend/src/pages/FavoritesPage.jsx: the logged-in user's saved places. Protected route.
//
// STATUS: BUILT (Dec 1). Checked against the live API (empty state, list, remove with the database checked, logged-out redirect).
//   - On mount: getFavorites() -> list of the user's saved places, newest first, with title, artist (if any) and borough.
//     States: "Loading...", the error text, and the empty state "No favorites yet. Click a place on the map and choose ☆ Favorite.".
//   - Each row has a Remove button: removeFavorite(place_id), then the row is dropped from the list without a reload.
//   - Protected route: App.jsx redirects to /login when there is no token.
// NOT BUILT (stretch): title as a link back to the map focused on the place; "Add to route" per row; a "No longer on view" label
//   for temporary art whose removed_on is in the past (all MVP places are permanent).
import { useEffect, useState } from "react"
import { getFavorites, removeFavorite } from "../api/client.js"

const FavoritesPage = () => {
    const [places, setPlaces] = useState([])
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState("")

    useEffect(() => {
        getFavorites().then(setPlaces).catch(err => setError(err.message)).finally(() => setLoading(false))
    }, [])

    const handleRemove = async (place) => {
        try {
            await removeFavorite(place.place_id)
            setPlaces(list => list.filter(p => p.place_id !== place.place_id))
        } catch (err) {
            setError(err.message)
        }
    }

    if (loading) return <p>Loading...</p>
    if (places.length === 0 && !error) return <p>No favorites yet. Click a place on the map and choose ☆ Favorite.</p>
    return <div>
        <h2>Your favorites</h2>
        {error && <p>{error}</p>}
        <ul>
            {places.map(place => <li key={place.place_id}>
                <strong>{place.title}</strong>
                {place.artist && <> by {place.artist}</>}
                {" "}({place.borough})
                <button type="button" onClick={() => handleRemove(place)}>Remove</button>
            </li>)}
        </ul>
    </div>
}
export default FavoritesPage
