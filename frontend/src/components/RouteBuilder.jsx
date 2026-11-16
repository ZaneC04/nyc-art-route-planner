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
