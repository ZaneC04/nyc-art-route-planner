#!/usr/bin/env bash
# scripts/otp_smoke_test.sh
# ---------------------------------------------------------------------------
# PURPOSE
#   The pass/fail check for OpenTripPlanner (written for the Nov 23 spike): ask OTP for ONE subway trip between
#   two known NYC points and confirm it comes back with a real itinerary.
#
# STATUS: BUILT (Nov 23). Run from anywhere:   ./scripts/otp_smoke_test.sh [departure-datetime]
#
# WHAT IT DOES
#   - Base URL from $OTP_BASE_URL (default http://localhost:8080; it runs on the host, not in a container).
#   - Departure is the first argument or 2026-11-24T12:00:00-05:00. It MUST carry a UTC offset (EST is -05:00),
#     fall on a day inside the GTFS feed window (2026-11-01 .. 2027-05-15), and preferably be a weekday mid-day.
#   - Trip: Met, Fifth Ave (40.7794, -73.9632) -> Brooklyn Bridge Park (40.7000, -73.9967), first itinerary only.
#   - Sends a GraphQL `planConnection` query to POST $BASE/otp/gtfs/v1. The query goes in a heredoc and is wrapped into
#     JSON with `jq -n --arg`, which handles the quote escaping.
#   - GraphQL answers HTTP 200 even when a query FAILED, so it checks the body, not just the status code:
#       1. curl fails (-s -f)          -> "FAIL: OTP not reachable"
#       2. `.errors` present in body   -> "FAIL: <first error message>"
#       3. no itineraries              -> "FAIL: no itineraries (check the date window ...)"
#       4. no leg with mode SUBWAY     -> "FAIL: itinerary has no SUBWAY leg"
#          (a date outside the feed window gives a walk-only itinerary and lands here)
#   - Success prints:  "OK: 3 legs, 60 min, modes: WALK SUBWAY WALK"   (checked Nov 23, Tuesday noon; Saturday gives 58 min).
#
# EXIT CODE: 0 on success; 1 on any FAIL (the reason goes to stderr). Needs `curl` and `jq` on the host.
#
# Reuse: services/otp_client.py (Nov 25) sends the same query from Python with httpx.

set -euo pipefail
BASE="${OTP_BASE_URL:-http://localhost:8080}"
DEPART="${1:-2026-11-24T12:00:00-05:00}"

QUERY=$(cat <<EOF
{ planConnection(
    origin: {location:{coordinate:{latitude:40.7794,longitude:-73.9632}}}
    destination: {location:{coordinate:{latitude:40.7000,longitude:-73.9967}}}
    dateTime: {earliestDeparture:"$DEPART"}
    first: 1
  ) { edges { node { duration legs { mode duration route { shortName } legGeometry { points } } } } } }
EOF
)

RESPONSE=$(curl -s -f -X POST "$BASE/otp/gtfs/v1" -H 'Content-Type: application/json' \
  -d "$(jq -n --arg q "$QUERY" '{query: $q}')") \
  || { echo "FAIL: OTP not reachable at $BASE" >&2; exit 1; }

if echo "$RESPONSE" | jq -e '.errors' >/dev/null; then
  echo "FAIL: $(echo "$RESPONSE" | jq -r '.errors[0].message')" >&2
  exit 1
fi

echo "$RESPONSE" | jq -e '.data.planConnection.edges | length > 0' >/dev/null \
  || { echo "FAIL: no itineraries (check the date window and that OSM and GTFS overlap)" >&2; exit 1; }
echo "$RESPONSE" | jq -e '.data.planConnection.edges[0].node.legs | any(.mode == "SUBWAY")' >/dev/null \
  || { echo "FAIL: itinerary has no SUBWAY leg" >&2; exit 1; }

echo "$RESPONSE" | jq -r '.data.planConnection.edges[0].node |
  "OK: \(.legs | length) legs, \((.duration / 60) | round) min, modes: \(.legs | map(.mode) | join(" "))"'
