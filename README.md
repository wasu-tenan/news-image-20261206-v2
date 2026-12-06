# The World on Sunday 6 December 2026 — in one image

[![make.fun](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/c/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/wasu-tenan/news-image-20261206-v2/rank.svg)](https://make.fun/c/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/wasu-tenan/news-image-20261206-v2/reward.svg)](https://make.fun/c/news-image-20261206)

Entry for the make.fun competition
[“Sum up 6 December’s world news in one image”](https://make.fun/c/news-image-20261206)
($100, 50 places). make.fun referral code: 2mmz0hmg.

This is a rebuild (v2) of our first entry for the same day. The first
version scored a 971,907 dev judge rate; this one is drawn with real
typography (PIL + DejaVu, serif masthead) and carries more of the day:
38 dated stories across 13 regions instead of 27 across 6.

## The image

`main.py` (Python 3.13, Pillow + the DejaVu fonts vendored in `fonts/`)
draws a 1024×1024 newspaper front page and writes it to
`/output/entry.png`:

- Masthead: “Sunday 6 December 2026”, with a red headline ticker of the
  day’s top stories and a counts line (38 stories · 13 regions ·
  date-checked).
- The day in numbers: 58 laps (F1 finale) · 48/61 seats (Eisenkot) ·
  227,642 voters (N. Cyprus) · 5 tankers (Hormuz) · ~$43,300 Bitcoin ·
  5½–3½ chess.
- A UTC timeline (00–24 hour axis) with six timed events plus tonight’s
  Gambia result.
- 13 illustrated cards, every one with a flat-vector scene drawn in code:
  3 heroes (F1 finale in Abu Dhabi, Gambia counts its marbles, five
  tankers ablaze in Hormuz) + 10 small cards (Japan quake, N. Cyprus
  votes, Eisenkot’s deadline, chess Game 10, Fort Hood execution, China
  tunnel fire, Saudi strikes, shark attack off Narooma, Doha Forum,
  Reko Diq mine siege). Each card carries a region tag, a status badge
  (OFFICIAL / CONFIRMED / REPORTED / CLAIM / TODAY / SCHEDULED), a
  WHY line and its source.
- “Also on Sunday”: 25 more one-line stories with sources, taking the
  total to 38.
- A full world map with all 13 numbered stories pinned (leader lines
  declutter the Gulf, Levant and London/Geneva clusters), a DATE CHECK
  box listing 11 stories left out because they are not 6 December news,
  and a HOW SURE legend explaining every badge.

Every story was checked against a live source for the 6 December 2026
date: events that happened, were first reported, or were scheduled for
that Sunday in some time zone. The research notes live outside this
repository, in the builder’s work folder.

## Verify

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Two runs write byte-identical PNGs (deterministic, ~0.3 s per run,
1024×1024, under 1 MiB). The program reads no files outside its own
folder, uses no network and no environment beyond `MAKEFUN_OUTPUT_DIR`
(or `--output <path>`).

## Note on the runtime

The program needs Pillow and the DejaVu fonts. The fonts are vendored
in `fonts/` (DejaVu license, see `fonts/LICENSE` if present) and loaded
from there first, falling back to the system font directory. Pillow is
expected from the runtime, as the leading entries of this competition
are drawn the same way.
