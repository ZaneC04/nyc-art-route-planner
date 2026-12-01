// frontend/src/pages/LoginPage.jsx: log in or create an account.
//
// TO BUILD
//   - One form (email, password) with a toggle "Log in" / "Create account".
//   - Log in: call login(); on success store the token, load the user, navigate to "/" (or the page
//     the user was redirected from).
//   - Create account: call register(), then log in automatically with the same credentials.
//   - Error display (inline, under the form):
//       401 -> "Incorrect email or password"
//       409 -> "That email is already registered"
//       422 -> show the validation message (e.g. password must be at least 8 characters)
//       network failure -> "Can't reach the server. Is the API running?"
//   - Disable the submit button while the request is in flight.
//   - Client-side check only for UX (non-empty, password >= 8); the server is the real validator.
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