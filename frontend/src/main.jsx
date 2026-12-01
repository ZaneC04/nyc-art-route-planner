// frontend/src/main.jsx: React entry point (Express comparison: the file that starts the server).
//
// STATUS: BUILT (Nov 26).
//   - Imports Leaflet's CSS once for the whole app (the map renders broken without it).
//   - Mounts <App /> into the <div id="root"> from index.html with createRoot(...).render(...), wrapped in <BrowserRouter>
//     so every component below can use <Link>, <Routes> and the URL hooks.
// STILL TO DO (only if needed): fix Leaflet's default marker icon paths here if markers show as broken images
//   (known bundler issue; use your own simple icon or the imported default icon URLs).

import "leaflet/dist/leaflet.css"
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from "react-router-dom"
import App from "./App.jsx"

createRoot(document.getElementById("root")).render(
    <BrowserRouter>
    <App />
    </BrowserRouter>
)