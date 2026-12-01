"""Select the altitudes of the Moon that Tycho's logs take at a stated azimuth.

The logs observe the Moon with an azimuthal quadrant set to an azimuth: when a
limb of the Moon reaches that azimuth, the altitude of a limb or a horn is
read and the clock is noted. The azimuth fixes the instant, so the altitude
can be compared with an ephemeris without relying on the clock. The rule
reads no value. A reading is taken when all of these hold:

1. It is an exact altitude of the Moon in the observation logs, with the role
   of a recorded or repeated reading.
2. It has a single complete date, no later than 1596. Tycho left Hven in 1597.
3. Its row holds one exact azimuth of the Moon and one exact clock time.
4. The heading of the azimuth names the western or the eastern limb.
5. The heading of the altitude names the upper or the lower limb or horn, or
   the centre.

Every other dated altitude of the Moon through 1596 is listed with the reason
it was left out. The distances, parallaxes, and diameters of Tycho's own
column in his table of the Moon are taken with them:

    ./scripts/download-catalog downloads
    python examples/moon_parallax_select.py downloads/tychonides.sqlite

The script rewrites moon-parallax-altitudes.csv, moon-parallax-excluded.csv,
and moon-parallax-inputs.csv beside it. No ephemeris or expected value is
consulted.
"""

import argparse
import collections
import json
import sqlite3
from pathlib import Path

from mars_select import LOGS, clean, date_claim, write

HERE = Path(__file__).parent
LAST_YEAR = 1596  # The last whole year Tycho spent on Hven.
READINGS = ("recorded_reading", "repeated_reading")
PREFIX = "assertion-sbrahe-progymnasmata-erara-"
PLACES = (  # The rows of Tycho's table, in its order.
    "farthest at new and full Moon",
    "mean distance",
    "nearest at new and full Moon",
    "nearest at the quarters",
)
ITEMS = {  # Tycho's own column of his table of the Moon (Progymnasmata, p. 119).
    "distance: farthest at new and full Moon": "9087009280d93bdb216e",
    "distance: mean distance": "b85f0cf8f4e81a53ef64",
    "distance: nearest at new and full Moon": "0fe03afe429ae5500e3d",
    "distance: nearest at the quarters": "3d0d15e259c75c963b47",
    "parallax: farthest at new and full Moon": "123ea20c1b7a4a7a529f",
    "parallax: mean distance": "511593747612cd39dd01",
    "parallax: nearest at new and full Moon": "e7bacef5a3eb57d2107f",
    "parallax: nearest at the quarters": "5f0d360329aac0740d9f",
    "diameter: farthest at new and full Moon": "22bdcc8a6e3db60b4eda",
    "diameter: mean distance": "ce6005dd7594f909e69f",
    "diameter: nearest at new and full Moon": "eac9aced005f5bed436c",
    "diameter: nearest at the quarters": "fc6ae07bbd31b2fc60f2",
}
ROW_FIELDS = [
    "altitude_id",
    "source_id",
    "printed_page",
    "julian_date",
    "daypart",
    "role",
    "altitude_label",
    "part",
    "altitude_expression",
    "altitude_arcseconds_exact",
    "azimuth_id",
    "azimuth_label",
    "limb",
    "side",
    "azimuth_expression",
    "azimuth_arcseconds_exact",
    "clock_id",
    "clock_expression",
    "clock_seconds",
]
EXCLUDED_FIELDS = ["source_id", "printed_page", "julian_date", "label", "readings", "reason"]
ITEM_FIELDS = [
    "item",
    "id",
    "source_id",
    "printed_page",
    "quantity",
    "expression",
    "status",
    "value_exact",
    "unit",
]
ALTITUDES = f"""SELECT id, source_id, printed_page, role, expression, value_exact, event_id
    FROM catalogue
    WHERE source_id IN {LOGS} AND subject LIKE 'Moon%' AND quantity = 'altitude'
      AND status = 'exact'
    ORDER BY source_id, CAST(printed_page AS INTEGER), source_line_number, id"""
COMPANIONS = """SELECT id, quantity, subject, expression, value_exact, unit FROM catalogue
    WHERE event_id = ? AND status = 'exact' AND quantity IN ('azimuth', 'recorded_clock')
    ORDER BY id"""
LABELS = """SELECT c.value_json FROM quantity_contexts q
    JOIN contexts c USING(context_id,scope_id)
    WHERE q.id = ? AND c.kind = 'source_observation_context'
      AND json_extract(c.value_json,'$.review') IS NOT 'study_context' ORDER BY c.context_id"""
ITEM = """SELECT id, source_id, printed_page, quantity, expression, status, value_exact, unit
    FROM catalogue WHERE id = ?"""


def label(db, identifier):
    """The printed row and column headings under which a cell stands."""
    for (value,) in db.execute(LABELS, (identifier,)):
        data = json.loads(value)
        if isinstance(data, dict):
            words = (data.get("source_row_label") or "", data.get("source_column_label") or "")
            return clean(" ".join(str(word) for word in words if word))
    return ""


def part(text):
    """The part of the Moon whose altitude a heading names, or nothing."""
    low = text.lower()
    if "upper" in low and "lower" in low:
        return "both"
    height = "upper" if "upper" in low else "lower" if "lower" in low else ""
    if not height:
        return "centre" if "centre" in low or "middle" in low else ""
    kind = " horn" if "horn" in low else " limb" if "limb" in low else ""
    return height + kind


def limb(text):
    """The limb a heading of an azimuth names, and the side of the meridian it states."""
    low = text.lower()
    names = [name for name in ("western", "eastern") if name in low]
    if not names:
        return "", ""
    name = min(names, key=low.index)
    rest = low.replace(name, "", 1)
    sides = [side for side in ("west", "east") if side in rest]
    return name, min(sides, key=rest.index) if sides else ""


def reason_for(when, problem, role, azimuths, clocks, named, height):
    """Why a dated altitude is left out, or nothing."""
    if problem:
        return problem
    if when.year > LAST_YEAR:
        return "after 1596"
    if role not in READINGS:
        return "not an instrument reading"
    if len(azimuths) != 1:
        return "no single azimuth of the Moon in the row"
    if len(clocks) != 1:
        return "no single clock time in the row"
    if not named:
        return "azimuth names no limb"
    if height == "both":
        return "altitude names both limbs"
    if not height:
        return "altitude names no part of the Moon"
    return ""


def observations(db):
    """Selected readings, and the other altitudes of the Moon grouped by reason."""
    rows, excluded = [], collections.Counter()
    for identifier, source, page, role, expression, exact, event in db.execute(
        ALTITUDES
    ).fetchall():
        when, daypart, _calendar, problem = date_claim(db, identifier)
        companions = db.execute(COMPANIONS, (event,)).fetchall() if event else []
        azimuths = [
            cell for cell in companions if cell[1] == "azimuth" and cell[2].startswith("Moon")
        ]
        clocks = [
            cell
            for cell in companions
            if cell[1] == "recorded_clock" and cell[5] == "second_of_time"
        ]
        heading = label(db, identifier)
        named, side = limb(label(db, azimuths[0][0])) if len(azimuths) == 1 else ("", "")
        height = part(heading)
        reason = reason_for(when, problem, role, azimuths, clocks, named, height)
        if reason:
            excluded[source, page, when.isoformat() if when else "", heading, reason] += 1
            continue
        azimuth, clock = azimuths[0], clocks[0]
        rows.append(
            {
                "altitude_id": identifier,
                "source_id": source,
                "printed_page": page,
                "julian_date": when.isoformat(),
                "daypart": daypart,
                "role": role,
                "altitude_label": heading,
                "part": height,
                "altitude_expression": clean(expression),
                "altitude_arcseconds_exact": exact,
                "azimuth_id": azimuth[0],
                "azimuth_label": label(db, azimuth[0]),
                "limb": named,
                "side": side,
                "azimuth_expression": clean(azimuth[3]),
                "azimuth_arcseconds_exact": azimuth[4],
                "clock_id": clock[0],
                "clock_expression": clean(clock[3]),
                "clock_seconds": clock[4],
            }
        )
    rows.sort(
        key=lambda row: (
            row["julian_date"],
            row["source_id"],
            int(row["printed_page"]),
            row["altitude_id"],
        )
    )
    left = [
        dict(zip(EXCLUDED_FIELDS, (*key[:4], count, key[4]), strict=True))
        for key, count in sorted(excluded.items(), key=lambda item: (item[0][2], item[0]))
    ]
    return rows, left


def printed(db):
    """Tycho's column of his table of the Moon, each cell with its catalog identity."""
    items = []
    for name, suffix in ITEMS.items():
        found = db.execute(ITEM, (PREFIX + suffix,)).fetchone()
        if found is None:
            raise ValueError("The catalog does not hold " + name)
        cell = dict(zip(ITEM_FIELDS[1:], found, strict=True))
        cell["expression"] = clean(cell["expression"])
        items.append({"item": name, **cell})
    return items


def select(db):
    """Rows, the altitudes left out, and the printed values."""
    rows, excluded = observations(db)
    return rows, excluded, printed(db)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("catalog", type=Path, help="path to tychonides.sqlite")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    db = sqlite3.connect(f"file:{args.catalog}?mode=ro", uri=True)
    rows, excluded, items = select(db)
    args.output.mkdir(parents=True, exist_ok=True)
    write(args.output / "moon-parallax-altitudes.csv", ROW_FIELDS, rows)
    write(args.output / "moon-parallax-excluded.csv", EXCLUDED_FIELDS, excluded)
    write(args.output / "moon-parallax-inputs.csv", ITEM_FIELDS, items)
    days = {row["julian_date"] for row in rows}
    print(f"{len(rows)} altitudes on {len(days)} days; {len(items)} printed values")
    reasons = collections.Counter()
    for row in excluded:
        reasons[row["reason"]] += row["readings"]
    for reason, count in reasons.most_common():
        print(f"left out: {count} {reason}")
    parts = collections.Counter((row["part"], row["limb"], row["side"] or "-") for row in rows)
    for key, count in sorted(parts.items(), key=lambda item: -item[1]):
        print(count, *key)


if __name__ == "__main__":
    main()
