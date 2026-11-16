#!/usr/bin/env bash
# scripts/otp_smoke_test.sh
# ---------------------------------------------------------------------------
# PURPOSE
#   The pass/fail check for the Nov 19 OTP spike: ask OTP for ONE trip between
#   two known NYC points and confirm it returns an itinerary.
#
# TO BUILD
#   - Base URL from $OTP_BASE_URL, default http://localhost:8080 (script runs on the host).
#   - Pick two points far enough apart to need the subway, e.g.
#       From: Met Fifth Ave area  ~ lat 40.7794, lon -73.9632
#       To  : Brooklyn Bridge Park ~ lat 40.7000, lon -73.9967
#   - Departure date/time MUST be inside the GTFS feed window (2026-11-01 .. 2027-05-15),
#     on a weekday, mid-day. Hardcode or accept as an argument.
#   - Use the endpoint style the pinned OTP version supports (GraphQL at /otp/gtfs/v1 or
#     legacy REST; see otp/README.md) and `curl -s`.
#   - Check the response with `jq`: itinerary exists, has >= 1 leg, a leg with mode
#     SUBWAY (or RAIL), a duration, and geometry. Print a short summary:
#       "OK: 1 itinerary, 4 legs, 31 min, modes: WALK SUBWAY WALK"
#
# SUCCESS: exit 0 and print the summary.
# FAILURE: exit 1 with the reason (OTP not reachable / graph still building /
#          no itineraries: check date window and that the OSM+GTFS overlap).

echo "otp_smoke_test.sh is not implemented yet" >&2
exit 1
