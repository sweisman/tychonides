"""Select every meridian altitude of the Sun in Tycho's logs.

The study of the Sun through the year takes each noon altitude that the logs
hold, in any month. The rule reads no value. A reading is taken when all of
these hold:

1. It is an exact altitude of the Sun in the observation logs, with the role
   of a recorded or repeated reading.
2. It has a single complete date, no later than 1596. Tycho left Hven in 1597,
   and a later altitude belongs to another latitude.
3. It has one observation label, and the label names the meridian.

Every other dated altitude of the Sun through 1596 is listed with the reason
it was left out:

    ./scripts/download-catalog downloads
    python examples/sun_year_select.py downloads/tychonides.sqlite

The script rewrites sun-year-altitudes.csv and sun-year-altitudes-excluded.csv
beside it. The column named season holds the month. No ephemeris or expected
value is consulted.
"""

import argparse
import sqlite3
from pathlib import Path

from mars_select import write
from solstice_select import EXCLUDED_FIELDS, FIELDS
from solstice_select import select as select_windows

HERE = Path(__file__).parent
LAST_YEAR = 1596  # The last whole year Tycho spent on Hven.
MONTHS = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)


def month(when):
    """The month of a Julian-calendar date in the years on Hven, and nothing after them."""
    return MONTHS[when.month - 1] if when.year <= LAST_YEAR else None


def select(db):
    """Selected readings, and the other dated altitudes of the Sun grouped by reason."""
    return select_windows(db, month)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("catalog", type=Path, help="path to tychonides.sqlite")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    db = sqlite3.connect(f"file:{args.catalog}?mode=ro", uri=True)
    rows, excluded = select(db)
    args.output.mkdir(parents=True, exist_ok=True)
    write(args.output / "sun-year-altitudes.csv", FIELDS, rows)
    write(args.output / "sun-year-altitudes-excluded.csv", EXCLUDED_FIELDS, excluded)
    days = {row["julian_date"] for row in rows}
    left = sum(row["readings"] for row in excluded)
    print(f"{len(rows)} readings on {len(days)} days; {left} other altitudes left out")


if __name__ == "__main__":
    main()
