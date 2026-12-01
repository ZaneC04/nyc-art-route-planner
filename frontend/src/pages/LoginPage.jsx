// frontend/src/pages/LoginPage.jsx: log in or create an account.
//
// STATUS: BUILT. Checked in a simulated browser against the live API: empty form, short password, wrong password, good login,
//   duplicate email, invalid email (422), network error, disabled button while the request runs, register + automatic login.
//   - One form (email, password) with a toggle button between "Log in" and "Create account".
//   - Props from App.jsx: onLogin(email, password), onRegister(email, password). On success navigate("/").
//   - Client-side check for UX only: empty email or a password under 8 characters shows a message and sends nothing (the server is the
//     real validator).
//   - Errors shown under the form: 401 "Incorrect email or password", 409 "That email is already registered", anything else
//     (422 validation text, "Can't reach the server. Is the API running?") shows the message from api/client.js.
//   - The submit button is disabled while the request is in flight.
// NOT BUILT: returning to the page the user was redirected from (always goes to "/").
import { useState } from "react"
import { useNavigate } from "react-router-dom"


const LoginPage = ({ onLogin, onRegister }) => {
    const [email, setEmail] = useState("") 
    const [password, setPassword] = useState("") 
    const [mode, setMode] = useState("login")
    const [error, setError] = useState("") 
    const [busy, setBusy] = useState(false)
    
    const navigate = useNavigate()

    const handleSubmit = async (e) => {
        e.preventDefault()
        if (!email.trim() || password.length < 8) {
            setError("Enter an email and a password of at least 8 characters")
            return
        }
        setError("")
        setBusy(true)
        try {
            mode === "login" ? await onLogin(email, password) : await onRegister(email, password)
            navigate("/")
        } catch (err) {
            if (err.status === 401) {
                setError("Incorrect email or password")
            } else if (err.status === 409) {
                setError("That email is already registered")
            } else {
                setError(err.message)
            }
        } finally {
            setBusy(false)
        }
    }
    
    return <form onSubmit={handleSubmit}>
        <input type="email" placeholder="Email" value={email} onChange={e => setEmail(e.target.value)} />
        <input type="password" value={password} placeholder="Password (8+ characters)" onChange={e => setPassword(e.target.value)}/>
        <button type="submit" disabled={busy}>{mode === "login" ? "Log in" : "Create account"}</button>
        {error && <p>{error}</p>}
        <button type="button" onClick={() => mode === "login" ? setMode("register") : setMode('login')}>{mode === "login" ? "Create account" : "Back to login"}</button>
    </form>
    


}
export default LoginPage