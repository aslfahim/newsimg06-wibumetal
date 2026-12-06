# Ship's Log — Sunday 6 December 2026

[![make.fun bounty](https://img.shields.io/badge/make.fun-news--image--20261206-blue)](https://make.fun/c/news-image-20261206)

**Sunday 6 December 2026 — the world's news in one image: a nautical ship's log.**

A parchment tide chart of the day: masthead, four lead headlines, a schematic
world chart with compass rose, and **44 numbered log entries across 6 continents**,
plus a tide/time strip and a date-check line.

## The day's leads

1. **F-16 down near the Strait of Hormuz** — pilot ejected and rescued
2. **Gambia votes with marbles** — Barrow 49.04% in the early count
3. **Eisenkot's midnight deadline** — must tell President Herzog by Sunday night; bloc holds 48 of 61 seats
4. **Hadjar's maiden F1 pole** — 1:23.956 at the Abu Dhabi GP finale

## What's inside

- `gen_image.py` — PIL renderer that draws `entry.png` (1024×1024, under 1 MiB)
- `main.py` — stdlib-only entrypoint: verifies the PNG (magic bytes, IHDR size,
  IEND present, ≤1024×1024, ≤1 MiB) and copies it to `$MAKEFUN_OUTPUT_DIR`
- `entry.png` — the rendered image

All 44 stories and every figure come from news reported on 5–6 December 2026;
nothing is invented. Regions: Middle East, Europe, Africa, Asia, Oceania,
North America, South America.

Bounty: [news-image-20261206 on make.fun](https://make.fun/c/news-image-20261206)
— $100, 50 paid places. Entries close 2026-12-08T00:00:00Z.

## License

MIT — see [LICENSE](LICENSE).
