#!/usr/bin/env python3
"""
find_v4.py — Find OPEN Tesla Supercharger sites with V4 stalls, ranked by
distance from a given origin coordinate.

Data source: supercharge.info live REST endpoint
  https://supercharge.info/service/supercharge/allSites
This is community-maintained, crowd-sourced data, not a Tesla-authoritative feed.

A site qualifies as "V4" when its `stalls` object contains a V4 count >= min_v4.

Dependencies: Python standard library only (urllib, json, math, re, argparse).
No packages are installed at runtime, so this runs in any container.

Origin is supplied as coordinates. Two formats are accepted and auto-detected:
  - Hemisphere notation: "37.33166° N, 122.03014° W"  (also N/S/E/W, ° optional)
  - Signed decimals:     "37.33166, -122.03014"
Pass via --coords "<string>", or pass --lat/--lon directly.
"""

import argparse
import json
import math
import re
import sys
import urllib.parse
import urllib.request

ALLSITES_URL = "https://supercharge.info/service/supercharge/allSites"


def apple_maps_native_url(lat, lon, name):
    """Build a native-scheme Apple Maps URL that opens the Maps app on iOS.

    Format: maps://?ll=LAT,LON&q=LABEL
    The `maps://` scheme is the documented way to launch the native Maps app
    rather than the web map. `ll` centers on the coordinate; `q` labels the pin.
    Note: this scheme does NOT work in a desktop web browser; use the https
    fallback there. Whether a given in-app webview hands off `maps://` to the
    native app is controlled by that webview, not by this URL.
    """
    qs = urllib.parse.urlencode({"ll": f"{lat},{lon}", "q": name})
    return f"maps://?{qs}"


def apple_maps_web_url(lat, lon, name):
    """Build an Apple Maps 'unified' place URL (iOS 18.4+), https fallback.

    Format: https://maps.apple.com/place?coordinate=LAT,LON&name=LABEL
    Works in any browser; verified to resolve (HTTP 200) against Apple's servers.
    In an in-app webview this may render the web map rather than handing off to
    the native Maps app, which is why the native `maps://` link is primary.
    """
    base = "https://maps.apple.com/place"
    qs = urllib.parse.urlencode({"coordinate": f"{lat},{lon}", "name": name})
    return f"{base}?{qs}"


class CoordError(ValueError):
    pass


def parse_coords(text):
    """Auto-detect and parse a coordinate string into (lat, lon) decimals.

    Returns a tuple of floats. Raises CoordError on anything unparseable.
    """
    if text is None:
        raise CoordError("no coordinate string provided")
    s = text.strip()

    # Format A: hemisphere notation, e.g. "37.33166° N, 122.03014° W".
    # Degree symbol optional; separator may be comma and/or whitespace.
    hemi = re.findall(r'(\d+(?:\.\d+)?)\s*°?\s*([NSEWnsew])', s)
    if len(hemi) == 2:
        lat = lon = None
        for value, hemi_char in hemi:
            v = float(value)
            h = hemi_char.upper()
            if h in ('N', 'S'):
                lat = v if h == 'N' else -v
            else:  # E or W
                lon = v if h == 'E' else -v
        if lat is None or lon is None:
            raise CoordError(
                "hemisphere format needs one of N/S and one of E/W: %r" % text)
        return _validate(lat, lon, text)

    # Format B: signed decimals, e.g. "37.33166, -122.03014" or "37.3 -122.0".
    dec = re.findall(r'[-+]?\d+(?:\.\d+)?', s)
    if len(dec) == 2 and not re.search(r'[NSEWnsew]', s):
        return _validate(float(dec[0]), float(dec[1]), text)

    raise CoordError(
        "could not parse coordinates from %r; expected "
        "'37.33166° N, 122.03014° W' or '37.33166, -122.03014'" % text)


def _validate(lat, lon, original):
    if not (-90.0 <= lat <= 90.0):
        raise CoordError("latitude %s out of range (-90..90) from %r" % (lat, original))
    if not (-180.0 <= lon <= 180.0):
        raise CoordError("longitude %s out of range (-180..180) from %r" % (lon, original))
    return lat, lon


def haversine_miles(lat1, lon1, lat2, lon2):
    """Great-circle distance in miles. Not driving distance."""
    r = 3958.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlam / 2) ** 2
    return r * 2 * math.asin(math.sqrt(a))


def fetch_sites(url=ALLSITES_URL, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": "ev-v4-locations-skill/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def find_v4(sites, ref_lat, ref_lon, status="OPEN", min_v4=1,
            radius_miles=None, limit=10):
    matches = []
    for s in sites:
        if status is not None and s.get("status") != status:
            continue
        v4count = (s.get("stalls") or {}).get("v4")
        if not v4count or v4count < min_v4:
            continue
        gps = s.get("gps") or {}
        lat, lon = gps.get("latitude"), gps.get("longitude")
        if lat is None or lon is None:
            continue
        dist = haversine_miles(ref_lat, ref_lon, lat, lon)
        if radius_miles is not None and dist > radius_miles:
            continue
        addr = s.get("address") or {}
        name = s.get("name")
        matches.append({
            "name": name,
            "status": s.get("status"),
            "v4_stalls": v4count,
            "power_kw": s.get("powerKilowatt"),
            "stall_count": s.get("stallCount"),
            "city": addr.get("city"),
            "state": addr.get("state"),
            "latitude": lat,
            "longitude": lon,
            "distance_miles": round(dist, 1),
            "map_url": apple_maps_native_url(lat, lon, name),
            "map_url_web": apple_maps_web_url(lat, lon, name),
        })
    matches.sort(key=lambda m: m["distance_miles"])
    return matches[:limit]


def print_table(rows, ref_label):
    if not rows:
        print(f"No OPEN V4 sites found near {ref_label} within the given constraints.")
        return
    print(f"OPEN V4 supercharger sites nearest {ref_label}:\n")
    print(f"| Dist (mi) | V4 | kW | Location | |")
    print(f"|---:|---:|---:|---|---|")
    for r in rows:
        primary = f"[{r['name']}]({r['map_url']})"
        fallback = f"[web]({r['map_url_web']})"
        print(f"| {r['distance_miles']:.1f} | {r['v4_stalls']} | "
              f"{r['power_kw'] or ''} | {primary} | {fallback} |")
    print("\nTap the site name to open in the Maps app. "
          "If that does not open the app, use the web link.")


def main():
    p = argparse.ArgumentParser(
        description="Find OPEN V4 superchargers ranked by distance from an origin coordinate.")
    p.add_argument("--coords", type=str, default=None,
                   help="Origin coordinates, e.g. \"37.33166° N, 122.03014° W\" "
                        "or \"37.33166, -122.03014\". Format is auto-detected.")
    p.add_argument("--lat", type=float, default=None, help="Origin latitude (alternative to --coords).")
    p.add_argument("--lon", type=float, default=None, help="Origin longitude (alternative to --coords).")
    p.add_argument("--label", type=str, default=None,
                   help="Human-readable origin label for output. Defaults to the coordinates.")
    p.add_argument("--limit", type=int, default=10,
                   help="Max number of sites to return (default 10).")
    p.add_argument("--radius-miles", type=float, default=None,
                   help="Optional cap; omit to return nearest sites regardless of distance.")
    p.add_argument("--min-v4", type=int, default=1,
                   help="Minimum V4 stall count to qualify (default 1).")
    p.add_argument("--status", type=str, default="OPEN",
                   help="Site status filter (default OPEN).")
    p.add_argument("--json", action="store_true",
                   help="Emit JSON instead of a table.")
    args = p.parse_args()

    if args.coords is not None:
        try:
            lat, lon = parse_coords(args.coords)
        except CoordError as e:
            print(f"ERROR: {e}", file=sys.stderr)
            sys.exit(2)
    elif args.lat is not None and args.lon is not None:
        lat, lon = args.lat, args.lon
    else:
        print("ERROR: provide --coords \"<string>\" or both --lat and --lon.", file=sys.stderr)
        sys.exit(2)

    label = args.label or f"{lat:.5f}, {lon:.5f}"

    try:
        sites = fetch_sites()
    except Exception as e:
        print(f"ERROR: could not fetch supercharge.info data: {e}", file=sys.stderr)
        sys.exit(1)

    rows = find_v4(sites, lat, lon, status=args.status,
                   min_v4=args.min_v4, radius_miles=args.radius_miles,
                   limit=args.limit)

    if args.json:
        print(json.dumps({
            "origin": {"label": label, "latitude": lat, "longitude": lon},
            "filters": {"status": args.status, "min_v4": args.min_v4,
                        "radius_miles": args.radius_miles, "limit": args.limit},
            "results": rows,
        }, indent=2))
    else:
        print_table(rows, label)


if __name__ == "__main__":
    main()
