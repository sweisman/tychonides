"""Select what the Progymnasmata prints for the zero point of Tycho's right ascensions.

    python examples/zero_point_select.py tychonides.sqlite

The catalog is the unpacked SQLite database of release 1.4.6. Four input files
are written beside this script, each by a rule that uses no modern value:

- zero-point-results.csv: the fifteen right ascensions of the bright star of
  Aries in the table of p. 193, in the order of the cases the table numbers,
  with the dates the table reports for each case.
- zero-point-stars.csv: the right ascension and declination of the nine
  reference stars in the table of p. 204.
- zero-point-circuits.csv: the differences of right ascension on the pages
  where the book sums each circuit (pp. 197, 200, and 203), in order around the
  circle from the bright star of Aries. Each takes the distance last printed
  between its two stars at or before the page where the difference first
  appears, and any other value printed for that distance on pp. 195 to 203.
- zero-point-sun.csv: the Sun's place from Tycho's tables at each daytime
  distance of Venus from the Sun on pp. 157 to 192. A daytime observation is
  one whose event records an altitude of the Sun. Observations and places are
  paired in page order, the place standing on the observation's page or the
  next. A place that the catalog marks as apparent, which Tycho has lowered by
  his parallax, is not the place from his tables and is left out. The first
  three investigations rest on one daytime observation each and the other
  twelve on two. The sign is the one the text names. Where the edition leaves
  it unsettled, it is the sign under which the place gives the right ascension
  of the Sun printed on the same page.
"""

import json
import sqlite3
import sys
from contextlib import closing
from fractions import Fraction
from pathlib import Path

import numpy as np
from mars_select import clean, date_claim, write
from star_distances_select import BOOK, MODERN, NAMES

HERE = Path(__file__).resolve().parent
STAR = "bright star of Aries"
RESULTS = 193  # The table of the fifteen results.
TABLE = 204  # The table of the nine reference stars.
SUMS = {"four": 197, "six": 200, "eight": 203}  # The page where each circuit is summed.
CIRCUITS = (195, 203)
DAYS = (157, 192)  # The pages of the fifteen investigations.
SINGLE = 3  # Investigations that rest on one daytime observation.
TYCHO_OBLIQUITY = 23 + 31.5 / 60  # Degrees: his greatest declination of the Sun.
SIGNS = (
    ("Aries", "♈"),
    ("Taurus", "♉"),
    ("Gemini", "♊"),
    ("Cancer", "♋"),
    ("Leo", "♌"),
    ("Virgo", "♍"),
    ("Libra", "♎"),
    ("Scorpio", "♏"),
    ("Sagittarius", "♐"),
    ("Capricorn", "♑"),
    ("Aquarius", "♒"),
    ("Pisces", "♓"),
)
FROM_NOON = ("after_noon",)
FROM_MIDNIGHT = ("morning", "before_noon", "after_midnight")
NUMERALS = {"I": 1, "V": 5, "X": 10}
FIELDS = {
    "results": [
        "investigation",
        "case",
        "id",
        "printed_page",
        "expression",
        "right_ascension_arcseconds_exact",
        "primary_date",
        "reciprocal_date",
    ],
    "stars": [
        "hip",
        "designation",
        "name",
        "printed_page",
        "right_ascension_id",
        "right_ascension",
        "right_ascension_arcseconds_exact",
        "declination_id",
        "declination",
        "declination_arcseconds_exact",
    ],
    "circuits": [
        "circuit",
        "leg",
        "from",
        "to",
        "from_hip",
        "to_hip",
        "angle_ids",
        "angle_page",
        "first_page",
        "angle",
        "angle_arcseconds_exact",
        "distance_id",
        "distance_page",
        "distance",
        "distance_arcseconds_exact",
        "other_distance",
        "other_distance_page",
        "other_distance_arcseconds_exact",
    ],
    "sun": [
        "investigation",
        "observation",
        "id",
        "printed_page",
        "clock_id",
        "clock_page",
        "julian_date",
        "table_date",
        "daypart",
        "clock",
        "clock_seconds",
        "expression",
        "sign",
        "sign_from",
        "tycho_longitude_degrees",
        "printed_right_ascension",
        "printed_right_ascension_arcseconds_exact",
    ],
}


def roman(text):
    """The number of a case, whether its numeral is written IV or IIII."""
    values = [NUMERALS[letter] for letter in text]
    return sum(
        -value if later and value < max(later) else value
        for value, later in ((value, values[place + 1 :]) for place, value in enumerate(values))
    )


def sign_of(expression):
    """The place among the twelve signs of the one sign an expression names, or nothing."""
    found = {
        place
        for place, (name, symbol) in enumerate(SIGNS)
        if name in expression or symbol in expression
    }
    return found.pop() if len(found) == 1 else None


def ascension(longitude, latitude, obliquity):
    """Right ascension in degrees of a place given by ecliptic longitude and latitude."""
    lon, lat, tilt = (np.deg2rad(value) for value in (longitude, latitude, obliquity))
    east = np.sin(lon) * np.cos(tilt) - np.tan(lat) * np.sin(tilt)
    return float(np.rad2deg(np.arctan2(east, np.cos(lon))) % 360)


def sign_from_ascension(degrees, printed, limit=0.5):
    """The one sign under which a place gives a printed right ascension of the Sun, or nothing."""
    found = [
        place
        for place in range(12)
        if abs((ascension(30 * place + degrees, 0.0, TYCHO_OBLIQUITY) - printed + 180) % 360 - 180)
        < limit
    ]
    return found[0] if len(found) == 1 else None


def hours(daypart, seconds):
    """Hours after the midnight that opens the labeled date."""
    if daypart in FROM_NOON:
        return 12 + float(Fraction(seconds)) / 3600
    if daypart in FROM_MIDNIGHT:
        return float(Fraction(seconds)) / 3600
    raise ValueError(f"no rule for the part of the day {daypart!r}")


def notes(db, identifier):
    """Every note of the catalog on what a value means and where it stands."""
    found = db.execute(
        """SELECT x.value_json FROM quantity_contexts q JOIN contexts x
           ON x.context_id = q.context_id AND x.scope_id = q.scope_id
           WHERE q.id = ? AND x.kind = 'source_observation_context'""",
        (identifier,),
    )
    return [json.loads(value) for (value,) in found]


def iso(day):
    return f"{day['year']:04d}-{day['month']:02d}-{day['day']:02d}"


def results(db):
    found = db.execute(
        """SELECT id, printed_page, expression, value_exact FROM catalogue
           WHERE source_id = ? AND printed_page = ? AND quantity = 'right_ascension'
           AND subject = ? AND status = 'exact' ORDER BY id""",
        (BOOK, str(RESULTS), STAR),
    ).fetchall()
    rows = []
    for identifier, page, expression, value in found:
        for note in notes(db, identifier):
            if "case_as_printed" not in note:
                continue
            days = {day["witness"]: iso(day) for day in note["reported_observing_dates"]}
            rows.append(
                {
                    "investigation": roman(note["case_as_printed"]),
                    "case": note["case_as_printed"],
                    "id": identifier,
                    "printed_page": page,
                    "expression": clean(expression),
                    "right_ascension_arcseconds_exact": str(Fraction(value)),
                    "primary_date": days["primary"],
                    "reciprocal_date": days.get("reciprocal", ""),
                }
            )
    return sorted(rows, key=lambda row: row["investigation"])


def stars(db):
    found = db.execute(
        """SELECT id, quantity, subject, expression, value_exact, signed_value_exact FROM catalogue
           WHERE source_id = ? AND printed_page = ? AND status = 'exact'
           AND quantity IN ('right_ascension', 'declination') AND reference_object IS NULL
           ORDER BY id""",
        (BOOK, str(TABLE)),
    ).fetchall()
    rows = {}
    for identifier, quantity, subject, expression, value, signed in found:
        hip = NAMES.get(subject)
        if hip is None:
            continue
        row = rows.setdefault(
            hip,
            {"hip": hip, "designation": MODERN[hip], "name": subject, "printed_page": str(TABLE)},
        )
        if f"{quantity}_id" in row:
            raise ValueError(f"two values of the {quantity} of {subject} on p. {TABLE}")
        row[f"{quantity}_id"] = identifier
        row[quantity] = clean(expression)
        row[f"{quantity}_arcseconds_exact"] = str(Fraction(signed if signed else value))
    return sorted(rows.values(), key=lambda row: Fraction(row["right_ascension_arcseconds_exact"]))


def distances(db):
    """Every exact distance between two reference stars on the pages of the circuits."""
    found = db.execute(
        """SELECT id, printed_page, subject, reference_object, expression, value_exact
           FROM catalogue WHERE source_id = ? AND quantity = 'angular_separation'
           AND status = 'exact' AND CAST(printed_page AS INTEGER) BETWEEN ? AND ?
           ORDER BY CAST(printed_page AS INTEGER), id""",
        (BOOK, *CIRCUITS),
    ).fetchall()
    kept = {}
    for identifier, page, subject, reference, expression, value in found:
        if NAMES.get(subject) is None or NAMES.get(reference) is None:
            continue
        pair = frozenset((NAMES[subject], NAMES[reference]))
        kept.setdefault(pair, []).append(
            (int(page), identifier, clean(expression), Fraction(value))
        )
    return kept


def circuits(db):
    angles = db.execute(
        """SELECT id, printed_page, subject, reference_object, expression, value_exact
           FROM catalogue WHERE source_id = ? AND quantity = 'right_ascension_difference'
           AND status = 'exact' AND CAST(printed_page AS INTEGER) BETWEEN ? AND ?
           ORDER BY CAST(printed_page AS INTEGER), id""",
        (BOOK, *CIRCUITS),
    ).fetchall()
    apart = distances(db)
    rows, opening = [], CIRCUITS[0]
    for circuit, closing_page in SUMS.items():
        legs = {}
        for identifier, page, subject, reference, expression, value in angles:
            if int(page) != closing_page:
                continue
            leg = legs.setdefault(subject, {"to": reference, "ids": [], "values": set()})
            if leg["to"] != reference:
                raise ValueError(f"two differences from {subject} on p. {closing_page}")
            leg["ids"].append(identifier)
            leg["values"].add(Fraction(value))
            leg["angle"] = clean(expression)
        here, order = STAR, []
        while len(order) < len(legs):
            order.append(here)
            here = legs[here]["to"]
        if here != STAR:
            raise ValueError(f"the {circuit}-star circuit does not return to {STAR}")
        for place, start in enumerate(order, 1):
            leg = legs[start]
            if len(leg["values"]) != 1:
                raise ValueError(f"two values from {start} on p. {closing_page}")
            first = min(
                int(page)
                for _identifier, page, subject, reference, _expression, _value in angles
                if (subject, reference) == (start, leg["to"]) and opening <= int(page)
            )
            pair = frozenset((NAMES[start], NAMES[leg["to"]]))
            before = [found for found in apart[pair] if opening <= found[0] <= first]
            last = max(found[0] for found in before)
            used = {found[3] for found in before if found[0] == last}
            if len(used) != 1:
                raise ValueError(f"two distances from {start} on p. {last}")
            page, identifier, expression, value = next(
                found for found in before if found[0] == last
            )
            others = {found[3]: found for found in reversed(apart[pair]) if found[3] != value}
            if len(others) > 1:
                raise ValueError(f"more than two distances from {start} to {leg['to']}")
            other = next(iter(others.values()), None)
            rows.append(
                {
                    "circuit": circuit,
                    "leg": place,
                    "from": start,
                    "to": leg["to"],
                    "from_hip": NAMES[start],
                    "to_hip": NAMES[leg["to"]],
                    "angle_ids": "; ".join(leg["ids"]),
                    "angle_page": closing_page,
                    "first_page": first,
                    "angle": leg["angle"],
                    "angle_arcseconds_exact": str(leg["values"].pop()),
                    "distance_id": identifier,
                    "distance_page": page,
                    "distance": expression,
                    "distance_arcseconds_exact": str(value),
                    "other_distance": other[2] if other else "",
                    "other_distance_page": other[0] if other else "",
                    "other_distance_arcseconds_exact": str(other[3]) if other else "",
                }
            )
        opening = closing_page
    return rows


def sun(db, cases):
    low, high = DAYS
    by_day = {
        event
        for (event,) in db.execute(
            """SELECT DISTINCT event_id FROM catalogue WHERE source_id = ? AND subject = 'Sun'
               AND quantity = 'altitude' AND CAST(printed_page AS INTEGER) BETWEEN ? AND ?""",
            (BOOK, low, high),
        )
    }
    clocks = [
        found
        for found in db.execute(
            """SELECT id, printed_page, expression, value_exact, event_id FROM catalogue
               WHERE source_id = ? AND quantity = 'recorded_clock' AND status = 'exact'
               AND CAST(printed_page AS INTEGER) BETWEEN ? AND ?
               ORDER BY CAST(printed_page AS INTEGER), id""",
            (BOOK, low, high),
        )
        if found[4] in by_day
    ]
    places = [
        found
        for found in db.execute(
            """SELECT id, printed_page, expression, value_exact FROM catalogue
               WHERE source_id = ? AND subject = 'Sun' AND quantity = 'ecliptic_longitude'
               AND reference_object IS NULL AND status = 'exact'
               AND CAST(printed_page AS INTEGER) BETWEEN ? AND ?
               ORDER BY CAST(printed_page AS INTEGER), id""",
            (BOOK, low, high),
        )
        if not any("apparent" in note.get("meaning", "").lower() for note in notes(db, found[0]))
    ]
    ascensions = {
        int(page): (clean(expression), Fraction(value))
        for page, expression, value in db.execute(
            """SELECT printed_page, expression, value_exact FROM catalogue
               WHERE source_id = ? AND subject = 'Sun' AND quantity = 'right_ascension'
               AND reference_object IS NULL AND status = 'exact'
               AND CAST(printed_page AS INTEGER) BETWEEN ? AND ?""",
            (BOOK, low, high),
        )
    }
    if len(clocks) != len(places):
        raise ValueError(f"{len(clocks)} daytime observations and {len(places)} places of the Sun")
    rows = []
    for count, (clock, place) in enumerate(zip(clocks, places, strict=True)):
        clock_id, clock_page, clock_text, seconds, _event = clock
        identifier, page, expression, value = place
        if int(page) - int(clock_page) not in (0, 1):
            raise ValueError(f"the place of p. {page} does not follow the clock of p. {clock_page}")
        investigation, observation = (count + 1, 1) if count < SINGLE else divmod(count - SINGLE, 2)
        if count >= SINGLE:
            investigation, observation = investigation + SINGLE + 1, observation + 1
        when, daypart, _calendar, problem = date_claim(db, clock_id)
        if not when:
            raise ValueError(f"no single date for the clock of p. {clock_page}: {problem}")
        degrees = float(Fraction(value)) / 3600
        printed = ascensions.get(int(page))
        sign, basis = sign_of(expression), "the text"
        if sign is None and printed:
            sign, basis = (
                sign_from_ascension(degrees, float(printed[1]) / 3600),
                "the printed right ascension",
            )
        if sign is None:
            raise ValueError(f"no sign for the place of the Sun on p. {page}")
        case = cases[investigation - 1]
        rows.append(
            {
                "investigation": investigation,
                "observation": observation,
                "id": identifier,
                "printed_page": page,
                "clock_id": clock_id,
                "clock_page": clock_page,
                "julian_date": when.isoformat(),
                "table_date": case["primary_date" if observation == 1 else "reciprocal_date"],
                "daypart": daypart,
                "clock": clean(clock_text),
                "clock_seconds": str(Fraction(seconds)),
                "expression": clean(expression),
                "sign": SIGNS[sign][0],
                "sign_from": basis,
                "tycho_longitude_degrees": f"{30 * sign + degrees:.7f}",
                "printed_right_ascension": printed[0] if printed else "",
                "printed_right_ascension_arcseconds_exact": str(printed[1]) if printed else "",
            }
        )
    return rows


def select(db):
    """The fifteen results, the nine reference stars, the circuits, and the Sun's places."""
    cases = results(db)
    return {"results": cases, "stars": stars(db), "circuits": circuits(db), "sun": sun(db, cases)}


def main():
    with closing(sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)) as db:
        found = select(db)
    for name, rows in found.items():
        write(HERE / f"zero-point-{name}.csv", FIELDS[name], rows)
    print(", ".join(f"{len(rows)} {name}" for name, rows in found.items()))


if __name__ == "__main__":
    main()
