# ev-v4-locations — Claude.ai custom skill

Finds **OPEN** Tesla Supercharger sites that have **V4** stalls near a coordinate
you provide, ranked by great-circle (straight-line) distance. Data comes from the
live, crowd-sourced [supercharge.info](https://supercharge.info) `allSites`
endpoint — it is community-maintained, not a Tesla-authoritative feed.

## Adding the skill to claude.ai

The skill is packaged as `ev-v4-locations.zip` (a zip with `SKILL.md` at its
root). To install or update a custom skill on claude.ai:

1. **Package the skill.** Zip the `ev-v4-locations/` folder so that `SKILL.md`
   sits at the root of the archive. The provided `ev-v4-locations.zip` is already
   built; re-zip only if you edit `SKILL.md` or `find_v4.py`.
2. **Open claude.ai** in your browser and sign in.
3. Go to **Settings → Capabilities** (where custom Skills are managed).
4. In the **Skills** section, choose **Upload skill**.
5. **Select `ev-v4-locations.zip`** and confirm the upload.
6. **Enable** the skill once it appears in the list.
7. **Invoke it** in any conversation — e.g. `/ev-v4-locations` followed by your
   coordinates, or just ask Claude to "find V4 superchargers near …".

To update later, re-zip the edited files and repeat steps 3–6; uploading the same
skill name replaces the previous version.

## How it works

When invoked, the skill runs `find_v4.py`, which:

1. Parses your origin coordinate (two formats auto-detected — see below).
2. Fetches all sites from the supercharge.info `allSites` REST endpoint.
3. Filters to sites whose status is `OPEN` and whose `stalls` report a V4 count
   at or above the minimum.
4. Computes great-circle distance from your origin and returns the nearest
   matches as a ranked table (or JSON).

Each result row renders two Apple Maps links: a native `maps://` link (opens the
Maps app on iOS) and an `https://maps.apple.com` fallback that works in any
browser.

### Parameters (matches the skill's own help output)

```
usage: find_v4.py [-h] [--coords COORDS] [--lat LAT] [--lon LON]
                  [--label LABEL] [--limit LIMIT]
                  [--radius-miles RADIUS_MILES] [--min-v4 MIN_V4]
                  [--status STATUS] [--json]

Find OPEN V4 superchargers ranked by distance from an origin coordinate.

  -h, --help            show this help message and exit
  --coords COORDS       Origin coordinates, e.g. "37.33166° N, 122.03014° W"
                        or "37.33166, -122.03014". Format is auto-detected.
  --lat LAT             Origin latitude (alternative to --coords).
  --lon LON             Origin longitude (alternative to --coords).
  --label LABEL         Human-readable origin label for output. Defaults to
                        the coordinates.
  --limit LIMIT         Max number of sites to return (default 10).
  --radius-miles RADIUS_MILES
                        Optional cap; omit to return nearest sites regardless
                        of distance.
  --min-v4 MIN_V4       Minimum V4 stall count to qualify (default 1).
  --status STATUS       Site status filter (default OPEN).
  --json                Emit JSON instead of a table.
```

**Coordinate formats** (auto-detected):
- Hemisphere notation — `37.33166° N, 122.03014° W` (degree symbol optional;
  N/S/E/W, where W and S map to negative values).
- Signed decimals — `37.33166, -122.03014`.

**Defaults:** `--status OPEN`, `--min-v4 1`, `--limit 10`, no radius cap. The
skill cannot read your device GPS — it runs server-side — so you must supply
coordinates rather than a place name.

### Try it directly

```
python3 ev-v4-locations/find_v4.py --coords "37.33166° N, 122.03014° W" --limit 5
```

Add `--json` for structured output instead of the table.

## Tip for iPhone users — getting your coordinates

The skill needs a coordinate, not a place name. To grab one from the Apple Maps
app on iPhone:

1. In **Maps**, find your **current location** (tap the location arrow) or the
   **target** place you want to search near.
2. **Tap the location** (the blue dot for your current location, or drop/tap a
   pin on the target) to reveal its info card.
3. Swipe up on the card to see details, then **long-press the GPS coordinates**
   shown there until the **Copy** action appears, and copy them.
4. In Claude, type the skill name (e.g. `/ev-v4-locations`) and then **paste the
   copied coordinates** after it.

The pasted coordinates are in signed-decimal form, which the skill auto-detects.
