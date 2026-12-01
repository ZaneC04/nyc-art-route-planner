// frontend/src/pages/MapPage.jsx: the main screen. Map + place details + route builder.
//
// STATUS: BUILT. Checked in a simulated browser against the live API (765 markers, 5-stop limit, favorites in and out, real routes).
//   Props: user (null when logged out; from App.jsx).
//   State: places[] (from GET /places, all 765 at once, no clustering), selectedForRoute[] (place objects in the order picked, max 5:
//          that order IS the visiting order), route (RouteOut | null), favoriteIds (Set; loaded with getFavorites() when `user` is set).
//   Layout: a flex row: <MapView> on the left, <RouteBuilder> in a 320 px side panel.
//   Behaviors:
//     - Click a marker -> popup (PlaceMarker): details, "Add to route" / "Remove from route" (disabled at 5), and the favorite toggle
//       (shown when logged in; otherwise "Log in to save favorites.").
//     - toggleRoute changes the selection and clears the current route, so a stale line and timeline never stay on screen.
//     - toggleFavorite calls addFavorite / removeFavorite and then updates favoriteIds; a failed call leaves the heart as it was.
//     - RouteBuilder returns the built route through onRouteBuilt (setRoute); MapView draws the line, the panel shows total and timeline.
//     - Logged out: favoriteIds is passed down as an empty Set.
// NOT BUILT: a "Couldn't load places" retry button (a plain error line is shown), "Search this area" with getPlaces({ near, radius }).

import { useEffect, useState } from "react"
import { getPlaces, getFavorites, addFavorite, removeFavorite } from "../api/client.js"
import MapView from "../components/MapView.jsx"
import RouteBuilder from "../components/RouteBuilder.jsx"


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
            <MapView places={places} selectedForRoute={selectedForRoute.map(p => p.place_id)} onToggleRoute={toggleRoute} route={route} favoriteIds={user ? favoriteIds : new Set()} onToggleFavorite={toggleFavorite} isLoggedIn={!!user}/>
        </div>
        <div style={{ width: 320, padding: 8 }}>
            <RouteBuilder isLoggedIn={!!user} stops={selectedForRoute} onRemove={toggleRoute} onRouteBuilt={setRoute} route={route}/>
        </div>
    </div>
}   
export default MapPage