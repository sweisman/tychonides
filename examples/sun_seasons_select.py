"""Select Tycho's meridian altitudes of the Sun near the four places of his solar theory.

Tycho built his theory of the Sun from the times at which it reached four
places: the two equinoxes, 15° of Taurus, and 15° of Leo. This script takes the
noon altitudes that his logs hold near each of them. The rule reads no value.
A reading is taken when all of these hold:

1. It is an exact altitude of the Sun in the observation logs, with the role
   of a recorded or repeated reading.
2. It has a single complete date, and that date falls within ten days of
   March 10, April 25, July 28, or September 13 in the Julian calendar.
3. It has one observation label, and the label names the meridian.

Every other dated altitude of the Sun in the four windows is listed with the
reason it was left out:

    ./scripts/download-catalog downloads
    python examples/sun_seasons_select.py downloads/tychonides.sqlite

The script rewrites sun-seasons-altitudes.csv and
sun-seasons-altitudes-excluded.csv beside it. The column named season holds
the place. No ephemeris or expected value is consulted.
"""

import argparse
import sqlite3
from datetime import date
from pathlib import Path

from mars_select import write
from solstice_select import EXCLUDED_FIELDS, FIELDS, WINDOW_DAYS
from solstice_select import select as select_windows

HERE = Path(__file__).parent
PLACES = {  # Julian-calendar month and day near which the Sun reached each place.
    "vernal equinox": (3, 10),
    "15 Taurus": (4, 25),
    "15 Leo": (7, 28),
    "autumnal equinox": (9, 13),
}


def place(when):
    """The place whose window holds a Julian-calendar date, if any."""
    for name, (month, day) in PLACES.items():
        if abs((when - date(when.year, month, day)).days) <= WINDOW_DAYS:
            return name
    return None


def select(db):
    """Selected readings, and the other dated altitudes of the windows grouped by reason."""
    return select_windows(db, place)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("catalog", type=Path, help="path to tychonides.sqlite")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    db = sqlite3.connect(f"file:{args.catalog}?mode=ro", uri=True)
    rows, excluded = select(db)
    args.output.mkdir(parents=True, exist_ok=True)
    write(args.output / "sun-seasons-altitudes.csv", FIELDS, rows)
    write(args.output / "sun-seasons-altitudes-excluded.csv", EXCLUDED_FIELDS, excluded)
    days = {row["julian_date"] for row in rows}
    left = sum(row["readings"] for row in excluded)
    print(f"{len(rows)} readings on {len(days)} days; {left} other altitudes left out")


if __name__ == "__main__":
    main()
