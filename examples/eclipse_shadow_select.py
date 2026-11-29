"""Select observed lunar eclipses that can measure the Earth's shadow from the catalog.

    ./scripts/download-catalog downloads
    python examples/eclipse_shadow_select.py downloads/tychonides.sqlite

Two groups of printed values are taken.

1. "Tycho's list": the catalogue of eclipses "observed by us" in the
   Progymnasmata. The script takes every eclipse of the Moon for which the
   list prints the digits covered as a number, with the clock time printed
   beside it. An eclipse that the list calls total has no number and is left
   out. The date is the one the catalog records for the entry.
2. "eclipse of 1642": Riccioli's table of the lunar eclipse of April 14, 1642
   in the Astronomia Reformata, as it was timed at fourteen places. A cell is
   taken by the contact that the catalog records for its column, and its row
   is named by the observer and the place as printed.

The script rewrites eclipse-shadow-inputs.csv beside it. No expected value is
consulted.
"""

import argparse
import json
import sqlite3
from datetime import date
from pathlib import Path

from mars_select import write
from semidiameters_select import FIELDS, RICCIOLI, SOURCE, one, record

HERE = Path(__file__).parent
LIST_PAGE = "2"  # The catalog's page number for the leaf signed O 2, numbered 114 in a later hand.
TABLE_PAGE = "103"
PANELS = {"eclipse_extent": "digits", "recorded_clock": "clock"}
CONTACTS = ("beginning", "immersion", "emersion", "end")
DAY = ["1642", "April", "14"]  # Year, month, and day the catalog records for the table.
QUERY = """SELECT id, printed_page, quantity, expression, status, value_exact, unit, event_id
    FROM catalogue WHERE source_id = ? AND printed_page = ? AND status = 'exact'
    AND event_id IS NOT NULL ORDER BY id"""
CONTEXTS = """SELECT c.kind, c.value_json FROM quantity_contexts q
    JOIN contexts c ON c.context_id = q.context_id WHERE q.id = ? ORDER BY c.context_id"""


def everything(db, identifier):
    """Every context of a quantity, of any kind, with the kind under the key "kind"."""
    return [
        {**json.loads(value), "kind": kind} for kind, value in db.execute(CONTEXTS, (identifier,))
    ]


def listed(db):
    """Tycho's partial eclipses of the Moon: the digits and the clock time of each."""
    rows = []
    for found in db.execute(QUERY, (SOURCE, LIST_PAGE)).fetchall():
        about = everything(db, found[0])
        entries = [item for item in about if item.get("record_type") == "reported_eclipse_entry"]
        if found[2] not in PANELS or len(entries) != 1:
            continue
        if entries[0].get("subject") != "Moon":
            continue
        if entries[0].get("magnitude_status") != "numerical_digits":
            continue
        day = one([item for item in about if item["kind"] == "recorded_date"], "date", found[0])
        when = date(int(day["year"]), int(day["month"]), int(day["day"])).isoformat()
        rows.append(record("Tycho's list", when, PANELS[found[2]], found[:7]))
    days = {row["row"] for row in rows}
    for when in days:
        panels = sorted(row["panel"] for row in rows if row["row"] == when)
        if panels != ["clock", "digits"]:
            raise ValueError(f"The eclipse of {when} should give one time and one magnitude")
    return rows


def timed(db):
    """The contacts of the eclipse of April 14, 1642, by observer and place."""
    rows = []
    for found in db.execute(QUERY, (RICCIOLI, TABLE_PAGE)).fetchall():
        about = everything(db, found[0])
        contacts = [item["phase"] for item in about if item.get("phase") in CONTACTS]
        places = [item for item in about if item.get("record_type") == "source_table_row"]
        days = [
            item
            for item in about
            if [str(item.get(key)) for key in ("year", "month_name", "day")] == DAY
        ]
        if found[2] != "recorded_clock" or len(contacts) != 1 or not places or not days:
            continue
        place = one(places, "row", found[0])
        name = f"{place['observer_as_printed']}, {place['place_as_printed'].rstrip('.')}"
        rows.append(record("eclipse of 1642", name, contacts[0], found[:7], RICCIOLI))
    if len({row["row"] for row in rows}) != 14:
        raise ValueError("The table of the eclipse of 1642 should give fourteen observers")
    if len({(row["row"], row["panel"]) for row in rows}) != len(rows):
        raise ValueError("An observer has two times for one contact")
    return rows


def select(db):
    rows = listed(db) + timed(db)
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
    write(args.output / "eclipse-shadow-inputs.csv", FIELDS, rows)
    print(f"{len(rows)} printed values")


if __name__ == "__main__":
    main()
