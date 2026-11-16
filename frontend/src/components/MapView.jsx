// frontend/src/components/MapView.jsx: the Leaflet map (react-leaflet).
//
// TO BUILD
//   Props: places, selectedForRoute (ids), route (RouteOut | null), onSelectPlace(place)
//   - <MapContainer> centered on NYC (about lat 40.73, lng -73.97), zoom about 12.
//   - <TileLayer> OpenStreetMap tiles with attribution "© OpenStreetMap contributors" (REQUIRED).
//   - One <PlaceMarker> per place. Visually distinguish markers that are in the current route
//     (e.g. numbered 1-5 in route order).
//   - When `route` is set: draw <RouteLine>, and fit the map bounds to the route.
//   - Remember the coordinate order trap: API gives lat/lng fields on places (fine),
//     but route leg geometry is GeoJSON [lng, lat], and Leaflet wants [lat, lng].
