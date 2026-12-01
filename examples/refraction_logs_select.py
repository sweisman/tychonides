"""Select the refraction series of Tycho's logs from the Tychonides catalog.

    python examples/refraction_logs_select.py downloads/tychonides.sqlite

The script reads the catalog and writes three inputs of the study of refraction
in the logs: the Sun's series of March 1587, Spica's series of October and
November 1586, and the table of refractions that the log draws from Spica. All
are in *Opera Omnia* XI. No rule uses a computed value.

The Sun (pp. 132 and 133):

1. A row is one event of March 3, 10, or 11, 1587 that holds a printed clock, an
   altitude in the column "Altitude of ⊙", and an azimuth or a declination. The
   noon readings stand in other columns and stay out.
2. The series of March 3 and 10 are evening series and the series of March 11
   is a morning series, by the words of the page given in SUN_SERIES.
3. A declination is south under the heading "Declination of ⊙, south",
   including its second column "with the other pinnule", and north under
   "Declination, north". On March 10 the table prints "North [Borea]" between
   the rows of 5h 39m 35s and 5h 40m 40s, and the declinations below it are
   north. The catalog carries the heading's south sign for those seven, so the
   side the catalog gives is written beside the printed side.
4. On March 11 the log prints five readings and then the same five under the
   title "Limitation of the foregoing". The catalog holds both as readings. The
   limited rows, listed in LIMITED as printed, are left out.

Spica (pp. 80 to 84):

5. A row is one event that holds an altitude and a declination of Spica. Its
   clock and its equatorial distance from the heart of Leo are taken when the
   event holds them. The log heads the distance in four ways, listed in
   DISTANCES. Spica's declination is south, by the heading of the log's own
   table. The times of November 8 are printed as corrected times and are not
   taken as clocks.
6. On November 11 the log also takes the distance "with the instrument fixed",
   in two tables that give the altitude of Spica and no declination. Their
   rows hold a cell in the column "Spica, east". They are taken with the mark
   "fixed".
7. The log qualifies two readings itself. Under the first row of October 31
   it prints "But afterwards it was observed more exactly", and beside one
   distance of November 1 it prints "not safe". Both rows are written with
   those words, listed in QUALIFIED as printed, so that the study can leave
   the row and the distance out of its means.

The log's table of refractions (p. 84):

8. The table prints an altitude, a refraction of declination, and a refraction
   of right ascension in each row. The catalog holds the two refractions of a
   row without their column. The script takes the order of the columns from
   the printed rows listed in PRINTED and finds each cell by its printed text.
"""

import argparse
import json
import sqlite3
from collections import defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path

from mars_select import clean, date_claim, write

HERE = Path(__file__).parent
SOURCE = "tycho-oo-11"
SUN_PAGES = (132, 133)
SPICA_PAGES = (80, 84)
TABLE_PAGE = 84
SUN_SERIES = {  # date, half of the day, and the words of the page that fix it
    date(1587, 3, 3): (
        "evening",
        "Then, before sunset, ⊙ was observed for learning its refraction",
    ),
    date(1587, 3, 10): ("evening", "column heading: Azimuth of ⊙, west"),
    date(1587, 3, 11): ("morning", "hora 6⅓ Matutina, 18⅓ hours having elapsed from noon"),
}
ALTITUDE = "Altitude of ⊙"
AZIMUTHS = {"Azimuth", "Azimuth of ⊙, west"}
DECLINATIONS = {  # column label, printed side, pinnule
    "Declination of ⊙, south": ("south", ""),
    "with the other pinnule": ("south", "other"),
    "Declination, north": ("north", ""),
}
DIVIDER = (date(1587, 3, 10), 5 * 3600 + 40 * 60)
DIVIDER_WORDS = "North [Borea], printed between the rows of 5h 39m 35s and 5h 40m 40s"
LIMITED = (  # March 11, "Limitation of the foregoing": clock, declination, altitude
    ("6^h^ 18^m^", "0° 11′", "3° 20′"),
    ("6^h^ 20^m^", "0° 10¼′", "3° 40′"),
    ("6^h^ 22^m^", "0° 9¾′", "3° 48′"),
    ("6^h^ 24^m^", "0° 9¼′", "4° 16′"),
    ("6^h^ 26^m^", "0° 8½′", "4° 26′"),
)
DISTANCES = {  # headings of Spica's distance from the heart of Leo along the equator
    "Equatorial distance from the heart of ♌",
    "Spica, several times, in the ascensional difference from the heart of ♌",
    "Difference of right ascension from the heart of ♌",
    "Equatorial distance",
}
FIXED = "Spica, east"  # a column of the two tables taken "with the instrument fixed"
QUALIFIED = {  # date and printed clock: what the log qualifies, and its words
    (date(1586, 10, 31), "5^h^ 44^m^"): (
        "row",
        "But afterwards it was observed more exactly [Sed poſtea exactius obſeruabatur.]",
    ),
    (date(1586, 11, 1), "5^h^ 58¾^m^"): ("distance", "not safe [non tuta]"),
}
PRINTED = (  # altitude, refraction of declination, refraction of right ascension
    (1, "22′ 0″", "7′ 0″"),
    (2, "15′ 30″", "5′ 0″"),
    (3, "11′ 40″", "4′ 30″"),
    (4, "9′ 20″", "4′ 0″"),
    (5, "7′ 40″", "3′ 20″"),
    (6, "6′ 50″", "2′ 50″"),
    (7, "5′ 45″", "2′ 10″"),
    (8, "4′ 40″", "1′ 40″"),
    (9, "4′ 0″", "1′ 15″"),
    (10, "3′ 20″", "1′ 0″"),
    (11, "3′ 0″", "0′ 50″"),
    (12, "2′ 50″", "0′ 35″"),
    (13, "2′ 40″", "0′ 20″"),
    (14, "2′ 35″", "0′ 10″"),
    (15, "2′ 30″", "0′ 0″"),
)
SUN_FIELDS = [
    "event_id",
    "printed_page",
    "julian_date",
    "half",
    "half_basis",
    "clock_expression",
    "clock_seconds",
    "altitude_id",
    "altitude_expression",
    "altitude_arcseconds_exact",
    "azimuth_id",
    "azimuth_expression",
    "azimuth_arcseconds_exact",
    "declination_id",
    "declination_expression",
    "declination_arcseconds_exact",
    "declination_side",
    "side_basis",
    "catalog_side",
    "pinnule",
]
SPICA_FIELDS = [
    "event_id",
    "printed_page",
    "julian_date",
    "clock_expression",
    "clock_seconds",
    "altitude_id",
    "altitude_expression",
    "altitude_arcseconds_exact",
    "declination_id",
    "declination_expression",
    "declination_arcseconds_exact",
    "distance_id",
    "distance_expression",
    "distance_arcseconds_exact",
    "instrument",
    "qualified",
    "qualification",
]
TABLE_FIELDS = [
    "altitude_degrees",
    "declination_id",
    "declination_expression",
    "declination_arcseconds_exact",
    "ascension_id",
    "ascension_expression",
    "ascension_arcseconds_exact",
]
CELLS = """SELECT id, printed_page, quantity, role, subject, expression, value_exact,
           signed_value_exact, event_id
      FROM catalogue
     WHERE source_id = ? AND printed_page BETWEEN ? AND ? AND status = 'exact'
       AND event_id IS NOT NULL
     ORDER BY printed_page, id"""
CONTEXTS = """SELECT x.value_json FROM quantity_contexts q JOIN contexts x
    ON x.context_id = q.context_id AND x.scope_id = q.scope_id
    WHERE q.id = ? AND x.kind = 'source_observation_context'"""


def label(db, identifier):
    """Heading of the printed column in which a cell stands."""
    for (value,) in db.execute(CONTEXTS, (identifier,)):
        data = json.loads(value)
        if isinstance(data, dict) and data.get("source_column_label"):
            return clean(data["source_column_label"])
    return ""


def side(day, seconds, column):
    """Printed side of a declination of the Sun and the words that give it."""
    if (day, seconds) >= DIVIDER and day == DIVIDER[0]:
        return "north", DIVIDER_WORDS
    return DECLINATIONS[column][0], f"column heading: {column}"


def events(db, pages, subjects):
    """Cells of the given subjects by event, each as a dictionary."""
    found = defaultdict(list)
    names = ("id", "page", "quantity", "role", "subject", "expression", "value", "signed", "event")
    for cell in db.execute(CELLS, (SOURCE, *pages)):
        cell = dict(zip(names, cell, strict=True))
        if cell["subject"] in subjects:
            found[cell["event"]].append(cell)
    return found


def one(cells, quantities, labels=None, db=None):
    """First cell of the wanted quantities, in a wanted column when one is named."""
    for cell in cells:
        if cell["quantity"] in quantities and (labels is None or label(db, cell["id"]) in labels):
            return cell
    return None


def stated(cell):
    return "" if cell is None or cell["signed"] is None else Fraction(cell["signed"])


def sun(db):
    rows = []
    for event, cells in events(db, SUN_PAGES, ("Sun", "observing clock")).items():
        height = one(cells, ("altitude",), {ALTITUDE}, db)
        clock = one(cells, ("recorded_clock",))
        if height is None or clock is None:
            continue
        day = date_claim(db, height["id"])[0]
        if day not in SUN_SERIES:
            continue
        bearing = one(cells, ("azimuth",), AZIMUTHS, db)
        tilt = None
        for column in DECLINATIONS:
            tilt = tilt or one(cells, ("declination", "unclassified_angle"), {column}, db)
        if bearing is None and tilt is None:
            continue
        seconds = Fraction(clock["value"])
        row = {
            "event_id": event,
            "printed_page": height["page"],
            "julian_date": day,
            "half": SUN_SERIES[day][0],
            "half_basis": SUN_SERIES[day][1],
            "clock_expression": clean(clock["expression"]),
            "clock_seconds": seconds,
            "altitude_id": height["id"],
            "altitude_expression": clean(height["expression"]),
            "altitude_arcseconds_exact": Fraction(height["value"]),
        }
        if bearing is not None:
            row |= {
                "azimuth_id": bearing["id"],
                "azimuth_expression": clean(bearing["expression"]),
                "azimuth_arcseconds_exact": Fraction(bearing["value"]),
            }
        if tilt is not None:
            column = label(db, tilt["id"])
            printed, basis = side(day, seconds, column)
            signed = stated(tilt)
            row |= {
                "declination_id": tilt["id"],
                "declination_expression": clean(tilt["expression"]),
                "declination_arcseconds_exact": Fraction(tilt["value"]),
                "declination_side": printed,
                "side_basis": basis,
                "catalog_side": "" if signed in ("", 0) else ("north" if signed > 0 else "south"),
                "pinnule": DECLINATIONS[column][1],
            }
        rows.append(row)
    rows.sort(key=lambda row: (row["julian_date"], row["clock_seconds"], row["event_id"]))
    for printed in LIMITED:
        match = next(
            row
            for row in reversed(rows)
            if row["julian_date"] == date(1587, 3, 11)
            and (
                row["clock_expression"],
                row.get("declination_expression"),
                row["altitude_expression"],
            )
            == printed
        )
        rows.remove(match)
    return rows


def spica(db):
    rows = []
    for event, cells in events(db, SPICA_PAGES, ("Spica", "observing clock")).items():
        own = [cell for cell in cells if cell["subject"] == "Spica"]
        height = next(
            (c for c in own if c["quantity"] == "altitude" and c["role"] == "recorded_reading"),
            None,
        )
        tilt = next(
            (
                c
                for c in own
                if c["quantity"] == "declination" and c["role"] == "recorded_coordinate"
            ),
            None,
        )
        clock = one(cells, ("recorded_clock",))
        apart = one(own, ("unclassified_angle", "right_ascension_difference"), DISTANCES, db)
        fixed = one(own, ("unclassified_angle",), {FIXED}, db) is not None
        if height is None or (tilt is None and not (fixed and apart is not None)):
            continue
        day = date_claim(db, height["id"])[0]
        row = {
            "event_id": event,
            "printed_page": height["page"],
            "julian_date": day,
            "altitude_id": height["id"],
            "altitude_expression": clean(height["expression"]),
            "altitude_arcseconds_exact": Fraction(height["value"]),
            "instrument": "fixed" if fixed else "",
        }
        if tilt is not None:
            row |= {
                "declination_id": tilt["id"],
                "declination_expression": clean(tilt["expression"]),
                "declination_arcseconds_exact": Fraction(tilt["value"]),
            }
        if clock is not None:
            row |= {
                "clock_expression": clean(clock["expression"]),
                "clock_seconds": Fraction(clock["value"]),
            }
            what, words = QUALIFIED.get((day, row["clock_expression"]), ("", ""))
            row |= {"qualified": what, "qualification": words}
        if apart is not None:
            row |= {
                "distance_id": apart["id"],
                "distance_expression": clean(apart["expression"]),
                "distance_arcseconds_exact": Fraction(apart["value"]),
            }
        rows.append(row)
    rows.sort(
        key=lambda row: (
            row["julian_date"],
            row["instrument"],
            row["altitude_arcseconds_exact"],
            row["event_id"],
        )
    )
    if sum(1 for row in rows if row.get("qualified")) != len(QUALIFIED):
        raise ValueError("a reading that the log qualifies was not found in the catalog")
    return rows


def printed_table(db):
    rows = []
    found = events(db, (TABLE_PAGE, TABLE_PAGE), ("Spica", "Spica refraction table"))
    for degrees, first, second in PRINTED:
        cells = next(
            cells
            for cells in found.values()
            if any(
                cell["subject"] == "Spica refraction table"
                and Fraction(cell["value"]) == degrees * 3600
                for cell in cells
            )
        )
        bends = sorted(
            (cell for cell in cells if cell["quantity"] == "refraction_angle"),
            key=lambda cell: (clean(cell["expression"]) != first, cell["id"]),
        )
        tilt, turn = bends
        if (clean(tilt["expression"]), clean(turn["expression"])) != (first, second):
            raise ValueError(f"the catalog does not hold the printed row of {degrees} degrees")
        rows.append(
            {
                "altitude_degrees": degrees,
                "declination_id": tilt["id"],
                "declination_expression": first,
                "declination_arcseconds_exact": Fraction(tilt["value"]),
                "ascension_id": turn["id"],
                "ascension_expression": second,
                "ascension_arcseconds_exact": Fraction(turn["value"]),
            }
        )
    return rows


def select(db):
    return sun(db), spica(db), printed_table(db)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("catalog", type=Path, help="path to tychonides.sqlite")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    db = sqlite3.connect(f"file:{args.catalog}?mode=ro", uri=True)
    sunny, starry, printed = select(db)
    args.output.mkdir(parents=True, exist_ok=True)
    write(args.output / "refraction-logs-sun.csv", SUN_FIELDS, sunny)
    write(args.output / "refraction-logs-spica.csv", SPICA_FIELDS, starry)
    write(args.output / "refraction-logs-table.csv", TABLE_FIELDS, printed)
    differ = sum(
        1
        for row in sunny
        if row.get("catalog_side") and row["catalog_side"] != row["declination_side"]
    )
    print(f"{len(sunny)} rows of the Sun, {len(starry)} rows of Spica, {len(printed)} table rows")
    print(f"{differ} declinations of the Sun whose printed side differs from the catalog's sign")


if __name__ == "__main__":
    main()
