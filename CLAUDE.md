# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

`code-samples` is a loose collection of standalone code samples — not a single
application. There is no root build system, package manifest, dependency lockfile,
or test runner. Each sample is self-contained and carries its own runtime
requirements. Don't assume shared tooling across samples; read each sample's own
docs first.

## Current contents

### `claude/skills/ev-v4-locations/` — a Claude.ai custom skill

A packaged skill that finds OPEN Tesla Supercharger sites with V4 stalls near a
coordinate, ranked by great-circle distance. Two parallel layouts exist:

- `ev-v4-locations/SKILL.md` + `ev-v4-locations/find_v4.py` — the unpacked skill
  (the source of truth to edit).
- `ev-v4-locations.zip` — the packaged artifact uploaded to claude.ai. After
  editing the unpacked files, re-zip so the package matches the source.

Architecture notes for the skill:

- `SKILL.md` frontmatter (`name`, `description`, `dependencies`) drives when the
  skill triggers and what Claude is told about invocation behavior. The prose
  body is instructions to *Claude* (when to ask for coords, caveats to surface),
  not to the script. Keep the two in sync: the CLI flags documented in `SKILL.md`
  must match `find_v4.py`'s `argparse` definitions.
- `find_v4.py` is **standard-library only by design** (urllib, json, math, re,
  argparse) so it runs in any skill container with no install step. Preserve this
  constraint — do not add third-party dependencies.
- Data comes from the live, crowd-sourced supercharge.info `allSites` REST
  endpoint. It is not Tesla-authoritative; results must carry that caveat.
- Output renders two Apple Maps links per row: a native `maps://` scheme
  (primary, opens the iOS Maps app) and an `https://maps.apple.com` fallback.
  Both must be preserved verbatim in any output reformatting.

Run the script directly to test:

```
python3 claude/skills/ev-v4-locations/ev-v4-locations/find_v4.py \
  --coords "37.33166° N, 122.03014° W" --limit 5
```

Add `--json` for structured output. Defaults baked into the script: `--status
OPEN`, `--min-v4 1`, `--limit 10`, no radius cap.

## Adding new samples

Each new sample should be self-contained in its own directory with its own
documentation and run instructions. When adding one, update this file with a
short architecture note like the one above rather than relying on the directory
structure to be self-explanatory.
