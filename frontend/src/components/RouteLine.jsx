// frontend/src/components/RouteLine.jsx: draws a route on the map.
//
// TO BUILD
//   Props: route (RouteOut)
//   - For each leg with geometry: convert GeoJSON [lng, lat] pairs to Leaflet [lat, lng] and render a <Polyline>.
//   - Legs without geometry (fallback mode): draw a dashed straight line between the two stops.
//   - Optionally color WALK sections differently from transit if steps carry per-step geometry
//     (not required for the MVP; one color per leg is fine).
//   - Rendered INSIDE <MapContainer> (it uses react-leaflet hooks/components).
