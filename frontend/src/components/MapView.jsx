// frontend/src/components/MapView.jsx: the Leaflet map (react-leaflet).
//
// STATUS: BUILT. Checked in a simulated browser against the live API: 765 markers, attribution, popups, route line.
//   Props: places, selectedForRoute (ids), onToggleRoute(place), route (RouteOut | null), favoriteIds (Set), onToggleFavorite(place),
//          isLoggedIn.
//   - <MapContainer> centered on NYC ([lat, lng] = [40.73, -73.97], zoom 12) with an explicit height (a Leaflet map collapses without one).
//   - <TileLayer> OpenStreetMap tiles with the REQUIRED attribution "© OpenStreetMap contributors".
//   - One <PlaceMarker> per place (key = place_id); the route and favorite props are worked out per place here.
//   - When `route` is set, <RouteLine /> draws it and re-frames the map.
//   - Coordinate order: places carry lat/lng fields (fine); route leg geometry is GeoJSON [lng, lat] (swapped in RouteLine).
//   - Marker icons: see main.jsx (explicit icon URLs, needed for production builds).
// NOT BUILT: markers numbered 1-5 in route order (every marker uses the default icon; the popup button shows whether a place is selected).

import { MapContainer, TileLayer } from "react-leaflet"
import PlaceMarker from "./PlaceMarker"
import RouteLine from "./RouteLine"

const MapView = ({ places, selectedForRoute, onToggleRoute, route, favoriteIds, onToggleFavorite, isLoggedIn }) => {
    return <MapContainer center={[40.73, -73.97]} zoom={12} style={{height: "80vh", width: "100%"}}>
        <TileLayer url="https://tile.openstreetmap.org/{z}/{x}/{y}.png" attribution="© OpenStreetMap contributors"></TileLayer>
    {places.map(place => <PlaceMarker key={place.place_id} place={place} isInRoute={selectedForRoute.includes(place.place_id)} canAddToRoute={selectedForRoute.length < 5} onToggleRoute={onToggleRoute} isFavorite={favoriteIds.has(place.place_id)} onToggleFavorite={onToggleFavorite} isLoggedIn={isLoggedIn}/>)}
    {route && <RouteLine route={route} />}
    </MapContainer>
}

export default MapView
