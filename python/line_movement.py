#!/usr/bin/env python3
"""How a fixture's main total line moved: the Over price of the most balanced line, change by change.

    export FIXTUREODDS_KEY=fo_live_...    # optional: without it the demo key is used
    python3 python/line_movement.py                      # next fixture with corners markets
    python3 python/line_movement.py ev_xxxxxxxxxxxx      # a fixture id from /fixtures
    python3 python/line_movement.py --family yellow_cards --plot

The "main" line is the one whose Over and Under prices are closest, the line the bookmaker treats as
the middle of the market. --plot draws a step chart (needs matplotlib). Standard library otherwise.
"""
import argparse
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
FAMILIES = ["fouls", "offsides", "shots", "shots_on_target", "corners", "yellow_cards"]


def get(path, **params):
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


def main_line(markets):
    """The (line, over, under) of the match-total market whose Over and Under prices are closest."""
    total = next((m for m in markets if m["name"].endswith(". Total")), None)
    if not total:
        return None
    by_line = {}
    for s in total["selections"]:
        if s["line"] is None or s["price"] is None:
            continue
        side = "over" if s["name"].lower().startswith("over") else "under" if s["name"].lower().startswith("under") else None
        if side:
            by_line.setdefault(s["line"], {})[side] = s
    pairs = [(line, p["over"], p["under"]) for line, p in by_line.items() if "over" in p and "under" in p]
    return min(pairs, key=lambda t: abs(t[1]["price"] - t[2]["price"])) if pairs else None


def history(selection_id):
    """Every price change of one selection, oldest first, following the cursor."""
    points, cursor = [], None
    while True:
        page = get(f"/{SITE}/selections/{selection_id}/history", limit=5000, cursor=cursor)
        points += page["data"]
        cursor = page["meta"].get("nextCursor")
        if not cursor:
            return points


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("fixture", nargs="?", help="fixture id (ev_...); default: the next fixture with this family")
    parser.add_argument("--family", default="corners", choices=FAMILIES)
    parser.add_argument("--plot", action="store_true", help="draw a step chart (needs matplotlib)")
    args = parser.parse_args()
    if KEY == "demo":
        print("No FIXTUREODDS_KEY set: using the demo key (a few upcoming fixtures, no account needed).", file=sys.stderr)

    fixture_id = args.fixture
    if not fixture_id:
        fixtures = get(f"/{SITE}/fixtures", family=args.family, limit=1)["data"]
        if not fixtures:
            sys.exit(f"No upcoming fixtures with {args.family} markets right now.")
        fixture_id = fixtures[0]["id"]
    fixture = get(f"/{SITE}/fixtures/{fixture_id}")["data"]

    stats = get(f"/{SITE}/fixtures/{fixture_id}/stats", family=args.family, period=0)["data"]
    markets = [m for f in stats for p in f["periods"] for m in p["markets"]]
    found = main_line(markets)
    if not found:
        sys.exit(f"No {args.family} total market with Over and Under prices for this fixture.")
    line, over, under = found

    points = history(over["id"])
    print(f"{fixture['home']} v {fixture['away']}, kick-off {fixture['startsAt'][:16].replace('T', ' ')} UTC")
    print(f"{args.family} total, main line {line}: Over {over['price']} / Under {under['price']} now\n")
    print(f"{'changed at (UTC)':<20}{'Over':>8}{'move':>8}")
    previous = None
    for p in points:
        if p["price"] is None:
            print(f"{p['ts'][:19].replace('T', ' '):<20}{'closed':>8}")
            continue
        move = "" if previous is None else f"{p['price'] - previous:+.2f}"
        print(f"{p['ts'][:19].replace('T', ' '):<20}{p['price']:>8.2f}{move:>8}")
        previous = p["price"]
    priced = [p for p in points if p["price"] is not None]
    if len(priced) > 1:
        print(f"\nopened {priced[0]['price']:.2f}, now {priced[-1]['price']:.2f} ({priced[-1]['price'] - priced[0]['price']:+.2f}) over {len(priced)} changes")

    if args.plot and priced:
        try:
            import matplotlib.pyplot as plt
            from datetime import datetime
        except ImportError:
            sys.exit("--plot needs matplotlib: pip install matplotlib")
        times = [datetime.fromisoformat(p["ts"].replace("Z", "+00:00")) for p in priced]
        plt.step(times, [p["price"] for p in priced], where="post")
        plt.title(f"{fixture['home']} v {fixture['away']}: {args.family} Over {line}")
        plt.ylabel("decimal price")
        plt.tight_layout()
        plt.show()


if __name__ == "__main__":
    main()
