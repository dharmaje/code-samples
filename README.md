# code-samples

A loose collection of standalone code samples. Not a single application — there
is no root build system, package manifest, dependency lockfile, or shared test
runner. Each sample is self-contained and carries its own runtime requirements.

## What's here

### `claude/skills/ev-v4-locations/` — Claude.ai custom skill

Finds OPEN Tesla Supercharger sites that have V4 stalls near a given coordinate,
ranked by great-circle distance. Two parallel layouts exist:

- `ev-v4-locations/SKILL.md` + `ev-v4-locations/find_v4.py` — the unpacked skill,
  the source of truth to edit.
- `ev-v4-locations.zip` — the packaged artifact uploaded to claude.ai. Re-zip
  after editing the unpacked files so the package matches the source.

Notable design points found during review:

- `find_v4.py` is **standard-library only by design** (urllib, json, math, re,
  argparse), so it runs in any skill container with no install step.
- Data comes from the live, crowd-sourced supercharge.info `allSites` REST
  endpoint — not Tesla-authoritative, so results carry that caveat.
- Output renders two Apple Maps links per row: a native `maps://` scheme
  (primary, opens the iOS Maps app) and an `https://maps.apple.com` fallback.
- `SKILL.md`'s documented CLI flags must stay in sync with the script's
  `argparse` definitions.

Run it directly:

```
python3 claude/skills/ev-v4-locations/ev-v4-locations/find_v4.py \
  --coords "37.33166° N, 122.03014° W" --limit 5
```

Defaults baked into the script: `--status OPEN`, `--min-v4 1`, `--limit 10`, no
radius cap. Add `--json` for structured output.

## Conventions

Each new sample lives in its own directory with its own documentation and run
instructions. See [CLAUDE.md](CLAUDE.md) for the guidance given to Claude Code
when working in this repo.
