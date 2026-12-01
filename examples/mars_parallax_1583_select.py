"""Select Tycho's Mars-to-star distances of the opposition of 1582 and 1583.

Opera Omnia X pp. 174 to 178 and 242 to 251 hold the observations of Mars from
November 1582 to June 1583. On many nights the same star was measured from Mars
low in the east, near the meridian, and low in the west, and the log says why:
"the distance compared morning and evening will show the parallax of Mars"
(p. 244). This script selects those distances from the released catalog:

    ./scripts/download-catalog downloads
    python examples/mars_parallax_1583_select.py downloads/tychonides.sqlite

The rules are fixed here and use no ephemeris or expected value.

1. A candidate is an exact distance of Mars from a star on those pages, with
   the role of a recorded or repeated reading.
2. It needs one complete date claim.
3. Its star must be one of four with traditional names: the bright foot of
   Erichthonius that the log places in the horn of Taurus (Beta Tauri), the
   heart of Leo (Regulus), and the upper and lower heads of Gemini (Castor and
   Pollux). A foot of Erichthonius without a qualifier is the bright one. The
   log names the upper foot as such where it measures it (p. 178).
4. It needs the exact printed clock of its source group, with its hour. Many
   rows print minutes alone under an hour printed above. Such a row takes the
   hour the catalog carries down for it, and is left out when the catalog
   carries none.
5. The page must fix the origin of the clock. An entry marked evening or after
   noon counts from noon. An entry marked morning or after midnight counts from
   midnight and belongs to the night that began the day before. A morning clock
   of twelve hours or more counts from the noon before, as the dial shows
   twelve hours. An unmarked entry takes its origin from the words of its page,
   listed in SESSIONS, and belongs to the night of its labeled date. January 17
   has clocks between 5 and 6 both in the evening (p. 243) and in the run toward
   the west before dawn (p. 244), so each session names its printed pages.
6. The readings of a night fall into sessions. A session ends when more than
   two hours pass without a reading that meets rules 1 to 5.
7. A star enters on a night when it was measured in at least two sessions.

The altitudes of Mars that the log gives with a clock on the selected nights
are written to a third file, under rules 2, 4, and 5. The study uses them to
check the clocks.

mars-parallax-1583-stars.csv gives the four stars from the Hipparcos new
reduction (van Leeuwen 2007, VizieR catalog I/311/hip2), by Hipparcos number:
RArad, DErad, pmRA, and pmDE. The catalog gives positions in the ICRS at epoch
1991.25. The file moves each to J2000 by 8.75 years of its proper motion, the
right ascension by pmRA / cos(declination). For Regulus this gives the row that
the 1587 study has from SIMBAD.
"""

import argparse
import json
import sqlite3
from collections import defaultdict
from datetime import date, timedelta
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

from mars_model import FROM_NOON
from mars_parallax_select import clock
from mars_select import clean, date_claim, write

HERE = Path(__file__).parent
SOURCE = "tycho-oo-10"
PAGES = ((174, 178), (242, 251))
STARS = {  # The catalog's name for each star and its Hipparcos number.
    "foot of Erichthonius": 25428,
    "foot of Erichthonius in horn of Taurus": 25428,
    "brighter foot of Erichthonius": 25428,
    "lower foot of Erichthonius": 25428,
    "lower foot of Erichthonius shared with horn of Taurus": 25428,
    "heart of Leo": 49669,
    "upper head of Gemini": 36850,
    "northern head of Gemini": 36850,
    "preceding head of Gemini": 36850,
    "lower head of Gemini": 37826,
    "southern head of Gemini": 37826,
}
FROM_MIDNIGHT = {"morning", "after_midnight"}
SESSIONS = (  # Labeled date, printed pages, first and last clock hour, origin, and the words.
    (
        date(1582, 11, 23),
        (174, 174),
        8,
        11,
        "noon",
        "Mars in the eastern 90th degree at 10 28 50, and on the meridian at 3 20 8 "
        "under the next heading, DIE 24 NOUEMBRIS, MANE",
    ),
    (
        date(1582, 12, 26),
        (176, 176),
        7,
        9,
        "noon",
        "Mars in the 90th degree at hora 7 M. 28, and on the meridian at H. 0 12′ 10″ "
        "under the next heading, DIE 27 DECEMBRIS, MANE",
    ),
    (date(1583, 1, 17), (243, 243), 5, 8, "noon", "eadem veſperi"),
    (
        date(1583, 1, 17),
        (243, 244),
        10,
        13,
        "noon",
        "after ♂ crossed the meridian at hour 10, minute 3: when ♂ was near the top of the sky",
    ),
    (
        date(1583, 1, 17),
        (244, 244),
        2,
        6,
        "midnight",
        "when ♂ was near the 90th degree toward the west",
    ),
    (date(1583, 2, 6), (247, 247), 5, 11, "noon", "Ad veſperas diej 6 Feb."),
)
GAP_HOURS = 2
NAMES = ("first", "second", "third", "fourth", "fifth", "sixth")
ROLES = ("recorded_reading", "repeated_reading")
FIELDS = [
    "id",
    "printed_page",
    "julian_date",
    "daypart",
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
EXCLUDED_FIELDS = ["id", "printed_page", "julian_date", "star", "expression", "reason"]
ALTITUDE_FIELDS = [
    "id",
    "printed_page",
    "julian_date",
    "daypart",
    "night",
    "clock_origin",
    "origin_basis",
    "expression",
    "altitude_arcseconds_exact",
    "clock_expression",
    "clock_seconds",
]
CONTEXTS = """SELECT x.value_json FROM quantity_contexts q JOIN contexts x
    ON x.context_id = q.context_id AND x.scope_id = q.scope_id WHERE q.id = ?"""
QUANTITIES = """SELECT id, printed_page, reference_object, expression, value_exact, event_id
    FROM catalogue
    WHERE source_id = ? AND printed_page BETWEEN ? AND ? AND subject = 'Mars'
      AND quantity = ? AND status = 'exact' AND unit = 'arcsecond'
      AND role IN ('recorded_reading', 'repeated_reading')
    ORDER BY printed_page, id"""


def carried(db, identifier):
    """Seconds of a clock whose hour the catalog carries down from the row above."""
    for (value,) in db.execute(CONTEXTS, (identifier,)):
        data = json.loads(value)
        if data.get("record_type") == "clock_hour_from_same_source_sequence":
            return data.get("full_contextual_seconds", "")
    return ""


def origin(day, daypart, seconds, page):
    """Night of a reading, the origin of its clock, and the basis, or nothing when unfixed."""
    hours = Fraction(seconds) / 3600
    if daypart in FROM_MIDNIGHT:
        start = "noon" if hours >= 12 else "midnight"
        return day - timedelta(days=1), start, "date claim: " + daypart
    if daypart and daypart in FROM_NOON:
        return day, "noon", "date claim: " + daypart
    for night, pages, first, last, start, words in SESSIONS:
        if not daypart and day == night and pages[0] <= page <= pages[1] and first <= hours < last:
            return day, start, words
    return None, "", ""


def into_night(start, seconds):
    """Hours after the noon on which the night began."""
    return (0 if start == "noon" else 12) + float(Fraction(seconds)) / 3600


def sessions(hours):
    """Name of the session of each reading of a night, from its hours into the night."""
    order = sorted(range(len(hours)), key=hours.__getitem__)
    names, index = [""] * len(hours), 0
    for before, after in pairwise([None, *order]):
        if before is not None and hours[after] - hours[before] > GAP_HOURS:
            index += 1
        names[after] = NAMES[index]
    return names


def timed(db, identifier, event, page):
    """Date, clock, and origin of a quantity, with the reason it fails when it does."""
    day, daypart, _calendar, reason = date_claim(db, identifier)
    printed, seconds = clock(db, event) if event else ("", "")
    seconds = carried(db, identifier) or seconds
    night, start, basis = (None, "", "")
    if reason:
        reason = "no single complete date"
    elif not seconds:
        reason = "no exact printed clock"
    elif Fraction(seconds) < 3600:
        reason = "hour of the clock not printed with the reading"
    else:
        night, start, basis = origin(day, daypart, seconds, page)
        if not start:
            reason = "clock origin not printed"
    return {
        "julian_date": day or "",
        "daypart": daypart or "",
        "night": night or "",
        "clock_origin": start,
        "origin_basis": basis,
        "clock_expression": printed,
        "clock_seconds": seconds,
        "reason": reason,
    }


def candidates(db, quantity):
    for first, last in PAGES:
        yield from db.execute(QUANTITIES, (SOURCE, first, last, quantity))


def order(row):
    return (
        row["night"],
        into_night(row["clock_origin"], row["clock_seconds"]),
        row["id"],
    )


def select(db, stars=STARS):
    kept, excluded = [], []
    for identifier, page, star, expression, value, event in candidates(db, "angular_separation"):
        row = {
            "id": identifier,
            "printed_page": page,
            "star": star or "",
            "hip": stars.get(star, ""),
            "expression": clean(expression),
            "separation_arcseconds_exact": value,
            "event_id": event or "",
            **timed(db, identifier, event, page),
        }
        if row["reason"] != "no single complete date" and star not in stars:
            row["reason"] = "not one of the four stars"
        (excluded if row["reason"] else kept).append(row)
    nights = defaultdict(list)
    for row in kept:
        nights[row["night"]].append(row)
    selected = []
    for rows in nights.values():
        hours = [into_night(row["clock_origin"], row["clock_seconds"]) for row in rows]
        held = defaultdict(set)
        for row, name in zip(rows, sessions(hours), strict=True):
            row["session"] = name
            held[row["hip"]].add(name)
        for row in rows:
            if len(held[row["hip"]]) < 2:
                row["reason"] = "star not measured in two sessions of the night"
                excluded.append(row)
            else:
                selected.append(row)
    selected.sort(key=order)
    excluded.sort(key=lambda row: (row["printed_page"], row["id"]))
    chosen = {row["night"] for row in selected}
    altitudes = []
    for identifier, page, _star, expression, value, event in candidates(db, "altitude"):
        row = {
            "id": identifier,
            "printed_page": page,
            "expression": clean(expression),
            "altitude_arcseconds_exact": value,
            **timed(db, identifier, event, page),
        }
        if not row["reason"] and row["night"] in chosen:
            altitudes.append(row)
    altitudes.sort(key=order)
    return selected, excluded, altitudes


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("catalog", type=Path, help="path to tychonides.sqlite")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    db = sqlite3.connect(f"file:{args.catalog}?mode=ro", uri=True)
    selected, excluded, altitudes = select(db)
    args.output.mkdir(parents=True, exist_ok=True)
    write(args.output / "mars-parallax-1583-readings.csv", FIELDS, selected)
    write(args.output / "mars-parallax-1583-excluded.csv", EXCLUDED_FIELDS, excluded)
    write(args.output / "mars-parallax-1583-altitudes.csv", ALTITUDE_FIELDS, altitudes)
    nights = sorted({str(row["night"]) for row in selected})
    print(f"{len(selected)} distances selected on {len(nights)} nights, {len(excluded)} left out")
    print(f"{len(altitudes)} altitudes of Mars with clocks on those nights")
    print(" ".join(nights))


if __name__ == "__main__":
    main()
