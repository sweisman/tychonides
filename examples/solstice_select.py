"""Select Tycho's meridian altitudes of the Sun near the solstices from the released catalog.

The rule reads no value. A reading is taken when all of these hold:

1. It is an exact altitude of the Sun in the observation logs, with the role
   of a recorded or repeated reading.
2. It has a single complete date, and that date falls within ten days of
   June 12 or December 12 in the Julian calendar, the middle of each solstice.
3. It has one observation label, and the label names the meridian.

Every other dated altitude of the Sun in the two windows is listed with the
reason it was left out:

    ./scripts/download-catalog downloads
    python examples/solstice_select.py downloads/tychonides.sqlite

The script rewrites solstice-altitudes.csv and solstice-altitudes-excluded.csv
beside it. No ephemeris or expected value is consulted.
"""

import argparse
import collections
import json
import sqlite3
from datetime import date
from pathlib import Path

from mars_select import LOGS, clean, date_claim, write

HERE = Path(__file__).parent
WINDOW_DAYS = 10
SOLSTICES = {"summer": (6, 12), "winter": (12, 12)}  # Julian-calendar month and day.
READINGS = ("recorded_reading", "repeated_reading")
INSTRUMENTS = (  # A longer name comes before a name it contains.
    "revolving azimuthal quadrant",
    "revolving quadrant",
    "Tychonic quadrant",
    "mural quadrant",
    "steel instrument",
    "new sextant",
    "sextant",
)
FIELDS = [
    "id",
    "source_id",
    "printed_page",
    "source_line",
    "julian_date",
    "season",
    "label",
    "instrument",
    "role",
    "expression",
    "value_exact",
    "unit",
]
EXCLUDED_FIELDS = ["source_id", "printed_page", "julian_date", "label", "readings", "reason"]
QUERY = f"""SELECT id, source_id, printed_page, source_line_number, role, expression,
                   value_exact, unit
    FROM catalogue
    WHERE source_id IN {LOGS} AND subject = 'Sun' AND quantity = 'altitude'
      AND status = 'exact'
    ORDER BY source_id, CAST(printed_page AS INTEGER), source_line_number, id"""
LABELS = """SELECT c.value_json FROM quantity_contexts q
    JOIN contexts c USING(context_id,scope_id)
    WHERE q.id = ? AND c.kind = 'source_observation_context'
      AND json_extract(c.value_json,'$.review') IS NOT 'study_context' ORDER BY c.context_id"""


def season(when):
    """The solstice whose window holds a Julian-calendar date, if any."""
    for name, (month, day) in SOLSTICES.items():
        if abs((when - date(when.year, month, day)).days) <= WINDOW_DAYS:
            return name
    return None


def meridian(label):
    return "meridian" in label.lower()


def instrument(label):
    """The last instrument a label names, which is the one its reading belongs to."""
    found = [(label.rfind(name), name) for name in INSTRUMENTS if name in label]
    if not found:
        return ""
    place = max(position for position, _ in found)
    # Names are listed longest first, so the first match at a place is the whole name.
    return next(name for position, name in found if position <= place < position + len(name))


def select(db, season=season):
    """Selected readings, and the other dated altitudes of the windows grouped by reason.

    Another study passes its own rule for the window that holds a date.
    """
    rows, excluded = [], collections.Counter()
    for identifier, source, page, line, role, expression, exact, unit in db.execute(QUERY):
        when, _daypart, _calendar, reason = date_claim(db, identifier)
        if reason or season(when) is None:
            continue
        contexts = [json.loads(value) for (value,) in db.execute(LABELS, (identifier,))]
        label = clean(str(contexts[0].get("source_row_label") or "")) if contexts else ""
        if role not in READINGS:
            reason = "not an instrument reading"
        elif len(contexts) != 1:
            reason = "no single observation label"
        elif not meridian(label):
            reason = "label does not name the meridian"
            label = label or clean(str(contexts[0].get("source_column_label") or ""))
        if reason:
            excluded[source, page, when.isoformat(), label, reason] += 1
            continue
        rows.append(
            {
                "id": identifier,
                "source_id": source,
                "printed_page": page,
                "source_line": line,
                "julian_date": when.isoformat(),
                "season": season(when),
                "label": label,
                "instrument": instrument(label),
                "role": role,
                "expression": clean(expression),
                "value_exact": exact,
                "unit": unit,
            }
        )
    rows.sort(key=lambda row: (row["julian_date"], row["source_id"], row["source_line"], row["id"]))
    left = [
        dict(zip(EXCLUDED_FIELDS, (*key[:4], count, key[4]), strict=True))
        for key, count in sorted(excluded.items(), key=lambda item: (item[0][2], item[0]))
    ]
    return rows, left


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("catalog", type=Path, help="path to tychonides.sqlite")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    db = sqlite3.connect(f"file:{args.catalog}?mode=ro", uri=True)
    rows, excluded = select(db)
    args.output.mkdir(parents=True, exist_ok=True)
    write(args.output / "solstice-altitudes.csv", FIELDS, rows)
    write(args.output / "solstice-altitudes-excluded.csv", EXCLUDED_FIELDS, excluded)
    days = {row["julian_date"] for row in rows}
    left = sum(row["readings"] for row in excluded)
    print(f"{len(rows)} readings on {len(days)} days; {left} other altitudes left out")


if __name__ == "__main__":
    main()
