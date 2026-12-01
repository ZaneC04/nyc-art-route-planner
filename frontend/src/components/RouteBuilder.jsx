// frontend/src/components/RouteBuilder.jsx: side panel to assemble and generate a route.
//
// TO BUILD
//   Props: selectedPlaces (ordered, 0-5), onReorder/onRemove, onRouteCreated(route), isLoggedIn
//   - List the selected stops in order with remove buttons and up/down buttons for reordering
//     (the order the user picks IS the visiting order; auto-optimizing is a stretch goal).
//   - Start time input (datetime-local), default: next whole hour today.
//     Note: transit data is only valid inside the GTFS feed window (2026-11-01 .. 2027-05-15);
//     warn if the chosen date is outside it.
//   - "Generate route" button: enabled only when logged in AND 2-5 stops selected.
//     Logged out -> show "Log in to build a route".
//   - Calls createRoute({ placeIds, startTime }). While waiting: spinner/"Finding route..."
//     (can take seconds). Disable the button to prevent double submits.
//   - Error messages from the API:
//       422 "No transit route found between A and B" -> show it as-is
//       502 "Routing service unavailable" -> "Routing is temporarily down, try again"
//       401 -> redirect to /login
//   - On success render the result: total time, then per stop "arrive HH:MM, stay N min", and for each leg
//     its duration with <Steps />. If routing_mode === "fallback" show "Estimated times".
//   - Optional MVP polish: "Clear route".

import { useState } from "react"
import { createRoute } from "../api/client.js"
import { Link } from "react-router-dom"
import Steps from './Steps.jsx'


const formatTime = (iso) => new Date(iso).toLocaleTimeString("en-US", { timeZone: "America/New_York", hour: "numeric", minute: "2-digit" })

const RouteBuilder = ({ stops, onRemove, onRouteBuilt, route, isLoggedIn }) => {
    const [startTime, setStartTime] = useState("")
    const [busy, setBusy] = useState(false)
    const [error, setError] = useState("")
    const handleBuilder = async () => {
        setError("")
        setBusy(true)
        try {
            const route = await createRoute({placeIds: stops.map(p => p.place_id), startTime })
            onRouteBuilt(route)
        }
         catch (err) {
            if (err.status === 502) {
                setError("Routing is temporarily down, try again")
            } else if (err.status === 401) {
                setError("Please log in to build a route")
            } else {
                setError(err.message)
            }
        } finally {
            setBusy(false)
        }
    }
    
    
    return <div>
        <ol>
            {stops.map((place) => <li key={place.place_id}>
                {place.title}
                <button type="button" onClick={() => onRemove(place)}>Remove</button>
            </li>)}
        </ol>
        <input type="datetime-local" value={startTime} onChange={e => setStartTime(e.target.value)}></input>
        {stops.length < 2 && <p>Pick at least 2 places on the map.</p>}
        <button onClick={handleBuilder} disabled={busy || stops.length < 2 || !startTime || !isLoggedIn}>{busy ? "Finding route..." : "Generate route"}</button>
        {!isLoggedIn && <p><Link to="/login">Log in</Link> to build a route.</p> }
        {error && <p>{error}</p>} 
        {route && (
            <>
                <h3>Total: {route.total_minutes} min ({route.travel_minutes} min travelling)</h3>
                <ol>
                    {route.stops.map((stop, i) => <li key={stop.position}>
                        {stop.place.title}: arrive {formatTime(stop.arrive_at)}, stay {stop.visit_minutes} min
                        {route.legs[i] && (
                            <details>
                                <summary>{Math.round(route.legs[i].duration_seconds / 60)} min to next stop</summary>
                                <Steps leg={route.legs[i]} />
                            </details>
                        )}
                    </li>)}
                </ol>
            </>
        )}
    </div>
}

export default RouteBuilder
