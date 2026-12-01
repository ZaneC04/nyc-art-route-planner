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
import { Polyline, useMap } from "react-leaflet"
import { useEffect } from "react"

const RouteLine = ( {route} ) => {
    const lines = route.legs.map(leg => leg.geometry.coordinates.map(([lng, lat]) => [lat, lng]))
    const map = useMap()

    useEffect(() => {
        map.fitBounds(lines.flat())

    }, [route])

    return <Polyline positions={lines} pathOptions={{ color: "red", weight: 4 }} />
    
}

export default RouteLine