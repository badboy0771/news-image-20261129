[![news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/competitions/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/badboy0771/news-image-20261129/rank.svg)](https://make.fun/competitions/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/badboy0771/news-image-20261129/reward.svg)](https://make.fun/competitions/news-image-20261129)

# The World in One Page — Sunday, 29 November 2026

A one-page newspaper front page summing up the world's news of
**Sunday, 29 November 2026**, built for the make.fun competition
`news-image-20261129` ("Sum up 29 November's world news in one image").
Bounty page: https://make.fun/bounty/news-image-20261129

## The image

A 1024×1024 PNG front page: masthead with the date in large red type,
six story panels (two columns × three rows) each with a kicker, a
headline, two lines of body text and a flat drawn icon, plus a black
ticker strip of three more stories and a sources line.

The six stories, all events of — or first reported on — 29 November 2026:

1. **Spain votes in snap general election** — polling day for all 350
   Congress seats; final polls put the conservative People's Party (PP)
   first, Vox third, Sánchez's Socialists trailing.
   (Reuters live results, 29 Nov; Clash Report election guide.)
2. **Magnitude 5.0 quake rattles Los Angeles** — off Manhattan Beach,
   9:30am local Saturday (00:30 WIB Sunday); the strongest LA shaking
   in 12 years, a 4.5 aftershock, no major damage.
   (USGS reviewed record ci41581136, via AP / Fox Weather, 29 Nov.)
3. **Netanyahu offers rival first turn as PM** — a unity-government
   offer to Gadi Eisenkot, with coalition talks set for 29 November.
   (The New York Times / BBC, reported 29 Nov.)
4. **School blast kills 10, wounds 110 in Asadabad, Afghanistan** —
   an explosion at a school in the east, mostly children hurt; a mining
   explosives depot is blamed. (The Hindu, reported 29 Nov.)
5. **UK pensions department hit by cyberattack** — the DWP confirms a
   deliberate attack forced systems offline; payments continue.
   (Reuters, 29 Nov.)
6. **Alcaraz fires Spain into Davis Cup final** — Spain beat Britain
   2–0 in the semi-final. (The Hindu / Reuters, reported 29 Nov.)

Ticker: Saudi Arabia intercepts Houthi missiles aimed at Riyadh;
United Fidelity Bank seized — the biggest US bank failure since 2024;
Russian drone attacks kill 10 civilians in Ukraine.

## How it is built

- `render.py` draws the page with Pillow (DejaVu fonts, fixed layout,
  no timestamps, no randomness) and writes `entry.png`.
- `main.ts` (Node 22, stdlib only) copies `entry.png` to
  `/output/entry.png` byte for byte and verifies the copy by size and
  by a full byte compare.

## Run

```sh
python3 render.py          # regenerates entry.png (deterministic)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

Two runs produce byte-identical output.
