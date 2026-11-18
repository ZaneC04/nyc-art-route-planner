// frontend/src/components/RouteLine.jsx: draws a route on the map.
//
// TO BUILD
//   Props: route (RouteOut)
//   - For each leg with geometry: convert GeoJSON [lng, lat] pairs to Leaflet [lat, lng] and render a <Polyline>.
//   - Every leg has geometry (never null). In fallback mode (route.routing_mode === "fallback") the geometry is
//     straight segments, not a real path: draw those dashed so they read as estimates.
//   - Optionally color WALK sections differently from transit if steps carry per-step geometry
//     (not required for the MVP; one color per leg is fine).
//   - Rendered INSIDE <MapContainer> (it uses react-leaflet hooks/components).
