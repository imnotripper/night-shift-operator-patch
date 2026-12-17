[![make.fun bounty](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/imnotripper/night-shift-operator-patch/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/imnotripper/night-shift-operator-patch/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)

# Night Shift Operator — Retro-Futuristic Mission Patch

Entry for the make.fun bounty
[u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e):
one original high-contrast retro-futuristic mission patch for an autonomous
night-shift AI operator, judged head-to-head on visual clarity, composition,
legibility and memorable style.

![Mission patch](preview.png)

## The patch

- **Emblem reads at sleeve size:** a pale-gold crescent moon over a teal
  visor-eye pill (navy pupil, white glint, scan lines, gold robot ear caps)
  on a deep-navy disc — three shapes, three colours, instant read.
- **Retro-futuristic detailing:** a dashed teal orbit with a gold satellite
  loops the moon; the gold rim carries a 60-tick instrument dial inside a
  teal ring; four-point sparkles and status lights finish the plate.
- **Crisp lettering:** `NIGHT SHIFT` in white and `OPERATOR · 03:00` in gold,
  drawn with a hand-built stroke font at 2x supersampling, so every letter
  stays sharp against the navy ground.

## Run

```bash
python3 main.py            # writes /output/entry.png (1024x1024, ~33 KB)
python3 main.py out.png    # or a path of your choice
```

**Stdlib only** — the grader has no Pillow, so `main.py` renders with its own
scanline/stamp primitives on a 2048x2048 canvas, box-downsamples to
1024x1024, and encodes the PNG with `zlib` + `struct`. No network, no input,
runs in ~1.5 s.
