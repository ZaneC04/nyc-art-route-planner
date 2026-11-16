# frontend/

React + Leaflet single-page app. Every file under `src/` currently holds only a comment block
describing what to build.

## Scaffold (Nov 21)
Run once from the repo root, then keep the planned `src/` layout:
```
npm create vite@latest frontend -- --template react
cd frontend && npm install react-router-dom leaflet react-leaflet
```
(`create vite` will want to overwrite/add `index.html`, `package.json`, `vite.config.js`, `src/main.jsx`.
Keep the commented stub files in this folder and merge, don't delete them.)

## Dev server
`npm run dev` -> http://localhost:5173 (must match CORS_ORIGINS in `.env`).
API base URL comes from `VITE_API_URL` (default http://localhost:8000).

## Required on the map
Attribution text: "© OpenStreetMap contributors" (Leaflet's TileLayer `attribution` prop).
Do not use MTA logos, subway map images, or line "bullet" icons; plain text line names only.
