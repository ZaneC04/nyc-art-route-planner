// frontend/src/api/client.js: the one place that talks to the FastAPI backend.
// (Express comparison: a small axios instance with a base URL and auth interceptor.)
//
// STATUS: BUILT (Nov 26). Every function was run against the live API (Node, same fetch as the browser): public and protected
// calls, 204 -> null, 401/404/422 errors with readable text, API down, favorites add/list/remove, a real route with the snake_case body.
//
// BUILT
//   - API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000"; TOKEN_KEY ("nyc_art_token") is the one localStorage key.
//   - request(path, { method = "GET", body, auth = false } = {}): wrapper around fetch. Sends Content-Type: application/json, adds
//     `Authorization: Bearer <token>` when auth is true, returns parsed JSON (null for 204). On a non-2xx it throws an Error whose
//     .message is the readable text (a 422 detail ARRAY is joined with "; ") and whose .status is the HTTP status. If the network
//     fails it throws an Error with no .status ("Can't reach the server. Is the API running?"). Pages use err.status to pick a message.
//   - register(email, password), login(email, password), getMe()                       /auth/...
//   - getPlaces({ near: "lat,lng", radius, limit } = {}), getPlace(placeId)             /places...   (only given params are sent)
//   - getFavorites(), addFavorite(placeId), removeFavorite(placeId)                     /favorites... (login required)
//   - createRoute({ placeIds, startTime, title }), getRoute(routeId)                    /routes...   (login required)
//   snake_case conversion (place_ids, start_time) happens only inside createRoute.
//
// STILL TO DO
//   - On a 401 from a protected call: clear the stored token and notify the app so it redirects to /login (needs the auth state in App.jsx).

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000" 
export const TOKEN_KEY = "nyc_art_token"


export const request = async (path, { method = "GET", body, auth = false } = {}) => {
    const headers = {
         "Content-Type": "application/json" 
    }
    if (auth) {
        headers.Authorization = `Bearer ${localStorage.getItem(TOKEN_KEY)}`
    }
    let response;
    try {
        response = await fetch(API_URL + path, { method, headers, body: body ? JSON.stringify(body) : undefined })
    }
    catch {
        throw new Error(`Can't reach the server. Is the API running?`)
    }
    if (response.status === 204) {
        return null
    }
    
    const data = await response.json()
    
    if (!response.ok) {
        let message;
        if (Array.isArray(data.detail)) {
            message = data.detail.map(e => e.msg).join("; ")
        } else {
            message = data.detail
        }
        const error = new Error(message)
        error.status = response.status
        throw error
    }
    
    return data
}

export const register = (email, password) => {
    return request("/auth/register", {
        method: 'POST',
        body: {
            email,
            password
        }
    })
}

export const login = (email, password) => {
    return request('/auth/login', {
        method: 'POST',
        body: {
            email, 
            password
        }
    })
}

export const getMe = () => {
    return request('/auth/me', {
        auth: true
    })
}

export const getPlaces = ({near, radius, limit} = {}) => {
    const params = new URLSearchParams()
    if (near) {
        params.set("near", near)
    }
    if (radius) {
        params.set("radius", radius)
    }
    if (limit) {
        params.set('limit', limit)
    }
    return request(`/places?${params}`)
}

export const getPlace = (placeId) => {
    return request(`/places/${placeId}`)
}

export const getFavorites = () => {
    return request('/favorites', {
        auth: true
    })
}

export const addFavorite = (placeId) => {
    return request(`/favorites/${placeId}`, {
        method: 'POST',
        auth: true
    })
}

export const removeFavorite = (placeId) => {
    return request(`/favorites/${placeId}`, {
        method: 'DELETE',
        auth: true
    })
}

export const createRoute = ({placeIds, startTime, title }) => {
    return request('/routes', {
        method: 'POST',
        auth: true,
        body: {
            place_ids: placeIds,
            start_time: startTime,
            title: title
        }
    })
}

export const getRoute = (routeId) => {
    return request(`/routes/${routeId}`, {
        auth: true
    })
}