"""Select the readings that let Tycho's logs give the motion of Mars by themselves.

The two parallax studies compare the distance of Mars from a star early and
late in one night. Between the two sessions Mars also moved among the stars.
The log can supply that motion when the same star was measured on a
neighboring night. This script selects those readings from the released
catalog:

    ./scripts/download-catalog downloads
    python examples/mars_parallax_log_select.py downloads/tychonides.sqlite

The rules are fixed here and use no ephemeris, theory, or expected value.

1. For 1582 and 1583 a neighboring reading meets rules 1 to 5 of
   mars_parallax_1583_select.py and was left out by rule 7 alone: its star was
   measured in one session of its night.
2. For 1587 a neighboring reading meets rules 1, 3, and 4 of
   mars_parallax_select.py and was left out by the night alone. Its date claim
   must be marked after noon or evening, which fixes the clock's origin at
   noon. A morning entry is left out, because these pages do not say which
   date a morning carries.
3. A neighboring reading is kept when its night lies within three days of a
   night on which the same star was selected for the parallax study.

The selected readings of the two studies are not repeated in the output.
"""

import argparse
import sqlite3
from datetime import date
from pathlib import Path

import mars_parallax_1583_select as early
import mars_parallax_select as late
from mars_model import FROM_NOON
from mars_select import write

HERE = Path(__file__).parent
GAP_DAYS = 3
FIELDS = [
    "campaign",
    "id",
    "printed_page",
    "night",
    "session",
    "clock_origin",
    "origin_basis",
    "star",
    "hip",
    "expression",
    "separation_arcseconds_exact",
    "clock_expression",
    "clock_seconds",
    "event_id",
]


def near(night, nights):
    return any(0 < abs((night - other).days) <= GAP_DAYS for other in nights)


def selected_nights(rows, field):
    nights = {}
    for row in rows:
        day = row[field] if isinstance(row[field], date) else date.fromisoformat(row[field])
        nights.setdefault(str(row["hip"]), set()).add(day)
    return nights


def select(db):
    found = []
    chosen, left_out, _altitudes = early.select(db)
    nights = selected_nights(chosen, "night")
    for row in left_out:
        if row["reason"] != "star not measured in two sessions of the night":
            continue
        if near(row["night"], nights.get(str(row["hip"]), ())):
            found.append({**row, "campaign": "1582-83"})
    chosen, left_out = late.select(db)
    nights = selected_nights(chosen, "julian_date")
    for row in left_out:
        if row["reason"] != "not one of the two parallax nights" or not row["hip"]:
            continue
        if not row["clock_seconds"] or not row["daypart"] or row["daypart"] not in FROM_NOON:
            continue
        if near(row["julian_date"], nights.get(str(row["hip"]), ())):
            found.append(
                {
                    **row,
                    "campaign": "1587",
                    "night": row["julian_date"],
                    "session": "evening",
                    "clock_origin": "noon",
                    "origin_basis": "date claim: " + row["daypart"],
                }
            )
    found.sort(key=lambda row: (row["campaign"], str(row["night"]), row["printed_page"], row["id"]))
    return [{field: row[field] for field in FIELDS} for row in found]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("catalog", type=Path, help="path to tychonides.sqlite")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    db = sqlite3.connect(f"file:{args.catalog}?mode=ro", uri=True)
    found = select(db)
    write(args.output / "mars-parallax-log-neighbors.csv", FIELDS, found)
    for campaign in ("1582-83", "1587"):
        rows = [row for row in found if row["campaign"] == campaign]
        nights = sorted({str(row["night"]) for row in rows})
        print(f"{campaign}: {len(rows)} neighboring readings on {len(nights)} nights")
        print(" ".join(nights))


if __name__ == "__main__":
    main()
