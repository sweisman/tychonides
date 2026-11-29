"""Select Riccioli's record of the Sun's apparent diameter from the catalog.

    ./scripts/download-catalog downloads
    python examples/sun_diameter_select.py downloads/tychonides.sqlite

Four groups of printed values come from printed pages 37 and 38 of the
Astronomia Reformata.

1. "authorities": the table of the Sun's diameter at apogee, at the mean
   distance, and at perigee, by the observation or opinion of others. A cell
   is taken by the row label and the class of distance that the catalog
   records for it. The row label is kept as printed, without the gloss of the
   edition.
2. "gnomon": the smaller table of the diameters found on the gnomon of
   Bologna, taken the same way. The catalog tells the two tables apart.
3. "pinhole": the three dated measurements that Riccioli made with Grimaldi.
   For each the script takes the width of the aperture, the width of the
   bright image, and the diameter that Riccioli derives, by the event and the
   meaning the catalog records. The distance of the board is declared below
   as printed and checked against the event.
4. "eccentricity": the whole eccentricity of the Sun that Riccioli states,
   and its half, each by its printed figure.

The script rewrites sun-diameter-inputs.csv beside it. No expected value is
consulted.
"""

import argparse
import re
import sqlite3
from datetime import date
from pathlib import Path

from mars_select import clean, write
from semidiameters_select import FIELDS, RICCIOLI, contexts, one, record

HERE = Path(__file__).parent
PAGES = ("37", "38")
TABLES = {  # Start of the status the catalog records for a table, and the group it names.
    "Other authorities": "authorities",
    "Adopted results from Bologna gnomon": "gnomon",
}
CLASSES = {"apogee": "apogee", "mean_distance": "mean", "perigee": "perigee"}
COMPONENTS = {  # Meaning the catalog records for a measured width, and its name here.
    "Instrument component": "aperture",
    "Recorded optical image dimension": "bright base",
}
MONTHS = {"January": 1, "June": 6, "December": 12}
DISTANCES = {  # Day of a measurement and the distance of the board, as printed.
    "1654-06-21": "15700",
    "1654-12-17": "43700",
    "1656-01-05": "24000",
}
ECCENTRICITY = {"whole": "3480", "half": "1740"}  # Parts of 100,000, as printed on page 37.
QUERY = """SELECT id, printed_page, quantity, expression, status, value_exact, unit, event_id
    FROM catalogue WHERE source_id = ? AND printed_page = ? AND status = 'exact' ORDER BY id"""


def label(text):
    """A printed row label without the gloss that the edition adds in brackets."""
    return re.split(r"\s+(?:\[|\*\(|\()", text, maxsplit=1)[0].strip()


def cell(about):
    """Group, row, and class of a table cell, or None for any other quantity."""
    rows = [
        item["source_authority_or_continuation"]
        for item in about
        if item.get("record_type") == "source_table_row"
        and item.get("source_authority_or_continuation")
    ]
    classes = [CLASSES[item["class"]] for item in about if item.get("class") in CLASSES]
    groups = [
        group
        for item in about
        for start, group in TABLES.items()
        if str(item.get("source_status", "")).startswith(start)
    ]
    if len(rows) == 1 and len(classes) == 1 and len(groups) == 1:
        return groups[0], label(rows[0]), classes[0]
    return None


def day(about):
    """ISO date of the measurement a quantity belongs to, or None."""
    dated = [item for item in about if {"day", "month_name", "year"} <= set(item)]
    if not dated:
        return None
    found = {
        date(int(item["year"]), MONTHS[item["month_name"]], int(item["day"])).isoformat()
        for item in dated
    }
    return one(sorted(found), "date", "a measurement")


def select(db):
    rows, events, stated = [], {}, {}
    for page in PAGES:
        for found in db.execute(QUERY, (RICCIOLI, page)).fetchall():
            about = contexts(db, found[0])
            placed = cell(about)
            if placed:
                rows.append(record(*placed, found[:7], RICCIOLI))
                continue
            for name, printed in ECCENTRICITY.items():
                if page == "37" and found[2] == "source_scalar" and clean(found[3]) == printed:
                    stated.setdefault(name, []).append(found)
            if found[7]:
                events.setdefault(found[7], []).append((found, about))
    if sum(row["group"] == "authorities" for row in rows) != 81:
        raise ValueError("The table of authorities should give 81 diameters")
    if sum(row["group"] == "gnomon" for row in rows) != 6:
        raise ValueError("The table of the gnomon should give six diameters")
    days = set()
    for members in events.values():
        when = one(sorted({day(about) for _, about in members} - {None}), "date", "an event")
        days.add(when)
        for found, about in members:
            names = [
                COMPONENTS[item["record_type"]]
                for item in about
                if item.get("record_type") in COMPONENTS
            ]
            if names:
                rows.append(record("pinhole", when, one(names, "width", when), found[:7], RICCIOLI))
            elif found[2] == "angular_diameter":
                rows.append(record("pinhole", when, "diameter", found[:7], RICCIOLI))
        distances = [found for found, _ in members if clean(found[3]) == DISTANCES[when]]
        if not distances:
            raise ValueError(f"No distance of the board printed as {DISTANCES[when]} on {when}")
        rows.append(record("pinhole", when, "distance", distances[0][:7], RICCIOLI))
    if days != set(DISTANCES) or sum(row["group"] == "pinhole" for row in rows) != 12:
        raise ValueError("Three measurements should each give four quantities")
    for name in ECCENTRICITY:
        found = one(stated.get(name, []), "eccentricity", name)
        rows.append(record("eccentricity", name, "parts of 100,000", found[:7], RICCIOLI))
    rows.sort(key=lambda row: (row["group"], row["row"], row["panel"]))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("catalog", type=Path, help="path to tychonides.sqlite")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    db = sqlite3.connect(f"file:{args.catalog}?mode=ro", uri=True)
    rows = select(db)
    args.output.mkdir(parents=True, exist_ok=True)
    write(args.output / "sun-diameter-inputs.csv", FIELDS, rows)
    print(f"{len(rows)} printed values")


if __name__ == "__main__":
    main()
