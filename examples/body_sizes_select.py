"""Select Tycho's printed sizes and distances of the heavenly bodies from the catalog.

    python examples/body_sizes_select.py downloads/tychonides.sqlite

The chapter of the Progymnasmata on the magnitudes of the heavenly bodies
(pp. 471-486) gives, for each body, an apparent diameter, a distance in
semidiameters of the Earth, the ratio of its diameter to the Earth's, and its
bulk beside the Earth's. The rules:

- A body's figures are the ones the chapter uses in its own computation: the
  apparent diameter and the distance it assumes, the ratio of diameters it
  derives, and the bulk it states. For Mars the book gives two minutes less a
  third part of one, and both figures are taken.
- The catalog holds every figure with its page, subject, and value, but not
  the part it plays in the computation. The parts follow the text of the
  chapter, and each figure must be a catalog row of that page, subject,
  quantity, and value, or the selection stops.
- A ratio printed as two numbers, or as a whole number and a fraction, is kept
  as one exact fraction: the body's diameter in diameters of the Earth. A bulk
  is the body's bulk in bulks of the Earth, so a body the book calls 42 times
  smaller has 1/42.
- The figure the book reports for the ancients' bulk is taken where it is a
  number.
"""

import sqlite3
import sys
from contextlib import closing
from fractions import Fraction
from pathlib import Path

from mars_select import clean, write

HERE = Path(__file__).resolve().parent
BOOK = "brahe-progymnasmata-erara"
ANGLE, LENGTH, SCALAR = "angular_diameter", "distance_in_semidiameters", "source_scalar"
STARS, STAR_SUMS, FAR = "fixed stars", "fixed star calculation", (481, "fixed stars", LENGTH, 14000)


def whole(*parts):
    """A whole number and a fraction, or one number."""
    return sum(parts, Fraction(0))


def over(first, second):
    return first / second


def under(*parts):
    """The Earth holds the body this many times."""
    return 1 / sum(parts, Fraction(0))


def star(order, diameter, ratio, rule, bulk, bulk_rule, ancient):
    return {
        "body": f"stars of the {order} magnitude",
        "group": "fixed stars",
        "diameter": diameter,
        "distance": FAR,
        "ratio": ratio,
        "ratio_rule": rule,
        "bulk": bulk,
        "bulk_rule": bulk_rule,
        "ancient": ancient,
        "ancient_rule": whole,
    }


def sums(page, value, subject=STAR_SUMS, words=None):
    return (page, subject, SCALAR, value, words) if words else (page, subject, SCALAR, value)


# Each figure is (page, subject, quantity, value) and may add words of its expression.
BODIES = [
    {
        "body": "Sun",
        "group": "luminary",
        "diameter": (472, "Sun", ANGLE, 1860),
        "distance": (472, "Sun", LENGTH, 1150, "1150"),
        "ratio": [sums(473, 5, "Sun calculation"), sums(473, "14/75", "Sun calculation")],
        "ratio_rule": whole,
        "bulk": [sums(473, 139, "Sun calculation")],
        "bulk_rule": whole,
    },
    {
        "body": "Moon",
        "group": "luminary",
        "diameter": (474, "Moon", ANGLE, 1980),
        "distance": (474, "Moon", LENGTH, 60),
        "ratio": [sums(474, 3, "Earth calculation"), sums(474, "23/49", "Earth calculation")],
        "ratio_rule": under,
        "bulk": [sums(474, 42, "Moon calculation")],
        "bulk_rule": under,
    },
    {
        "body": "Mercury",
        "group": "planet",
        "diameter": (475, "Mercury", ANGLE, 130),
        "distance": (475, "Mercury", LENGTH, 1150),
        "ratio": [sums(475, 3, "Mercury calculation"), sums(475, 8, "Mercury calculation")],
        "ratio_rule": over,
        "bulk": [sums(475, 19, "Mercury calculation")],
        "bulk_rule": under,
    },
    {
        "body": "Venus",
        "group": "planet",
        "diameter": (475, "Venus", ANGLE, 195),
        "distance": (475, "Venus", LENGTH, 1150),
        "ratio": [
            sums(475, 6, "Venus calculation", "6"),
            sums(475, 11, "Venus calculation"),
        ],
        "ratio_rule": over,
        "bulk": [
            sums(475, 6, "Venus calculation", "six times"),
            sums(475, "1/6", "Venus calculation"),
        ],
        "bulk_rule": under,
        "ancient": [sums(475, 36, "Venus calculation")],
        "ancient_rule": under,
    },
    {
        "body": "Mars",
        "group": "planet",
        "diameter": (476, "Mars", ANGLE, 120),
        "less": (476, "Mars calculation", "calculation_angle", 20),
        "distance": (476, "Mars", LENGTH, 1745),
        "ratio": [sums(476, "127/5", "Mars calculation"), sums(476, 60, "Mars calculation")],
        "ratio_rule": over,
        "bulk": [sums(476, 13, "Mars calculation")],
        "bulk_rule": under,
    },
    {
        "body": "Jupiter",
        "group": "planet",
        "diameter": (476, "Jupiter", ANGLE, 165),
        "distance": (476, "Jupiter", LENGTH, 3990),
        "ratio": [sums(476, 12, "Jupiter calculation"), sums(476, 5, "Jupiter calculation")],
        "ratio_rule": over,
        "bulk": [sums(476, 14, "Jupiter calculation")],
        "bulk_rule": whole,
        "ancient": [sums(476, 80, "Jupiter calculation")],
        "ancient_rule": whole,
    },
    {
        "body": "Saturn",
        "group": "planet",
        "diameter": (476, "Saturn", ANGLE, 110),
        "distance": (476, "Saturn", LENGTH, 10550),
        "ratio": [sums(476, 31, "Saturn calculation"), sums(476, 11, "Saturn calculation")],
        "ratio_rule": over,
        "bulk": [sums(476, 22, "Saturn calculation")],
        "bulk_rule": whole,
        "ancient": [sums(476, 90, "Saturn calculation")],
        "ancient_rule": whole,
    },
    star(
        "first",
        (481, STARS, ANGLE, 120),
        [sums(482, 4), sums(482, "1/13")],
        whole,
        [sums(482, 68)],
        whole,
        [sums(482, 100)],
    ),
    star(
        "second",
        (482, STARS, ANGLE, 90),
        [sums(482, "55/18")],
        whole,
        [sums(482, "57/2")],
        whole,
        [sums(482, 90)],
    ),
    star(
        "third",
        (482, STARS, ANGLE, 65),
        [sums(482, "11/5")],
        whole,
        [sums(482, 11)],
        whole,
        [sums(482, 72)],
    ),
    star(
        "fourth", (482, STARS, ANGLE, 45), [sums(482, "55/36")], whole, [], whole, [sums(482, 54)]
    ),
    star(
        "fifth",
        (482, STARS, ANGLE, 30),
        [sums(482, 50), sums(482, 49)],
        over,
        [sums(482, "19/18")],
        whole,
        [sums(482, 36)],
    ),
    star(
        "sixth",
        (482, STARS, ANGLE, 20),
        [sums(483, 15), sums(482, 22)],
        over,
        [sums(483, 3, "Earth calculation")],
        under,
        [sums(483, 16)],
    ),
    {
        "body": "New Star of 1572",
        "group": "new star",
        "diameter": (485, "New Star of 1572", ANGLE, 210),
        "distance": (485, "New Star of 1572", LENGTH, 14000),
        "ratio": [sums(485, "57/8", "New Star calculation")],
        "ratio_rule": whole,
        "bulk": [sums(485, "723/2", "New Star calculation")],
        "bulk_rule": whole,
    },
]
FIELDS = [
    "body",
    "group",
    "printed_page",
    "diameter_id",
    "diameter_expression",
    "less_id",
    "less_expression",
    "diameter_arcseconds_exact",
    "distance_id",
    "distance_expression",
    "distance_semidiameters_exact",
    "ratio_ids",
    "ratio_expressions",
    "ratio_exact",
    "bulk_ids",
    "bulk_expressions",
    "bulk_exact",
    "ancient_ids",
    "ancient_expressions",
    "ancient_bulk_exact",
]


def figure(db, wanted):
    """The catalog row of a page, subject, quantity, and value, and of the words if any are given."""
    page, subject, quantity, value, *words = wanted
    rows = db.execute(
        """SELECT id, expression, value_exact FROM catalogue
           WHERE source_id = ? AND CAST(printed_page AS INTEGER) = ? AND subject = ? AND quantity = ?
           ORDER BY id""",
        (BOOK, page, subject, quantity),
    ).fetchall()
    for identity, expression, exact in rows:
        if exact is None or Fraction(exact) != Fraction(value):
            continue
        if words and clean(expression) != words[0]:
            continue
        return {"id": identity, "expression": clean(expression), "value": Fraction(exact)}
    raise LookupError(f"no catalog row for {wanted}")


def joined(rows, key):
    return "; ".join(str(row[key]) for row in rows)


def body(db, entry):
    diameter, distance = figure(db, entry["diameter"]), figure(db, entry["distance"])
    less = figure(db, entry["less"]) if "less" in entry else None
    line = {
        "body": entry["body"],
        "group": entry["group"],
        "printed_page": entry["diameter"][0],
        "diameter_id": diameter["id"],
        "diameter_expression": diameter["expression"],
        "less_id": less["id"] if less else "",
        "less_expression": less["expression"] if less else "",
        "diameter_arcseconds_exact": diameter["value"] - (less["value"] if less else 0),
        "distance_id": distance["id"],
        "distance_expression": distance["expression"],
        "distance_semidiameters_exact": distance["value"],
    }
    for name, rule, exact in (
        ("ratio", "ratio_rule", "ratio_exact"),
        ("bulk", "bulk_rule", "bulk_exact"),
        ("ancient", "ancient_rule", "ancient_bulk_exact"),
    ):
        rows = [figure(db, part) for part in entry.get(name, [])]
        line[f"{name}_ids"] = joined(rows, "id")
        line[f"{name}_expressions"] = joined(rows, "expression")
        line[exact] = entry[rule](*[row["value"] for row in rows]) if rows else ""
    return line


def select(db):
    return [body(db, entry) for entry in BODIES]


def main():
    with closing(sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)) as db:
        rows = select(db)
    write(HERE / "body-sizes-bodies.csv", FIELDS, rows)
    print(f"{len(rows)} bodies")


if __name__ == "__main__":
    main()
