#!/usr/bin/env python3
"""Upcoming fixtures with open fouls markets, then one fixture's fouls lines.

    export FIXTUREODDS_KEY=fo_live_...    # optional: without it the demo key is used
    python3 python/quickstart.py

Standard library only. FIXTUREODDS_SITE picks the bookmaker (default: 1xbet).
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = os.environ.get("FIXTUREODDS_BASE", "https://fixtureodds.com/api/v1").rstrip("/")
SITE = os.environ.get("FIXTUREODDS_SITE", "1xbet")
KEY = os.environ.get("FIXTUREODDS_KEY") or "demo"
USER_AGENT = "fixtureodds-examples/1.0 (+https://github.com/fixtureodds/examples)"


def get(path, **params):
    """GET a FixtureOdds endpoint and return the JSON body; exit with the API's error message on failure."""
    query = urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
    url = f"{BASE}{path}" + (f"?{query}" if query else "")
    request = urllib.request.Request(url, headers={"Authorization": f"Bearer {KEY}", "Accept": "application/json", "User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.load(response)
    except urllib.error.HTTPError as err:
        try:
            error = json.load(err).get("error", {})
        except ValueError:
            error = {}
        sys.exit(f"HTTP {err.code}: {error.get('code', 'error')}: {error.get('message', err.reason)}")


def main():
    if KEY == "demo":
        print("No FIXTUREODDS_KEY set: using the demo key (a few upcoming fixtures, no account needed).", file=sys.stderr)

    sites = get("/sites")["data"]
    print("Sites in your plan:", ", ".join(s["code"] for s in sites) or "none")

    fixtures = get(f"/{SITE}/fixtures", family="fouls", limit=10)["data"]
    if not fixtures:
        print("No upcoming fixtures with open fouls markets right now.")
        return
    print(f"\nNext fixtures with fouls markets on {SITE}:")
    for fx in fixtures:
        league = (fx.get("league") or {}).get("name", "")
        print(f"  {fx['startsAt'][:16].replace('T', ' ')} UTC  {fx['home']} v {fx['away']}  ({league})")

    fx = fixtures[0]
    stats = get(f"/{SITE}/fixtures/{fx['id']}/stats", family="fouls", period=0)["data"]
    print(f"\nFouls markets for {fx['home']} v {fx['away']}, full time:")
    for family in stats:
        for period in family["periods"]:
            for market in period["markets"]:
                prices = [
                    f"{s['name']}{' ' + str(s['line']) if s['line'] is not None else ''} @ {s['price']}"
                    for s in market["selections"]
                    if s["price"] is not None
                ]
                more = f" (+{len(prices) - 4} more)" if len(prices) > 4 else ""
                print(f"  {market['name']}: {' | '.join(prices[:4])}{more}")


if __name__ == "__main__":
    main()
