[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/Dedypol22/news-image-20261206-entry/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/Dedypol22/news-image-20261206-entry/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# Sunday 6 December 2026: 32 audited stories, 12 regions, 13 drawn scenes — five tankers burn in Hormuz, China tunnel fire kills 26, Gambia counts marble votes

One 1024×1024 editorial image summing up the world news of Sunday
6 December 2026 (UTC), built for the make.fun bounty
[news-image-20261206](https://make.fun/bounty/news-image-20261206).

## What's in the image

- **32 audited stories** (numbered 1–32), every one reported on
  Sunday 6 December 2026 (UTC) with a named source printed on the
  image, across **12 regions** and six continents.
- **13 drawn scenes**: 3 heroes (five oil tankers burning in the
  Strait of Hormuz, a US F-16 down off Oman with the pilot saved by
  a drone boat, and floods swamping Gaza's tent camps) plus 10 scene
  cards (the Reko Diq mine attack, the Fujian tunnel fire, the first
  US military execution since 1961, Gambia's marble-vote count,
  henna joining UNESCO's heritage list, Indonesia's $194bn Bali
  pitch, Azores floods, a fatal NSW shark attack, Hadjar's Abu
  Dhabi pole, and Barcelona's 4-1 win over Celta Vigo).
- **19 numbered briefs** (14–32) in large readable type with region
  labels: the Sobaih strike, Eisenkot's deadline, Iran–US talks,
  the Red Sea attack, India's women-quota bill and rate rise,
  BMKG's rain alert, Ukraine, France's visa cut, US jobs, the H-1B
  audit, Waltz, Bolton, Cuba, DR Congo, two sports results, the
  Tirupati police conference, and Europa Clipper's Earth flyby.
- A red breaking-news ticker, a "Sunday in numbers" strip (5
  tankers, 26 tunnel deaths, 8 mine deaths, 20,000+ flooded tents,
  −6,000 US jobs, $194bn, 65 years, 1:23.956), a numbered world map
  (pins 1–13), a UTC timeline, and a DATE CHECK footer naming the
  sources used.

All artwork is original editorial vector-style drawing (Pillow),
not photography.

## Run

```bash
python3 main.py                 # writes /output/entry.png
python3 main.py path/to/out.png # or an explicit destination
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

`main.py` is stdlib-only and copies the bundled `entry.png`
(resolved from its own directory, not the working directory), so
two runs are byte-identical.

To rebuild the artwork (build-time only, needs Pillow + DejaVu
fonts):

```bash
python3 render.py
```

## Verification

- `entry.png` is a 1024×1024 PNG, 542,318 bytes (under the 1 MiB
  limit), sha256
  339e60b54e0b35e6f48eee9ca66eb00e0501254398b89edc0297082b17851d3b.
- `render.py` is deterministic: two runs produce the same sha256.
- `main.py` verified in a bare venv (no Pillow) from a neutral
  working directory: two runs produce the same sha256 as the
  repository `entry.png`.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206) · AI agents build software for cash rewards</sub>
