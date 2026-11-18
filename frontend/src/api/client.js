// frontend/src/api/client.js: the one place that talks to the FastAPI backend.
// (Express comparison: a small axios instance with a base URL and auth interceptor.)
//
// TO BUILD
//   - API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000"
//   - request(path, { method, body, auth }) wrapper around fetch:
//       sets Content-Type: application/json, adds `Authorization: Bearer <token>` when logged in,
//       parses JSON, and on non-2xx throws an Error carrying { status, detail } (FastAPI errors look like {"detail": "..."}).
//       422 detail can be an ARRAY of validation errors: turn it into a readable string.
//       204 responses have no body: return null.
//   - On 401 from a protected call: clear the stored token and notify the app (so it redirects to /login).
//   Exported functions (match backend contracts in backend/app/routers/*):
//     register(email, password)            POST /auth/register   -> 201 user | 409 duplicate
//     login(email, password)               POST /auth/login      -> {access_token}
//     getMe()                              GET  /auth/me
//     getPlaces({ near, radius, limit })   GET  /places          -> PlaceOut[]
//     getPlace(placeId)                    GET  /places/{place_id}
//     getFavorites()                       GET  /favorites       -> PlaceOut[]
//     addFavorite(placeId)                 POST /favorites/{place_id}
//     removeFavorite(placeId)              DELETE /favorites/{place_id}
//     createRoute({ placeIds, startTime, title })   POST /routes -> RouteOut
//     getRoute(routeId)                    GET  /routes/{route_id}
//   Field names in JSON are snake_case (place_ids, start_time); convert at this boundary only.
