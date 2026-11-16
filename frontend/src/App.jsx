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
