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

import { useEffect, useState } from "react"
import { getPlaces, getFavorites, addFavorite, removeFavorite } from "../api/client.js"
import MapView from "../components/MapView.jsx"
import RouteBuilder from "../components/RouteBuilder.jsx"


//   Loading + error states for the places request ("Couldn't load places" with a retry button).
const MapPage = ({ user }) => {
        const [places, setPlaces] = useState([])
        const [loading, setLoading] = useState(true)
        const [error, setError] = useState("")
        const [selectedForRoute, setSelectedForRoute] = useState([])
        const [route, setRoute] = useState(null)
        const [favoriteIds, setFavoriteIds] = useState(new Set())

        const toggleRoute = (place) => {
            setRoute(null)
            if (selectedForRoute.some(p => p.place_id === place.place_id)) {
                setSelectedForRoute(list => list.filter(p => p.place_id !== place.place_id))
            } else {
                setSelectedForRoute(list => [...list, place])
            }
        }

        useEffect(() => {
            getPlaces().then(setPlaces).catch(err => setError(err.message)).finally(() => setLoading(false))

        }, [])
        
        useEffect(() => {
            if (user) {
                getFavorites().then(list => setFavoriteIds(new Set(list.map(p => p.place_id))))
            } else {
                setFavoriteIds(new Set())
            }
        }, [user])
    
        const toggleFavorite = async (place) => {
            try {
                if (favoriteIds.has(place.place_id)) {
                    await removeFavorite(place.place_id)
                    setFavoriteIds(prev => {
                        const next = new Set(prev)
                        next.delete(place.place_id); return next })
                } else {
                    await addFavorite(place.place_id)
                    setFavoriteIds(prev => {
                        const next = new Set(prev)
                        next.add(place.place_id); return next })
                }
            } catch {
                // the API call failed (e.g. expired token): leave the heart as it was
            }
        }


    if (loading) return <p>Loading...</p>
    if (error) return <p>{error}</p>
    return <div style={{ display: 'flex' }}>
        <div style={{ flex: 1 }}>
            <MapView places={places} selectedForRoute={selectedForRoute.map(p => p.place_id)} onToggleRoute={toggleRoute} route={route} favoriteIds={favoriteIds} onToggleFavorite={toggleFavorite} isLoggedIn={!!user}/>
        </div>
        <div style={{ width: 320, padding: 8 }}>
            <RouteBuilder isLoggedIn={!!user} stops={selectedForRoute} onRemove={toggleRoute} onRouteBuilt={setRoute} route={route}/>
        </div>
    </div>
}   
export default MapPage