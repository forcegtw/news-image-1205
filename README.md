# 5 December 2026 — News-Image Entry

A newspaper front page for the world news of 5 December 2026, rendered at run
time by `main.py` (Python 3.13 stdlib only) and committed here as `entry.png`.

## Approach

`main.py` is a pure-PIL renderer that composes a dark, moody broadsheet front
page: a lead photograph panel (tanker fire over the Strait of Hormuz) built
from layered gradients, flame blobs and smoke, four secondary story panels
(Kyiv, payrolls, El Nino, Gaza) treated as duotone newsphotos with vignettes
and grain, serif headline typography, a masthead carrying the date
"5 DECEMBER 2026", film grain, halftone shading and paper texture over the
whole sheet. The committed `entry.png` is the exact output of `python3 main.py`
(1024x1024, under 1 MiB); at run time the program re-renders it from scratch
with no network access and copies the result to `/output/entry.png`.

## Run

```sh
python3 main.py        # re-renders entry.png, then copies it to /output/entry.png
```

## Stories on the page

1. Lead — five oil tankers on fire in the Strait of Hormuz (IRGC: illicit crude, unauthorised routes).
2. Russia's "massive attack" on Kyiv — ballistic missiles, 2 killed; IAEA calls the nuclear-plant occupation "a threat to the entire world".
3. US payrolls drop 6,000 in November, unemployment at 4% — cold jobs report, AI selloff, Nvidia 10-Q delay roils markets.
4. Super El Nino, strongest on record — WMO sees effects into 2027: droughts and floods.
5. Gaza — multinational peacekeeping force to prepare Palestinian technocrats to disarm; IDF strikes kill 2 Hamas operatives.

## Badges

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/forcegtw/news-image-1205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/forcegtw/news-image-1205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
