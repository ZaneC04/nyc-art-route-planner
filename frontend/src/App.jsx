// frontend/src/App.jsx: top-level layout, routes, and auth state.
//
// STATUS: BUILT. Checked in a simulated browser against the live API: valid token, Log out, expired token, protected route.
//   Auth state (plain useState; no Context library needed for one page tree):
//     - `token` starts from localStorage (key TOKEN_KEY); `user` is loaded with getMe() whenever the token changes.
//     - A bad or expired token makes getMe() fail, which runs handleLogout: the token is removed and the user is logged out.
//     - handleLogin(email, password), handleRegister (register, then log in with the same credentials), handleLogout.
//   Routes (react-router-dom):
//     "/"            -> <MapPage user={user} />                 public: anyone can browse the map
//     "/login"       -> <LoginPage onLogin onRegister />        log in or create an account
//     "/favorites"   -> <FavoritesPage />                       protected: <Navigate to="/login"> when there is no token
//   Layout: app name, links (Map, Favorites) and either the user's email + Log out or a Log in link. Minimal styling on purpose.
// NOT BUILT: auto-logout on a 401 from a protected call after the page has loaded (only the first getMe check does this; later the
//   error text is shown inline); a saved-routes page (stretch).
import { useState, useEffect } from "react"
import { TOKEN_KEY, login, register, getMe } from './api/client.js'
import { Routes, Route, Link, Navigate } from 'react-router-dom'
import MapPage from "./pages/MapPage.jsx"
import LoginPage from "./pages/LoginPage.jsx"
import FavoritesPage from "./pages/FavoritesPage.jsx"


const App = () => {
    const [token, setToken] = useState(() => localStorage.getItem(TOKEN_KEY))
    const [user, setUser] = useState(null)
    const handleLogout = () => {
        localStorage.removeItem(TOKEN_KEY)
        setToken(null)
        setUser(null)
    }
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

