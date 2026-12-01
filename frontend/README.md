# frontend/

React + Leaflet single-page app for the NYC Art Route Planner (Vite, React 19, React Router, react-leaflet).
Status: built and checked against the live API. See the `STATUS` comment at the top of each file under `src/`.

## Run it
The API must be running first (`docker compose up -d` from the repo root; see the root README).
```bash
cd frontend
npm install
npm run dev        # http://localhost:5173
```
- The URL must match `CORS_ORIGINS` in the root `.env` (default `http://localhost:5173`).
- The API address comes from `VITE_API_URL` (default `http://localhost:8000`).
- `npm run lint` (expect 0 errors and one `exhaustive-deps` warning in `RouteLine.jsx`, which is intentional) and `npm run build`
  (output in `dist/`, gitignored) also work.

## Using the app
1. Open the map (no login needed). Click a pin for the title, artist, type, borough and description.
2. "Create account" on the Log in page, or log in. After that each popup shows a favorite toggle and the Favorites page lists the saved places.
3. In popups, "Add to route" selects 2-5 places (the order of selection is the visiting order). Choose a start time (any date from
   2026-11-01 to 2027-05-15) and press "Generate route". Open "N min to next stop" under a stop for the walk and subway steps.
   Changing the selection clears the route.

## Layout of `src/`
```
main.jsx                 entry: BrowserRouter, Leaflet CSS and marker icons
App.jsx                  auth state, top bar, routes
api/client.js            fetch wrapper + one function per backend endpoint (the only place that calls the API)
pages/MapPage.jsx        map + side panel; holds places, selection, route, favorites
pages/LoginPage.jsx      log in / create account
pages/FavoritesPage.jsx  saved places (protected)
components/MapView.jsx, PlaceMarker.jsx, RouteLine.jsx   map, markers + popups, route polyline
components/RouteBuilder.jsx, Steps.jsx                   side panel and the step list
components/FavoriteButton.jsx                            unused stub (the toggle lives in PlaceMarker); safe to delete
```

## Rules
- Map attribution "© OpenStreetMap contributors" is required (the `TileLayer` `attribution` prop).
- No MTA logos, subway map images or line "bullet" icons: subway lines are plain text.
- Route geometry is GeoJSON `[lng, lat]`; Leaflet wants `[lat, lng]` (swapped in `RouteLine.jsx`).
- Times from the API are UTC; show them in `America/New_York` (`formatTime` in `RouteBuilder.jsx`).

## Known gaps
No numbered markers for route stops, no reordering, no retry button when places fail to load, no auto-logout on a 401 after the page has
loaded, no automated tests. See "Limitations and future work" in `docs/architecture.md`.
