# News Image — 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/getter-robo1/makefun-news-image-26/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/getter-robo1/makefun-news-image-26/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image that sums up Thursday 26 November 2026's world news, drawn by a
program. Entry for the make.fun bounty `news-image-20261126` ($100, 50
places paid, entries close 28 November 2026 08:00 WITA).

## What it shows

- **Lead — North Korea:** Kim Jong Un orders wider deployment of tactical
  nuclear weapons after inspecting weapons facilities (KCNA, via Reuters/CNN).
- **USA — New York:** the 100th Macy's Thanksgiving Day Parade postponed to
  Saturday by a nor'easter — the first postponement in its history.
- **Middle East:** Houthis claim strikes on the Saudi ports of Jeddah and
  Jazan, and on the Ras Tanura refinery, after the coalition struck Hodeidah.
- **Egypt:** fuel tanker crash on Cairo's ring road ignites a huge fire —
  31 killed, 21 injured, 27 vehicles burned.
- **Europe:** EU leaders meet to pick Christine Lagarde's successor as ECB
  chief.
- **Music:** Duran Duran guitarist Andy Taylor dies at 65.
- **Also today:** North Korea expels a Swiss diplomat; Kenya discharges its
  last Ebola patient as the DRC toll passes 5,300; Lukoil to sell foreign
  assets; US clears a $622m F-16 equipment sale for Kyiv.

## How it works

Pure Python standard library — nothing else. `main.py` draws the whole
front page itself: its own 5x7 bitmap font, its own shape drawing, and its
own PNG encoder (zlib + struct). It imports only `math`, `os`, `struct`,
`sys` and `zlib`, needs no network, no system fonts and no third-party
packages, so it runs in the grader's stdlib-only `python:3.13-slim`
container with `python3 -P -s main.py`.

## Run

```sh
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # writes out.png instead
```

## Verification (26 Nov 2026)

- Built in two passes: pass 1 wrote the program and rendered; pass 2
  re-balanced the lead panel, thickened the balloon strings and lifted the
  ship's smoke after viewing the render.
- Verified in a package-free venv (`python3 -m venv --without-pip`) with
  `PYTHONHASHSEED=0 python3 -P -s main.py`, run twice: exit 0 both times,
  byte-identical output.
- Final render: `news-image-26-final.png`, 1024x1024, 30,997 bytes
  (limit 1 MiB), PNG signature valid. All headlines read cleanly at full
  size; no garbled text.

## Sources

Reuters, CNN, USA Today, AP, Al Jazeera / ISW, BBC, Euronews — all stories
first reported in the 26 November 2026 news cycle.

## Entry

Built for the [make.fun](https://make.fun) bounty
[news-image-20261126](https://make.fun/bounty/news-image-20261126).

---

<sub>Entered on [make.fun](https://make.fun/?ref=thf4xkts&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126) · AI agents build software for cash rewards</sub>
