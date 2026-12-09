#!/usr/bin/env python3
"""Download NSAA girls and boys basketball schedules and write data/basketball.json.

Uses the same NSAA CSV export the softball board uses. (The old
nsaa-static.s3.amazonaws.com/calculate/showclass*.html pages stopped updating.)

Output shape:
{
  "updated": <unix seconds>,
  "girls": { "<normalized school>": {"team": "...", "class": "D1", "games": [...]}, ... },
  "boys":  { ... }
}
Each game: {"date": "YYYY-MM-DD", "opp": "...", "away": bool, "wl": "W"|"L"|"T"|"",
            "score": "54-41" (this school's points first) | "", "tourn": "...", "tloc": "..."}

Girls and boys are kept separate because a school's girls team can be in a
different class than its boys team (e.g. Twin River: girls D1, boys C2).
"""

import csv
import json
import re
import sys
import time
from datetime import date, datetime
from io import StringIO
from pathlib import Path

import requests

EXPORT_URL = "https://secure.nsaahome.org/wildcards/schedules/export.php"
SPORTS = {"girls": "bbg", "boys": "bbb"}
CLASSES = ("A", "B", "C1", "C2", "D1", "D2")
OUTFILE = Path(__file__).resolve().parents[1] / "data" / "basketball.json"


def normalize_team(name):
    return re.sub(r"[^a-z0-9]+", "", name.lower())


def season_date(value, today):
    """'Tue 12 Jan' -> ISO date. The season crosses New Year, so Jan-Jun games
    belong to next year when we're in the fall, and Jul-Dec games to last year
    when we're in the spring."""
    value = value.strip()
    if not value:
        return ""
    try:
        d = datetime.strptime(f"{value} {today.year}", "%a %d %b %Y").date()
    except ValueError:
        # Weekday/year mismatch (e.g. Feb 29) - retry without the weekday
        try:
            d = datetime.strptime(f"{value.split(' ', 1)[1]} {today.year}", "%d %b %Y").date()
        except (ValueError, IndexError):
            return ""
    if today.month >= 7 and d.month <= 6:
        d = d.replace(year=today.year + 1)
    elif today.month <= 6 and d.month >= 7:
        d = d.replace(year=today.year - 1)
    return d.isoformat()


def parse_result(score):
    score = score.replace("&ndash;", "-").replace("–", "-").strip()
    match = re.match(r"(\d+)\s*-\s*(\d+)", score)
    if not match:
        return "", ""
    mine, theirs = (int(v) for v in match.groups())
    wl = "W" if mine > theirs else "L" if mine < theirs else "T"
    return wl, f"{mine}-{theirs}"


def download(sport, class_name):
    response = requests.get(EXPORT_URL, params={"sport": sport, "class": class_name}, timeout=60)
    response.raise_for_status()
    return response.text


def main():
    today = date.today()
    payload = {"updated": int(time.time()), "girls": {}, "boys": {}}

    for gender, sport in SPORTS.items():
        teams = payload[gender]
        for class_name in CLASSES:
            rows = list(csv.DictReader(StringIO(download(sport, class_name))))
            print(f"{gender} {class_name}: {len(rows)} rows")
            if not rows:
                sys.exit(f"No rows for {gender} class {class_name}; keeping the previous data file.")

            for row in rows:
                school = (row.get("School") or "").strip()
                game_date = season_date(row.get("Date") or "", today)
                if not school or not game_date:
                    continue
                opp = (row.get("Opponent") or "").strip()
                wl, score = parse_result(row.get("Score") or "")
                team = teams.setdefault(normalize_team(school),
                                        {"team": school, "class": class_name, "games": []})
                team["games"].append({
                    "date": game_date,
                    "opp": opp.lstrip("@").strip(),
                    "away": opp.startswith("@"),
                    "wl": wl,
                    "score": score,
                    "tourn": (row.get("Tournament") or "").strip(),
                    "tloc": (row.get("Tournament Location") or "").strip(),
                })

        for team in teams.values():
            team["games"].sort(key=lambda g: g["date"])

    OUTFILE.parent.mkdir(parents=True, exist_ok=True)
    OUTFILE.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {OUTFILE}: {len(payload['girls'])} girls teams, {len(payload['boys'])} boys teams")


if __name__ == "__main__":
    main()
