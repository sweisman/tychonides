"""Select the meridian altitudes of named fixed stars in Tycho's logs.

A star on the meridian stands at an altitude fixed by its declination and by
the latitude of the observer, with no clock involved. The rule reads no value.
A reading is taken when all of these hold:

1. It is an exact altitude in the observation logs, with the role of a
   recorded or repeated reading, and its subject is a fixed star.
2. Its heading says that the altitude is on the meridian, or that it is the
   greatest or the least altitude of the star. A heading that says "about the
   meridian" does not.
3. It has a single complete date, no later than 1596. Tycho left Hven in 1597.
4. The star is one of the named stars below. The catalog's subject names it,
   or the row is filed under "fixed star" and its heading names it in full.
   A heading that names another star of the same figure, such as the northern
   eye of Taurus, is not the catalog's star.
5. Its heading does not give the star's altitude in the east or the west
   beside the meridian altitude of another star. Such a heading times one star
   by the other, and the meridian altitude belongs to the second.
6. A reading explicitly attributed to another site belongs to that site.
   The Hven log quotes Copernicus's 1525 altitude of Spica at Frombork.

A heading that says "minimum" is read as the crossing below the pole. Every
other meridian altitude of a fixed star is listed with the reason it was left
out. Most of them stand under a shortened name, such as "the bright" or "the
second", whose star the catalog does not record.

Sirius, Procyon, and Castor are not on the list. Each moves in an orbit about
a companion, so a present-day proper motion does not carry its place back four
centuries.

The instrument is the last one a heading names. "By the steel" is counted
with the steel instrument and "by the revolving" with the revolving quadrant.

    ./scripts/download-catalog downloads
    python examples/meridian_stars_select.py downloads/tychonides.sqlite

The script rewrites meridian-stars-altitudes.csv, meridian-stars-excluded.csv,
and meridian-stars-inputs.csv beside it. The last holds Tycho's statement of
the meridian altitude and declination of Spica and of the altitude of the pole
(Progymnasmata, p. 218). No modern place or expected value is consulted.
"""

import argparse
import collections
import re
import sqlite3
from pathlib import Path

from mars_select import LOGS, clean, date_claim, write
from moon_parallax_select import ITEM, PREFIX, label
from solstice_select import instrument

HERE = Path(__file__).parent
LAST_YEAR = 1596  # The last whole year Tycho spent on Hven.
READINGS = ("recorded_reading", "repeated_reading")
ITEMS = {  # Tycho's statement about Spica (Progymnasmata, p. 218).
    "spica_altitude": "f9d30293f448765a7ead",
    "pole_altitude": "60667f0e87d3cd341eaa",
    "spica_declination": "350ba918637a15c88a1b",
}
ITEM_FIELDS = ["item", "id", "source_id", "printed_page", "expression", "arcseconds_exact"]
OTHERS = {  # Words in a heading that make it another star than the catalog's subject.
    "eye of Taurus": ("northern eye",),
    "Vulture": ("lowest",),
}
SHORT = (  # A heading's short name for an instrument.
    ("by the steel", "steel instrument"),
    ("by the revolving", "revolving quadrant"),
    ("by the quadrant", "quadrant"),
)
BODIES = (
    "Sun",
    "Moon",
    "Venus",
    "Mars",
    "Jupiter",
    "Mercury",
    "Saturn",
    "comet",
    "equator",
    "unassigned",
)
SUBJECTS = {  # The catalog's name for a star and its Hipparcos number.
    "Spica": 65474,
    "heart of Leo": 49669,
    "Regulus": 49669,
    "eye of Taurus": 21421,
    "Aldebaran": 21421,
    "lower head of Gemini": 37826,
    "Arcturus": 69673,
    "heart of Scorpio": 80763,
    "Capella": 24608,
    "left shoulder of Aquarius": 106278,
    "left shoulder of Orion": 25336,
    "tail of Leo": 57632,
    "head of Andromeda": 677,
    "bright star of Aries": 9884,
    "Vindemiatrix": 63608,
    "Vindemiator": 63608,
    "head of Medusa": 14576,
    "mouth of Pegasus": 107315,
    "tail of Cygnus": 102098,
    "Vulture": 97649,
    "Bright star of the Vulture": 97649,
    "Lyra": 91262,
    "breast of Cygnus": 100453,
    "left foot of Orion": 24436,
    "right shoulder of Orion": 27989,
    "bright foot of Gemini": 31681,
    "pole star": 11767,
}
HEADINGS = {  # Words that name a star in full in the heading of a row filed under "fixed star".
    "Arcturus": 69673,
    "Capella": 24608,
    "northern scale-pan of ♎": 74785,
    "left shoulder of Orion": 25336,
    "bright foot of ♊": 31681,
    "head of Andromeda": 677,
    "pole star": 11767,
    "side of Perseus": 15863,
}
HIPPARCOS = {**SUBJECTS, **HEADINGS}
MODERN = {  # Hipparcos number and the modern name of the star.
    65474: "alf Vir",
    49669: "alf Leo",
    21421: "alf Tau",
    37826: "bet Gem",
    69673: "alf Boo",
    80763: "alf Sco",
    24608: "alf Aur",
    106278: "bet Aqr",
    25336: "gam Ori",
    74785: "bet Lib",
    677: "alf And",
    57632: "bet Leo",
    63608: "eps Vir",
    9884: "alf Ari",
    31681: "gam Gem",
    14576: "bet Per",
    107315: "eps Peg",
    102098: "alf Cyg",
    97649: "alf Aql",
    91262: "alf Lyr",
    100453: "gam Cyg",
    24436: "bet Ori",
    27989: "alf Ori",
    11767: "alf UMi",
    15863: "alf Per",
}
ROW_FIELDS = [
    "id",
    "source_id",
    "printed_page",
    "julian_date",
    "role",
    "subject",
    "label",
    "hip",
    "star",
    "culmination",
    "instrument",
    "expression",
    "altitude_arcseconds_exact",
]
EXCLUDED_FIELDS = [
    "source_id",
    "printed_page",
    "julian_date",
    "subject",
    "label",
    "readings",
    "reason",
]
QUERY = f"""SELECT id, source_id, printed_page, role, subject, expression, value_exact
    FROM catalogue
    WHERE source_id IN {LOGS} AND quantity = 'altitude' AND status = 'exact'
    ORDER BY source_id, CAST(printed_page AS INTEGER), source_line_number, id"""


def fixed(subject):
    """Whether a subject of the catalog is a fixed star."""
    return not subject.startswith(BODIES) and "table" not in subject


def on_meridian(heading):
    """Whether a heading places its altitude on the meridian."""
    low = heading.lower()
    if "about the meridian" in low:
        return False
    return any(word in low for word in ("merid", "maxim", "minim"))


def timed(heading):
    """Whether a heading gives a star's altitude in the east or west beside another's crossing."""
    return bool(re.search(r",\s*(east|west)\b", heading.lower()))


def tool(heading):
    """The instrument a heading names: the last one, or both when it joins two."""
    low = heading.lower()
    joined = re.search(r"by the (steel instrument) and the (revolving quadrant)", low)
    if joined:
        return " and ".join(joined.groups())
    found = instrument(heading)
    if found:
        return found
    return next((name for words, name in SHORT if words in low), "")


def culmination(heading):
    """The crossing of the meridian that a heading names: the upper one unless it says minimum."""
    return "lower" if "minim" in heading.lower() else "upper"


def star(subject, heading):
    """The Hipparcos number of the star a row names, or nothing."""
    low = heading.lower()
    if subject in SUBJECTS:
        other = any(words in low for words in OTHERS.get(subject, ()))
        return None if other else SUBJECTS[subject]
    if subject != "fixed star":
        return None
    found = {number for words, number in HEADINGS.items() if words.lower() in low}
    return found.pop() if len(found) == 1 else None


def reason_for(when, problem, role, subject, hip, heading):
    """Why a meridian altitude of a star is left out, or nothing."""
    if "at frombork" in heading.casefold():
        return "quoted observation at Frombork"
    if problem:
        return problem
    if when.year > LAST_YEAR:
        return "after 1596"
    if role not in READINGS:
        return "not an instrument reading"
    if timed(heading):
        return "heading times one star by another"
    if hip is None and subject == "fixed star":
        return "heading does not name the star in full"
    if hip is None:
        return "star not on the list"
    return ""


def printed(db):
    """Tycho's statement about Spica and the pole, each value with its catalog identity."""
    items = []
    for name, suffix in ITEMS.items():
        found = db.execute(ITEM, (PREFIX + suffix,)).fetchone()
        if found is None:
            raise ValueError("The catalog does not hold " + name)
        identifier, source, page, _quantity, expression, _status, exact, _unit = found
        items.append(
            dict(
                zip(
                    ITEM_FIELDS,
                    (name, identifier, source, page, clean(expression), exact),
                    strict=True,
                )
            )
        )
    return items


def select(db):
    """Selected readings, and the other meridian altitudes of stars grouped by reason."""
    rows, excluded = [], collections.Counter()
    for identifier, source, page, role, subject, expression, exact in db.execute(QUERY).fetchall():
        if not fixed(subject):
            continue
        heading = label(db, identifier)
        if not on_meridian(heading):
            continue
        when, _daypart, _calendar, problem = date_claim(db, identifier)
        hip = star(subject, heading)
        reason = reason_for(when, problem, role, subject, hip, heading)
        if reason:
            observed_day = (
                when.isoformat() if when and reason != "quoted observation at Frombork" else ""
            )
            excluded[source, page, observed_day, subject, heading, reason] += 1
            continue
        rows.append(
            {
                "id": identifier,
                "source_id": source,
                "printed_page": page,
                "julian_date": when.isoformat(),
                "role": role,
                "subject": subject,
                "label": heading,
                "hip": hip,
                "star": MODERN[hip],
                "culmination": culmination(heading),
                "instrument": tool(heading),
                "expression": clean(expression),
                "altitude_arcseconds_exact": exact,
            }
        )
    rows.sort(
        key=lambda row: (row["julian_date"], row["source_id"], int(row["printed_page"]), row["id"])
    )
    left = [
        dict(zip(EXCLUDED_FIELDS, (*key[:5], count, key[5]), strict=True))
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
    write(args.output / "meridian-stars-altitudes.csv", ROW_FIELDS, rows)
    write(args.output / "meridian-stars-excluded.csv", EXCLUDED_FIELDS, excluded)
    write(args.output / "meridian-stars-inputs.csv", ITEM_FIELDS, printed(db))
    days = {row["julian_date"] for row in rows}
    stars = {row["hip"] for row in rows}
    print(f"{len(rows)} altitudes of {len(stars)} stars on {len(days)} days")
    reasons = collections.Counter()
    for row in excluded:
        reasons[row["reason"]] += row["readings"]
    for reason, count in reasons.most_common():
        print(f"left out: {count} {reason}")
    for name, count in collections.Counter(row["star"] for row in rows).most_common():
        print(count, name)


if __name__ == "__main__":
    main()
