// frontend/src/App.jsx: top-level layout, routes, and auth state.
//
// TO BUILD
//   Auth state (React Context or a small hook; keep it simple):
//     - `token` + `user`, stored in localStorage under one key.
//     - On load: if a token exists, call GET /auth/me. If 401, clear it (expired token).
//     - Expose login(email, password), register(...), logout().
//   Routes (react-router-dom):
//     "/"            -> <MapPage />        public: anyone can browse the map
//     "/login"       -> <LoginPage />      also handles "create account"
//     "/favorites"   -> <FavoritesPage />  protected: redirect to /login when logged out
//   Layout: simple top bar with the app name, links (Map, Favorites), and Login/Logout.
//   No styling work beyond a readable layout; "a plain map and list is enough".
//   STRETCH (not MVP): "/routes" saved routes page.
import { useState, useEffect } from "react"
import { TOKEN_KEY, login, register, getMe } from './api/client.js'
import { Routes, Route, Link, Navigate } from 'react-router-dom'
import MapPage from "./pages/MapPage.jsx"
import LoginPage from "./pages/LoginPage.jsx"
import FavoritesPage from "./pages/FavoritesPage.jsx"


const App = () => {
    const [token, setToken] = useState(() => localStorage.getItem(TOKEN_KEY))
    const [user, setUser] = useState(null)
    useEffect(() => {
        if (token) {
            getMe().then(setUser).catch(handleLogout)
        }
    }, [token])
    const handleLogin = async (email, password) => {
        const data = await login(email, password)
        localStorage.setItem(TOKEN_KEY, data.access_token)
        setToken(data.access_token)
    }
    const handleRegister = async (email, password) => {
        await register(email, password)
        await handleLogin(email, password)
    }
    const handleLogout = () => {
        localStorage.removeItem(TOKEN_KEY)
        setToken(null)
        setUser(null)
    }
    return <>
    <h1>NYC Art Route Planner</h1>
    <Link to="/">Map</Link>
    <Link to="/favorites">Favorites</Link>
    {user ? (
        <>
            <p>{user.email}</p>
            <button onClick={handleLogout}>Log out</button>
        </>
    ) : <Link to="/login">Log in</Link>}
    <Routes>
    <Route path="/" element={<MapPage user={user} />}></Route>
    <Route path="/login" element={<LoginPage onLogin={handleLogin} onRegister={handleRegister} />}></Route>
    <Route path="/favorites" element={token ? <FavoritesPage /> : <Navigate to="/login" replace />}></Route>
    </Routes>
    </>

}

export default App

