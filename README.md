# HS Basketball TV (Girls + Boys) — Office URL Guide

This repository powers the HS basketball TV boards. One URL per office shows both the **girls and
boys** teams for that office's schools. It replaces the separate `hsboysbb-tv-board` and
`hsgirlsbb-tv-board` boards.

## Quick start

- [Debug / Teams Builder](https://hyst16.github.io/hsbasketball-tv-board/debug.html): pick schools and preview `teams.json`.
- Office URL format:
  `https://hyst16.github.io/hsbasketball-tv-board/?office=<office-key>`
- Example:
  [Mead TV](https://hyst16.github.io/hsbasketball-tv-board/?office=mead-office)

## Office URL mappings and schools

The section below is generated from `teams.json` whenever it changes, and on each scheduled update.

<!-- offices-start -->
## Office URL mappings
Use the links to open each office directly:

- [mead-office](https://hyst16.github.io/hsbasketball-tv-board/?office=mead-office)
  - Wahoo
  - Bishop Neumann
  - Mead
  - Yutan

- [northbend-office](https://hyst16.github.io/hsbasketball-tv-board/?office=northbend-office)
  - North Bend Central
  - Arlington
  - Logan View-Scribner-Snyder
  - Schuyler

- [schuylerwest-office](https://hyst16.github.io/hsbasketball-tv-board/?office=schuylerwest-office)
  - Schuyler
  - Scotus Central Catholic
  - Howells-Dodge
  - Aquinas Catholic
  - Clarkson
  - Leigh

- [syracuse-office](https://hyst16.github.io/hsbasketball-tv-board/?office=syracuse-office)
  - Syracuse
  - Palmyra
  - Sterling
  - Elmwood-Murdock
  - Weeping Water
  - Nebraska City
  - Lourdes Central Catholic
  - Johnson County Central
  - Conestoga

- [tarnov-office](https://hyst16.github.io/hsbasketball-tv-board/?office=tarnov-office)
  - Columbus
  - Columbus Lakeview
  - Scotus Central Catholic
  - Humphrey-Lindsay
  - Archangels Catholic
  - Twin River

- [yanka-office](https://hyst16.github.io/hsbasketball-tv-board/?office=yanka-office)
  - Aquinas Catholic
  - David City
  - East Butler

<!-- offices-end -->

## Editing schools

1. Use the Debug / Teams Builder page to select schools and preview `teams.json`.
2. Copy the JSON, then use its **Edit on GitHub** link.
3. Paste the JSON and commit it to `main`. The TVs pick up the change within about 10 minutes, and the
   list above updates itself.

Notes:

- Add a **school** once; the board shows both its girls and boys teams.
- Matching ignores case and punctuation, so `Logan View/Scribner-Snyder` and
  `Logan View-Scribner-Snyder` both match.
- In the builder, **Girls + Boys** means both teams were found. **Girls only** / **Boys only** means
  NSAA lists only one team under that name (for example, a co-op used for one gender). **Missing**
  means no match: pick the right name from the Schools list.
- Schools appear on the TV in the order listed. Use the ↑ button in the builder to reorder them.
- To remove an office, select it in the builder, click **Delete office**, then copy and commit the JSON.

## What the board shows

Two schools per screen, rotating. Each school card has a **GIRLS** panel (outlined label) and a
**BOYS** panel (solid label). Each panel shows:

- That team's NSAA class. Girls and boys can be in different classes (e.g. Twin River: girls D1, boys C2).
- Season record.
- The last 3 results (W/L and score) and the next 4 games (Home/Away and tournament name).
- Tonight's games are highlighted.

The layout is a fixed 1920×1080 stage scaled to fit the screen, the same approach as the Husker
boards, so it looks the same on 720p, 1080p and 4K TVs and nothing falls off the edge.

### URL options

| Param     | Default | What it does |
|-----------|---------|--------------|
| `office`  | —       | Required. Which list from `teams.json` to show. |
| `rotate`  | `15`    | Seconds per page (2 schools per page). |
| `tvscale` | auto    | Force a scale (e.g. `0.67`) if a TV reports its screen size wrong. |
| `debug`   | off     | `debug=1` shows the detected screen size and scale in the corner. |

The page reloads its data and `teams.json` every 10 minutes on its own; no page refresh needed.

## Where the data comes from

`scraper/scrape_nsaa_basketball.py` downloads NSAA's CSV schedule export (the same source the
softball board uses) for classes A, B, C1, C2, D1 and D2:

```
https://secure.nsaahome.org/wildcards/schedules/export.php?sport=bbg&class=C1   (girls)
https://secure.nsaahome.org/wildcards/schedules/export.php?sport=bbb&class=C1   (boys)
```

and writes `data/basketball.json`.

> The old `nsaa-static.s3.amazonaws.com/calculate/showclassbbb*.html` pages stopped updating in
> December 2026, which is why the old boards froze.

The GitHub Action `.github/workflows/scrape_basketball.yml` runs three times a day (early morning,
midday, and ~10:45 PM Central for same-night scores), whenever `teams.json` changes, and by hand
from the Actions tab. If NSAA returns no data for a class, the run fails and the previous data file
is kept.

## Troubleshooting

- 404 for the debug page: wait a minute and hard refresh (Ctrl+F5). Make sure GitHub Pages publishes
  from the `main` branch.
- A panel on the TV says "No NSAA schedule found": the name in `teams.json` doesn't match NSAA. Fix
  it with the builder.

## Running locally

```
pip install -r requirements.txt
python scraper/scrape_nsaa_basketball.py
python update_readme.py
python -m http.server 8000
```

Then open `http://localhost:8000/?office=tarnov-office` or `http://localhost:8000/debug.html`.
