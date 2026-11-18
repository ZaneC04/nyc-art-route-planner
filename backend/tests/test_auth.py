"""backend/tests/test_auth.py: /auth tests and protected-route behaviour.

TO BUILD (one test each)
  - register -> 201, response has user_id/email and NO password or password_hash
  - register same email twice (also different capitalization) -> 409
  - register with short password or bad email -> 422
  - login with correct credentials -> 200 with access_token
  - login wrong password and login unknown email -> both 401 with the SAME detail message
  - GET /auth/me with token -> 200; without token -> 401; with garbage token -> 401; with expired token -> 401
  - a protected endpoint (GET /favorites) without a token -> 401
"""
