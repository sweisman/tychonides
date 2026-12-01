"""Select Longomontanus's theory of Mars and the dated longitudes of Mars in Tycho's logs.

The Astronomia Danica gives Mars in the second book of the Theorics (printed
pages 341 to 401): two epicycles for the first inequality, a semidiameter of
the annual orb that changes with the places of the Sun and of Mars, epochs and
motions of the mean longitude, of the apogee, and of the northern node, an
inclination, and three worked examples, for 1587, 1594, and 1613. Each item
names one catalog quantity, chosen by reading the page.

The observations are the dated longitudes of Mars that Tycho's four logs
reduce or adopt. The rules are those of mars_select.py with no window, so
that the rows near an opposition are the rows of the oppositions study:

1. A candidate is an exact Mars ecliptic longitude in the logs whose role is a
   reduction or an adopted value.
2. It needs exactly one complete date claim and a printed zodiac sign. A date
   the catalog labels Gregorian is moved ten days earlier.
3. Every date is kept. A row records the opposition of Longomontanus's table
   whose date lies within 60 days of it, if there is one.
4. On each date the adopted values are used if the log prints any. Otherwise
   every reduction for that date is used. The rows of one date share a weight
   of one.
5. A printed calculation hour and a single signed latitude of the same source
   group are carried with the row.

    ./scripts/download-catalog downloads
    python examples/longomontanus_mars_select.py downloads/tychonides.sqlite

It rewrites longomontanus-mars-observations.csv and
longomontanus-mars-inputs.csv beside this script. No model, ephemeris, or
expected motion of the planet is consulted.
"""

import argparse
import sqlite3
from collections import defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path

import mars_select as ms
from longomontanus_sun_select import ITEM_FIELDS, PREFIX, QUERY, record
from mars_select import write

HERE = Path(__file__).parent
ROW_FIELDS = ms.OBSERVATION_FIELDS
ITEMS = {  # Item name and the catalog quantity that prints it.
    "radius of the first epicycle": "0028b85fb5b24a7e500e",
    "radius of the second epicycle": "c3faaabed4d24654b0e3",
    "least semidiameter of the annual orb, as derived": "782ec9ad5893f9b0f4ea",
    "least semidiameter of the annual orb, as directed": "9ae19b1295f764803e06",
    "greatest inequality of the annual orb from the Sun": "d9d50da793ec74d49b50",
    "mean semidiameter of the annual orb": "9a512d3fc01b19b05c4d",
    "mean longitude at the epoch of Christ": "f0b7db67c0ebe107cc31",
    "apogee at the epoch of Christ": "c5a86baa87ef60e3796b",
    "motion in longitude in a common year": "be27b75811a64f48e680",
    "motion in longitude in 1000 Julian years": "598a51dc233223294a97",
    "motion of the apogee in 1000 Julian years": "dfe9f3d083f8e39913f8",
    "mean longitude at the end of 1600": "b4293cc6d6e5c77e680f",
    "apogee at the end of 1600": "6e5835b45999b745d885",
    "northern node at the epoch of Christ": "e1b0044a0d0d32b5fc93",
    "motion of the northern node in 1000 Julian years": "a7463985d85972b78972",
    "northern node at the end of 1600": "671013ae607e2ea8c50c",
    "inclination": "8730e1842fe7d91762eb",
    "1587: hours after noon": "ef39d3ef143a4ae7acd3",
    "1587: anomaly of the equinox": "59a4023e1834321e1496",
    "1587: inequality of the equinox": "2b14ce07d521c89b7a90",
    "1587: simple motion of the Sun": "0141defcbab0140f9bfa",
    "1587: anomaly of the Sun": "74bfcf992bf218cf0aa5",
    "1587: equation of the Sun": "8f91484c252cf13d0e69",
    "1587: place of the Sun from the mean equinox": "b66fe274af7ac0c4370e",
    "1587: mean longitude of Mars": "dfb52711fd7e2e6bb6b3",
    "1587: anomaly of Mars": "f1098e97ab5d52dccc85",
    "1587: equation of the eccentric": "700a6cb19c902cff3035",
    "1587: distance from the center": "36d0876a92c6c62d4ca6",
    "1587: place on the eccentric": "0c535d2a9c31b165317a",
    "1587: anomaly of the annual orb": "35bede60f12a79bfdac5",
    "1587: addition to the semidiameter": "5c5d6fd81d92ac97f5e8",
    "1587: semidiameter of the annual orb": "ef8f7faa42661dd8c122",
    "1587: equation of the annual orb": "b211606d45339d472587",
    "1587: longitude from the mean equinox": "8a1c89bf3028b5827155",
    "1587: longitude within Libra": "4d3a63e4cb3cb9a8d760",
    "1587: observed longitude within Libra": "0a022695035b5bb48787",
    "1587: northern node": "6d9e64286adc2f68f4d4",
    "1587: latitude by his table": "f40da12e495abca2c032",
    "1587: observed latitude": "1b9d4788e3fdbe99607b",
    "1594: mean longitude from the true equinox": "7141ebce0c3ad5334408",
    "1594: anomaly of Mars": "1a61e6b5b09c3880b41e",
    "1594: equation of the eccentric": "6bb78ddd122124c55b78",
    "1594: place on the eccentric": "e63a7c416685799e6624",
    "1594: place of the Sun within Capricorn": "d9418ff8ec69d285224f",
    "1594: anomaly of the annual orb": "493889082265622e1e8d",
    "1594: distance from the center": "f16104f2365565ed8e10",
    "1594: observed longitude within Aries": "1fb7492a32e3b670ab57",
    "1594: semidiameter of the annual orb from the observation": "e7f7da51699b96a55138",
    "1613: mean longitude from the true equinox": "e44b4f6b3db2d337f9fb",
    "1613: anomaly of Mars": "8b84c9d8c7d3affbeeee",
    "1613: place of the Sun": "2932d8c7a73ac0414a73",
    "1613: true anomaly of the Sun": "e01a5233f9cc0a0ac020",
    "1613: equation of the eccentric": "f22df6fd513e16f8058a",
    "1613: place on the eccentric": "ffba228c8d0285f21da1",
    "1613: distance from the center": "c713f919e41fce7972ad",
    "1613: semidiameter of the annual orb": "4a3ded6f4ace846b08e6",
    "1613: equation of the annual orb": "1b1b4692d3c97a0c3700",
    "1613: longitude within Cancer": "ced65d6c1ff2f2577ba6",
    "1613: observed longitude within Cancer": "cc0514bfa58d0d9bed4d",
}


def observations(db):
    """Every dated longitude of Mars in the logs, by rules 1 to 5."""
    table = ms.oppositions(db)
    centers = {row["number"]: date(row["year"], row["month"], row["day"]) for row in table}
    chosen, undated, unsigned = defaultdict(list), 0, 0
    for row in ms.candidates(db):
        when, daypart, calendar, reason = ms.date_claim(db, row["longitude_id"])
        if reason:
            undated += 1
        elif row["longitude_degrees_exact"] is None:
            unsigned += 1
        else:
            row["daypart"], row["calendar_label"] = daypart, calendar
            chosen[when].append(row)
    selected = []
    for when, rows in sorted(chosen.items()):
        adopted = [row for row in rows if row["role"] == "adopted_value"]
        kept = adopted or rows
        for row in kept:
            selected.append(
                {
                    **row,
                    "opposition": ms.window(centers, when) or "",
                    "julian_date": when,
                    "date_weight": str(Fraction(1, len(kept))),
                }
            )
    return selected, undated, unsigned


def elements(db):
    items = []
    for item, suffix in ITEMS.items():
        found = db.execute(QUERY + "id = ?", (PREFIX + suffix,)).fetchall()
        if len(found) != 1:
            raise ValueError("Missing catalog quantity for " + item)
        items.append(record(db, item, found[0]))
    return items


def select(db):
    rows, _undated, _unsigned = observations(db)
    return rows, elements(db)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("catalog", type=Path, help="path to tychonides.sqlite")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    db = sqlite3.connect(f"file:{args.catalog}?mode=ro", uri=True)
    rows, undated, unsigned = observations(db)
    items = elements(db)
    args.output.mkdir(parents=True, exist_ok=True)
    write(args.output / "longomontanus-mars-observations.csv", ROW_FIELDS, rows)
    write(args.output / "longomontanus-mars-inputs.csv", ITEM_FIELDS, items)
    dates = len({row["julian_date"] for row in rows})
    near = sum(1 for row in rows if row["opposition"])
    print(f"{len(rows)} longitudes on {dates} dates, {near} within 60 days of an opposition")
    print(f"left out: {undated} with no single date, {unsigned} with no printed sign")
    print(f"{len(items)} printed elements and example values")


if __name__ == "__main__":
    main()
