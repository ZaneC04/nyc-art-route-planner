// frontend/src/main.jsx: React entry point.
//
// STATUS: BUILT.
//   - Imports Leaflet's CSS once for the whole app (the map renders broken without it).
//   - Mounts <App /> into the <div id="root"> from index.html with createRoot(...).render(...), wrapped in <BrowserRouter>
//     so every component below can use <Link>, <Routes> and the URL hooks.
//   - Sets Leaflet's default marker icon URLs from imported image files. Without it the markers are broken images in a production
//     build (npm run build), because Vite inlines the PNGs into the CSS as base64 and Leaflet cannot guess a path from that.

import "leaflet/dist/leaflet.css"
import L from "leaflet"
import iconUrl from "leaflet/dist/images/marker-icon.png"
import iconRetinaUrl from "leaflet/dist/images/marker-icon-2x.png"
import shadowUrl from "leaflet/dist/images/marker-shadow.png"
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from "react-router-dom"
import App from "./App.jsx"

// Leaflet guesses its marker icon paths from the CSS, which breaks when Vite inlines the images in a production build.
delete L.Icon.Default.prototype._getIconUrl
L.Icon.Default.mergeOptions({ iconUrl, iconRetinaUrl, shadowUrl })

createRoot(document.getElementById("root")).render(
    <BrowserRouter>
    <App />
    </BrowserRouter>
)