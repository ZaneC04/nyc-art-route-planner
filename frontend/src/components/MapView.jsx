// frontend/src/components/MapView.jsx: the Leaflet map (react-leaflet).
//
// STATUS: PARTLY BUILT (Nov 27). Checked in a simulated browser against the live API: the map mounts with 765 markers and the
// "© OpenStreetMap contributors" attribution, no console errors. Real tiles and marker icons can only be judged in a real browser.
//
// BUILT
//   Props: places
//   - <MapContainer> centered on NYC ([lat, lng] = [40.73, -73.97], zoom 12) with an explicit height (a Leaflet map collapses without one).
//   - <TileLayer> OpenStreetMap tiles with attribution "© OpenStreetMap contributors" (REQUIRED).
//   - One <Marker key={place.place_id} position={[place.lat, place.lng]}> per place, each with a <Popup> showing the title.
//
// STILL TO BUILD
//   Props: selectedForRoute (ids), route (RouteOut | null), onSelectPlace(place)
//   - Replace the plain markers with <PlaceMarker> (full popup, favorite and route buttons); mark places in the route (1-5 in order).
//   - When `route` is set: draw <RouteLine>, and fit the map bounds to the route.
//   - Coordinate order trap: places have lat/lng fields (fine), but route leg geometry is GeoJSON [lng, lat] and Leaflet wants [lat, lng].
//   - If the default marker icons show as broken images in a production build, fix Leaflet's icon paths (see main.jsx).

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
