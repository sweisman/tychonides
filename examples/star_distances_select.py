"""Select the distances between fixed stars in Tycho's logs and in the Progymnasmata.

Reads the unpacked catalog and writes three files beside this script:

    star-distances-readings.csv   distances between two named stars read in the logs
    star-distances-printed.csv    distances between two named stars printed in the Progymnasmata
    star-distances-excluded.csv   every other distance between two fixed stars, with the reason

    python examples/star_distances_select.py downloads/tychonides.sqlite

The rules read names, roles, pages, and dates. None reads a value.

1. The quantity is an exact angular separation whose two ends are both fixed
   stars: neither is the Sun, the Moon, a planet, the comet, or the new star.
2. In the logs (Opera Omnia X to XIII) the row is a recorded or repeated
   reading, or a reading taken to test an instrument. Quoted, reduced, and
   expected values are left out.
3. Both ends carry a name on the list below. A name that could be more than
   one star, a star with no name, and Sirius, Procyon, and Castor, whose
   short-baseline proper motions include orbital motion, are left out.
4. A log reading carries a single complete date.
5. In the Progymnasmata the row stands on pages 195 to 230, which print the
   distances of the reference stars and of the stars placed from them.
"""

import sqlite3
import sys
from contextlib import closing
from datetime import date
from fractions import Fraction
from pathlib import Path

from mars_select import LOGS, clean, date_claim, write

HERE = Path(__file__).resolve().parent
BOOK = "brahe-progymnasmata-erara"
PAGES = (195, 230)
ROLES = ("recorded_reading", "repeated_reading", "calibration")
ARRIVAL = date(1576, 8, 8)  # The foundation of Uraniborg.
DEPARTURE = date(1597, 4, 1)  # Tycho's last observations on Hven are of March 1597.
BODIES = ("sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn", "comet", "new star")
NAMES = {  # The catalog's name for each star and its Hipparcos number.
    "Aldebaran": 21421,
    "eye of Taurus": 21421,
    "bright star of Aries": 9884,
    "Spica": 65474,
    "heart of Leo": 49669,
    "Regulus": 49669,
    "bright foot of Gemini": 31681,
    "Arcturus": 69673,
    "tail of Leo": 57632,
    "lower head of Gemini": 37826,
    "southern head of Gemini": 37826,
    "left shoulder of Orion": 25336,
    "right shoulder of Orion": 27989,
    "heart of Scorpio": 80763,
    "Antares": 80763,
    "northern scale-pan of Libra": 74785,
    "Vulture": 97649,
    "Flying Vulture": 97649,
    "mouth of Pegasus": 107315,
    "bright side of Perseus": 15863,
    "head of Medusa": 14576,
    "northern horn of Taurus": 25428,
    "lower foot of Erichthonius": 25428,
    "foot of Erichthonius": 25428,
    "southern horn of Taurus": 26451,
    "head of Ophiuchus": 86032,
    "bright star of jaw of Cetus": 14135,
    "first star in wing of Pegasus": 113963,
    "heel of foot of Gemini": 30343,
    "northern star of left hand of Ophiuchus": 79593,
    "left shoulder of Aquarius": 106278,
}
MODERN = {  # Hipparcos number and the star's modern designation.
    9884: "alf Ari",
    14135: "alf Cet",
    14576: "bet Per",
    15863: "alf Per",
    21421: "alf Tau",
    25336: "gam Ori",
    25428: "bet Tau",
    26451: "zet Tau",
    27989: "alf Ori",
    30343: "mu Gem",
    31681: "gam Gem",
    37826: "bet Gem",
    49669: "alf Leo",
    57632: "bet Leo",
    65474: "alf Vir",
    69673: "alf Boo",
    74785: "bet Lib",
    79593: "del Oph",
    80763: "alf Sco",
    86032: "alf Oph",
    97649: "alf Aql",
    106278: "bet Aqr",
    107315: "eps Peg",
    113963: "alf Peg",
}
ROW_FIELDS = [
    "id",
    "source_id",
    "printed_page",
    "julian_date",
    "period",
    "role",
    "first",
    "second",
    "first_hip",
    "second_hip",
    "pair",
    "expression",
    "separation_arcseconds_exact",
]
PRINTED_FIELDS = [
    "id",
    "printed_page",
    "role",
    "first",
    "second",
    "first_hip",
    "second_hip",
    "pair",
    "expression",
    "separation_arcseconds_exact",
]
EXCLUDED_FIELDS = [
    "id",
    "source_id",
    "printed_page",
    "role",
    "subject",
    "reference_object",
    "expression",
    "reason",
]
QUERY = f"""
    SELECT id, source_id, printed_page, role, subject, reference_object, expression,
           value_exact, status, unit
    FROM catalogue
    WHERE quantity = 'angular_separation' AND (source_id IN {LOGS} OR source_id = ?)
    ORDER BY source_id, CAST(printed_page AS INTEGER), source_line_number, id
"""


def fixed(name):
    """Whether a name is that of a fixed star: it is given and names no body that moves."""
    if not name:
        return False
    low = f" {name.lower()} "
    return not any(f" {body} " in low for body in BODIES)


def star(name):
    """The Hipparcos number of a star on the list, or nothing."""
    return NAMES.get(name)


def period(day):
    """Whether a date falls before Tycho's years on Hven, in them, or after them."""
    if day < ARRIVAL:
        return "before Hven"
    return "Hven" if day < DEPARTURE else "after Hven"


def ends(subject, reference):
    """The two stars of a distance in the order of their Hipparcos numbers."""
    found = sorted([(star(subject), subject), (star(reference), reference)])
    (first_hip, first), (second_hip, second) = found
    return {
        "first": first,
        "second": second,
        "first_hip": first_hip,
        "second_hip": second_hip,
        "pair": f"{MODERN[first_hip]}, {MODERN[second_hip]}",
    }


def select(db):
    """The log readings, the printed distances, and every other star-to-star distance."""
    rows, printed, excluded = [], [], []
    for found in db.execute(QUERY, (BOOK,)):
        identifier, source, page, role, subject, reference, expression, value, status, unit = found
        if not (fixed(subject) and fixed(reference)):
            continue
        in_book = source == BOOK
        if in_book and not (page and PAGES[0] <= int(page) <= PAGES[1]):
            continue
        base = {
            "id": identifier,
            "source_id": source,
            "printed_page": page,
            "role": role,
            "expression": clean(expression),
        }
        when = None
        if status != "exact" or unit != "arcsecond":
            reason = "value is not exact"
        elif not in_book and role not in ROLES:
            reason = "quoted, reduced, or expected value"
        elif star(subject) is None or star(reference) is None:
            reason = "star not on the list"
        elif star(subject) == star(reference):
            reason = "both names are one star"
        elif in_book:
            reason = None
        else:
            when, _daypart, _calendar, problem = date_claim(db, identifier)
            reason = None if when else f"no single complete date claim: {problem}"
        if reason:
            excluded.append(
                base | {"subject": subject, "reference_object": reference, "reason": reason}
            )
            continue
        line = (
            base | ends(subject, reference) | {"separation_arcseconds_exact": str(Fraction(value))}
        )
        if in_book:
            printed.append(line)
        else:
            rows.append(line | {"julian_date": when.isoformat(), "period": period(when)})
    return rows, printed, excluded


def main():
    with closing(sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)) as db:
        rows, printed, excluded = select(db)
    write(HERE / "star-distances-readings.csv", ROW_FIELDS, rows)
    write(HERE / "star-distances-printed.csv", PRINTED_FIELDS, printed)
    write(HERE / "star-distances-excluded.csv", EXCLUDED_FIELDS, excluded)
    reasons = {}
    for row in excluded:
        key = (row["source_id"] == BOOK, row["reason"].split(":")[0])
        reasons[key] = reasons.get(key, 0) + 1
    print(f"{len(rows)} log readings, {len(printed)} printed distances, {len(excluded)} left out")
    for (in_book, reason), count in sorted(reasons.items()):
        print(f"  {'book' if in_book else 'logs'}: {count} {reason}")


if __name__ == "__main__":
    main()
