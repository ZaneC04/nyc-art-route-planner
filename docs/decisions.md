# Decision Log

Newest at the bottom. One entry per decision: what, why, date. Use this for the "challenges and
what I learned" slide.

## 2026-11-16: Monorepo
Backend, frontend, OTP config and scripts live in one repo. Simplest for a solo project and one `docker compose up`.

## 2026-11-16: MVP scope cut
Full proposal estimated at ~25-33 h against a ~15 h budget. Moved to stretch: Percent for Art, The Met,
bus GTFS, leg caching, saved-routes list/delete, per-place visit time. Kept: temporary art (cheap, shares ingest),
the fuller multi-page frontend. See SCHEDULE.md.

## 2026-11-16: Temporary art source
Parks Temporary Art Program (`3r2x-bnmj`) replaces the dead data.gov "Directory of Temporary Public Art".
Everything with coordinates is stored; "on view now" is filtered at query time.

## 2026-11-16: Small additions beyond the proposal's data model
`places.borough/artwork_type/is_temporary/installed_on/removed_on`, `routes.routing_mode` (records OTP vs fallback),
`GET /auth/me` (lets the frontend validate a stored token), `GET /health`.

## PENDING: OTP vs fallback (decide end of Nov 19)
Outcome of the 1-day spike: _fill in_ (OTP version/tag, API style GraphQL vs REST, graph build time/memory, or why fallback).

## PENDING: Routing API style
GraphQL (`/otp/gtfs/v1`) vs legacy REST, depends on the pinned OTP version. _fill in after the spike_
