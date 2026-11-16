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
