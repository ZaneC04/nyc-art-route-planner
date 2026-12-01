// frontend/src/components/RouteLine.jsx: draws a built route on the map. Must be rendered INSIDE <MapContainer> (it uses useMap()).
//
// STATUS: BUILT. Checked in a simulated browser against a real route: one red polyline of 698 points, first and last points
//   next to the first and last stop (lat/lng order correct), all points inside NYC, the view moved to contain the whole line.
//   Props: route (RouteOut).
//   - Each leg's geometry is GeoJSON [lng, lat]; Leaflet wants [lat, lng], so every pair is swapped before drawing.
//   - One <Polyline> (red, weight 4) with one line per leg.
//   - map.fitBounds(...) in a useEffect on [route]: the map re-frames only when a new route arrives, not on every render.
//     (The effect's dependency list is deliberately short; eslint's exhaustive-deps warning is expected.)
// NOT BUILT: a different colour per leg, markers numbered by visiting order.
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