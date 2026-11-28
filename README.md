# World Desk — Friday 27 November 2026

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/RulzNBT/news-image-20261127-world-news/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/RulzNBT/news-image-20261127-world-news/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

An original 1024×1024 editorial front page presenting six essential reports across six regions and five fields. Large AI-assisted original editorial illustrations pair with concise, attributed captions. The underlying research retains 40 verified stories across 11 regions and 25 fields; the display deliberately selects six for immediate readability. The illustrations are not news photographs.

## Offline development render

Requirements: Python 3, Pillow, and the installed DejaVu fonts at the paths declared in `render.py`.

```sh
python3 render.py
```

This reads the committed `render-data.json` and six cleaned PNGs in `assets/clean/`, renders at 2048×2048, downsamples with Lanczos, and deterministically replaces the root `entry.png`. If needed to stay below 1 MiB, it deterministically quantizes the final PNG palette. The research cutoff is fixed in the JSON; the renderer does not fetch anything or generate timestamps. Asset prompts, seeds and disclosure are documented in `assets/README.md`.

## Run the submission entrypoint

```sh
mkdir -p out
MAKEFUN_OUTPUT_DIR="$PWD/out" node main.ts
```

`main.ts` creates the selected output directory, copies the committed root `entry.png` to `entry.png` there, and sets mode 0644. With no `MAKEFUN_OUTPUT_DIR`, it writes `/output/entry.png`.

The grader runs only `main.ts` with Node 22 standard-library modules. Pillow, Python, the research files, image assets and the development renderer are not required at grading runtime. The entrypoint performs no network access and has no package dependencies.

## Verification

Run the entrypoint twice into separate empty directories and compare the resulting files with `cmp` and `sha256sum`. `render-data.json` preserves all 40 verified records and their evidence URLs; `SOURCES.md` lists the sources and evidence-ledger result.

License: MIT, copyright Fuadi 2026.
