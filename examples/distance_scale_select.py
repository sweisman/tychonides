"""Select the solar and planetary distances of Tycho and Longomontanus from the catalog.

    python examples/distance_scale_select.py downloads/tychonides.sqlite

Tycho gives the Sun's distance in the Progymnasmata on pp. 80, 97-98, 414,
423-424, and 468-476. Longomontanus gives his in the Astronomia Danica on
pp. 159, 183, 185, 241, 276-281, and 295-297. The rules:

- A named figure is the one the passage uses for that purpose. The catalog
  holds every figure with its page, subject, quantity, and value, but not the
  part it plays in the argument. The parts follow the text, and each figure
  must be a catalog row of that page, subject, quantity, and value, or the
  selection stops.
- Tycho's table of solar parallaxes on p. 80 is taken whole. Each cell carries
  its altitude and its distance column in the catalog.
- Tycho's distance columns on p. 98 are ordered by decreasing magnitude.
  Longomontanus's solar parallaxes are keyed to the printed altitude in
  danica-solar-rows.csv. The editorial alternative has its own group.
- An author's figure for an earlier author is kept under the author who
  reports it.
"""

import csv
import json
import sqlite3
import sys
from contextlib import closing
from fractions import Fraction
from pathlib import Path

from danica_readings import reading
from mars_select import clean, write

HERE = Path(__file__).resolve().parent
TYCHO, DANICA = "brahe-progymnasmata-erara", "longomontanus-astronomia-danica"
LENGTH, SCALAR, PARALLAX = "distance_in_semidiameters", "source_scalar", "parallax_angle"
ANGLE, PARTS, ALTITUDE = "calculation_angle", "source_sexagesimal_length", "altitude"
SUM, LUNAR, WORK = "Sun calculation", "Moon calculation", "planetary motion calculation"
FIELDS = [
    "group",
    "name",
    "argument",
    "source_id",
    "printed_page",
    "id",
    "expression",
    "quantity",
    "unit",
    "value_exact",
]

# Each figure is (name, book, page, subject, quantity, value) and may add words of its expression.
FIGURES = [
    ("tycho eccentric radius after Copernicus", TYCHO, 97, SUM, LENGTH, 1142),
    ("tycho apogee less perigee", TYCHO, 98, SUM, LENGTH, 82),
    ("tycho center of the eccentric", TYCHO, 98, SUM, LENGTH, 41),
    ("tycho solar parallax", TYCHO, 414, "Sun", PARALLAX, 180),
    ("tycho Saturn parallax", TYCHO, 414, "Saturn", PARALLAX, 20),
    ("tycho greatest distance, chapter 1", TYCHO, 423, "Sun", LENGTH, 1182),
    ("tycho annual orb after Copernicus", TYCHO, 424, "Sun", LENGTH, 1142),
    ("tycho Saturn apogee in solar radii", TYCHO, 424, "Saturn calculation", PARTS, "97/10"),
    ("tycho Saturn from the Sun", TYCHO, 424, "Saturn", LENGTH, 11077),
    ("tycho Saturn from the Earth", TYCHO, 424, "Saturn", LENGTH, 12220),
    ("tycho reports Copernicus", TYCHO, 472, "Sun", LENGTH, 1142),
    ("tycho reports Ptolemy", TYCHO, 472, "Sun", LENGTH, 1165),
    ("tycho reports Offusius, diameters", TYCHO, 472, SUM, SCALAR, 576),
    ("tycho doubles Offusius", TYCHO, 472, "Sun", LENGTH, 1152),
    ("tycho adopted mean", TYCHO, 472, "Sun", LENGTH, 1150, "1150"),
    ("tycho greatest", TYCHO, 474, "Sun", LENGTH, 1190),
    ("tycho least", TYCHO, 474, "Sun", LENGTH, 1110),
    ("tycho Mars", TYCHO, 476, "Mars", LENGTH, 1745),
    ("tycho Jupiter", TYCHO, 476, "Jupiter", LENGTH, 3990),
    ("tycho Saturn", TYCHO, 476, "Saturn", LENGTH, 10550),
    ("tycho reports the ancients, Venus", TYCHO, 468, "Venus", LENGTH, 618),
    ("tycho reports the ancients, Mars", TYCHO, 468, "Mars", LENGTH, 4584),
    ("tycho reports the ancients, Jupiter", TYCHO, 468, "Jupiter", LENGTH, 10423),
    ("tycho reports the ancients, Saturn", TYCHO, 468, "Saturn", LENGTH, 18500),
    ("tycho reports the ancients, fixed stars", TYCHO, 468, "fixed stars", LENGTH, 19000),
    ("longomontanus Moon", DANICA, 241, LUNAR, LENGTH, 56),
    ("longomontanus greatest digression", DANICA, 241, LUNAR, ANGLE, 9000),
    ("longomontanus first result", DANICA, 241, LUNAR, LENGTH, 1283),
    ("longomontanus square", DANICA, 241, LUNAR, SCALAR, "2804675328/1849"),
    ("longomontanus root", DANICA, 241, LUNAR, SCALAR, "123161/100"),
    ("longomontanus adopted mean", DANICA, 241, LUNAR, LENGTH, 1288),
    ("longomontanus table mean", DANICA, 276, WORK, LENGTH, 1288),
    ("longomontanus mean to extreme", DANICA, 276, WORK, LENGTH, 46),
    ("longomontanus shadow, Sun", DANICA, 295, WORK, LENGTH, 1288),
    ("longomontanus shadow, solar semidiameter", DANICA, 295, WORK, ANGLE, 930),
    ("longomontanus shadow, solar radius", DANICA, 295, WORK, LENGTH, "5807/1000"),
    ("longomontanus shadow, radius less the Earth", DANICA, 295, WORK, LENGTH, "4807/1000"),
    ("longomontanus shadow, Sun to apex", DANICA, 295, WORK, LENGTH, 1556),
    ("longomontanus shadow, cone", DANICA, 295, WORK, LENGTH, 268),
    ("longomontanus shadow, Moon to apex", DANICA, 295, WORK, LENGTH, 212),
    ("longomontanus shadow, Moon", DANICA, 295, WORK, LENGTH, 56),
    ("longomontanus shadow, radius at the Moon", DANICA, 295, WORK, ANGLE, 2848),
    ("longomontanus shadow, computed", DANICA, 295, WORK, ANGLE, 2914),
    ("longomontanus shadow, observed", DANICA, 295, WORK, ANGLE, 2650),
    ("longomontanus greatest", DANICA, 297, "Sun", LENGTH, 1334),
    ("longomontanus least", DANICA, 297, "Sun", LENGTH, 1242),
    ("longomontanus uses Tycho's mean", DANICA, 159, WORK, LENGTH, 1150, "1150"),
    ("longomontanus reduction, altitude", DANICA, 183, "Sun", ALTITUDE, 127350, "35 | 22 | 30"),
    ("longomontanus reduction, parallax", DANICA, 183, "Sun", PARALLAX, 146),
    ("longomontanus Venus", DANICA, 185, "Venus", LENGTH, 850),
    ("longomontanus Venus altitude", DANICA, 185, "Venus", ALTITUDE, 55800),
    ("longomontanus Venus parallax", DANICA, 185, "Venus", PARALLAX, 240),
]
CELLS = """SELECT id, expression, quantity, unit, value_exact FROM catalogue
    WHERE source_id = ? AND CAST(printed_page AS INTEGER) = ? AND subject = ? AND quantity = ?
    ORDER BY id"""
CONTEXTS = """SELECT c.value_json FROM quantity_contexts q
    JOIN contexts c ON c.context_id = q.context_id WHERE q.id = ?"""
# Columns numbered down the page: (group, book, page, subject, quantity).
COLUMNS = [
    ("tycho distance, parts", TYCHO, 98, SUM, SCALAR),
    ("tycho distance, radii", TYCHO, 98, SUM, PARTS),
    ("longomontanus parallax", DANICA, 279, "Sun", PARALLAX),
    ("longomontanus parallax", DANICA, 280, "Sun", PARALLAX),
    ("longomontanus parallax", DANICA, 281, "Sun", PARALLAX),
]


def line(group, name, argument, book, page, found):
    identity, expression, quantity, unit, exact = found
    return {
        "group": group,
        "name": name,
        "argument": argument,
        "source_id": book,
        "printed_page": page,
        "id": identity,
        "expression": clean(expression),
        "quantity": quantity,
        "unit": unit,
        "value_exact": Fraction(exact),
    }


def figure(db, wanted):
    """The catalog row of a book, page, subject, quantity, and value, and of the words if given."""
    name, book, page, subject, quantity, value, *words = wanted
    for found in db.execute(CELLS, (book, page, subject, quantity)):
        if found[4] is None or Fraction(found[4]) != Fraction(value):
            continue
        if words and clean(found[1]) != words[0]:
            continue
        return line("figure", name, "", book, page, found)
    raise LookupError(f"no catalog row for {wanted}")


def solar_reading(row, found):
    """Apply the two documented p. 281 revisions when using the 1.4.13 catalog."""
    if (row["page"], row["altitude"]) != ("281", "86"):
        return found
    identity, expression, quantity, unit, value = found
    new, seconds = reading(identity, expression, value, 281, "86°", row["role"])
    return identity, new, quantity, unit, seconds


def column(db, group, book, page, subject, quantity):
    """Return the printed rows where available, otherwise Tycho's decreasing order."""
    found = [row for row in db.execute(CELLS, (book, page, subject, quantity)) if row[4]]
    if book == DANICA:
        with (HERE / "danica-solar-rows.csv").open(encoding="utf-8") as stream:
            mapped = [r for r in csv.DictReader(stream) if int(r["page"]) == page]
        by_id = {r[0]: r for r in found}
        if by_id.keys() != {r["id"] for r in mapped} or len(mapped) != len(found):
            raise ValueError(f"Check solar row identities on page {page}")
        return [
            line(
                group if row["role"] == "historical_input" else "solar editorial variant",
                str(page),
                row["altitude"],
                book,
                page,
                solar_reading(row, by_id[row["id"]]),
            )
            for row in mapped
        ]
    found.sort(key=lambda row: (-Fraction(row[4]), row[0]))
    return [line(group, str(page), order, book, page, row) for order, row in enumerate(found)]


def parallax_table(db):
    """Tycho's solar parallaxes: every cell with its altitude and its distance column."""
    rows = []
    for found in db.execute(CELLS, (TYCHO, 80, "Sun", PARALLAX)).fetchall():
        about = {}
        for (text,) in db.execute(CONTEXTS, (found[0],)):
            about.update(json.loads(text))
        rows.append(
            line(
                "tycho parallax",
                about["distance_case"],
                about["altitude_degrees"],
                TYCHO,
                80,
                found,
            )
        )
    return sorted(rows, key=lambda row: (row["name"], Fraction(row["argument"]), row["id"]))


def select(db):
    rows = [figure(db, wanted) for wanted in FIGURES]
    rows += parallax_table(db)
    for wanted in COLUMNS:
        rows += column(db, *wanted)
    return rows


def main():
    with closing(sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)) as db:
        rows = select(db)
    write(HERE / "distance-scale-inputs.csv", FIELDS, rows)
    counts = {}
    for row in rows:
        counts[row["group"]] = counts.get(row["group"], 0) + 1
    print("; ".join(f"{count} {group}" for group, count in counts.items()))


if __name__ == "__main__":
    main()
