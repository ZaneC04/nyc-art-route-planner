// frontend/src/components/RouteBuilder.jsx: side panel to assemble and generate a route.
//
// STATUS: BUILT. Checked in a simulated browser against the live API: stops in order, remove, button states, a real route with
//   totals and times compared to the API, the three error messages, the logged-out prompt, OTP stopped.
//   Props: stops (ordered, from MapPage), onRemove(place), onRouteBuilt(route), route (RouteOut | null), isLoggedIn.
//   - Numbered list of the selected stops with a Remove button each; the order picked IS the visiting order.
//   - Start time: <input type="datetime-local">, sent as a naive string that the API reads as New York time. Required, no default.
//   - "Generate route" is enabled only with 2+ stops, a start time and a logged-in user; logged out shows "Log in to build a route."
//     with a link to /login. While waiting the button reads "Finding route..." and is disabled (no double submits).
//   - Calls createRoute({ placeIds, startTime }). Errors: 502 "Routing is temporarily down, try again", 401 "Please log in to build a
//     route", anything else shows the API's message (for example "Start time must be between 2026-11-01 and 2027-05-15." or
//     "No transit route found for this trip").
//   - Result: "Total: N min (M min travelling)", then each stop with its arrival time in New York time and the visit minutes, and for
//     every leg a <details> ("N min to next stop") that expands to <Steps /> (walk / subway steps).
// NOT BUILT: up/down reordering, a default start time, a warning before submitting a date outside the feed window (the server error
//   is shown instead), an explicit "Clear route" button (changing the selection clears it), the "Estimated times" label for
//   routing_mode "fallback" (fallback.py was never needed), a redirect to /login on a 401 (a message is shown).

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
