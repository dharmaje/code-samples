---
name: ev-v4-locations
description: Find OPEN Tesla Supercharger sites that have V4 stalls near a given coordinate, ranked by distance. Use when asked to locate, list, or find nearby V4 superchargers or V4 charging stations.
dependencies: python>=3.8
---

# EV V4 Supercharger Locations

## Overview

This skill finds OPEN Tesla Supercharger sites that have V4 stalls near a
coordinate the user provides, returned ranked by distance. It queries the live
supercharge.info `allSites` REST endpoint, filters for sites whose status is
OPEN and whose `stalls` object reports a V4 count at or above a minimum,
computes great-circle distance from the origin, and returns the nearest matches.

The data is community-maintained and crowd-sourced (supercharge.info), not a
Tesla-authoritative feed. State this caveat when presenting results.

## Parameters

Required:
- **coords** — Origin coordinates supplied by the user. Two formats are
  accepted and auto-detected by the script:
  - Hemisphere notation, e.g. `37.33166° N, 122.03014° W` (degree symbol
    optional; N/S/E/W). W and S map to negative values.
  - Signed decimals, e.g. `37.33166, -122.03014`.

Optional:
- **limit** — Maximum number of sites to return. Defaults to 10 if not provided.
- **radius_miles** — Distance cap in miles. When omitted, the nearest `limit`
  sites are returned regardless of distance.

Always-set defaults (do not require the user to provide these):
- **status** — Always defaults to `OPEN`.
- **min_v4** — Always set; defaults to `1` (any site with at least one V4 stall).

## Invocation behavior

1. **If the user invokes the skill with no parameters at all**, do not guess.
   Respond with the usage summary below, then wait for input:

   > This skill finds OPEN V4 superchargers near a coordinate.
   > Required: `coords` (e.g. `37.33166° N, 122.03014° W` or `37.33166, -122.03014`).
   > Optional: `limit` (default 10), `radius_miles` (no default; omit for no cap).
   > Always applied: `status = OPEN`, `min_v4 = 1`.
   > What coordinates should I search near?

2. **If coordinates are present** (provided now, or already stated earlier in
   the conversation), proceed to execution.

3. **If the user gives a place name instead of coordinates**, ask for
   coordinates in one of the accepted formats. Do not geocode the place name
   and do not guess coordinates. This skill cannot read device GPS, because
   skills run server-side with no access to the device location sensor.

## Running the skill

Pass the user's coordinate string straight through; the script auto-detects the
format and parses it:

```
python3 find_v4.py --coords "<user coordinate string>" [--label "<optional label>"] [--limit N] [--radius-miles M] [--json]
```

- Pass `--limit` only if the user specified one; otherwise the script defaults
  to 10.
- Pass `--radius-miles` only if the user specified a cap.
- `--status` defaults to OPEN and `--min-v4` defaults to 1 inside the script, so
  they need not be passed unless the user overrides them.
- `--label` is cosmetic for the output header; if omitted the script labels the
  origin with the parsed decimal coordinates.
- Use `--json` if the user wants structured output; otherwise the script prints
  a ranked table.

If the coordinate string cannot be parsed, the script exits with a clear error;
relay it and ask the user to re-enter coordinates in an accepted format.

## Presenting results

- Show the ranked table. The script renders two links per row: the site name is
  a native `maps://` link that opens the Apple Maps app on iOS, and a short
  `web` link is the `https://maps.apple.com` fallback that works in any browser.
  Preserve both links verbatim so they stay tappable in the Claude app.
- The native `maps://` link opens the Maps app only if the surrounding webview
  hands off custom schemes; if a tap does nothing, the user taps the web link.
  The web link will open the web map rather than the app.
- Note that distances are great-circle (straight-line) from the supplied
  coordinate, not driving distance.
- Note that the V4 designation and site data come from crowd-sourced
  supercharge.info data.
- If no sites match (for example a tight `radius_miles`), say so plainly and
  suggest widening the radius.

## Example

User: "Find V4 superchargers near 37.33166° N, 122.03014° W, limit 5"

Claude runs:

```
python3 find_v4.py --coords "37.33166° N, 122.03014° W" --limit 5
```

Then presents the resulting table with the two caveats above.
