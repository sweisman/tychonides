"""Select Tycho's table of the equation of time and his timed eclipses of the Moon.

    ./scripts/download-catalog downloads
    python examples/equation_of_time_select.py downloads/tychonides.sqlite

Two groups of printed values are taken from the Progymnasmata.

1. "Tycho's table": every cell of the table of the equation of time. A cell is
   named by the sign of its column and the degree of its row, as the catalog
   records them. Its operation is the one at the head of its column, to
   subtract or to add, until the column itself prints a change. The one cell
   that the edition could not read whole is kept without a value.
2. "Tycho's list": the catalogue of eclipses "observed by us". The script
   takes the clock time of every eclipse of the Moon in the list, whether the
   list calls it total or gives its digits. The date is the one the catalog
   records for the entry.

The script rewrites equation-of-time-inputs.csv beside it. No expected value
is consulted.
"""

import argparse
import sqlite3
from datetime import date
from pathlib import Path

from eclipse_shadow_select import LIST_PAGE, everything
from eclipse_shadow_select import QUERY as LISTED
from mars_select import write
from semidiameters_select import FIELDS, QUERY, SOURCE, contexts, one, record

HERE = Path(__file__).parent
TABLE_PAGE = "113"
COLUMN = "historical_time_correction_column"
ROW = "historical_equation_time_row"
CHANGE = "historical_time_correction_operation_change"
CELLS = QUERY + "printed_page = ? AND quantity = 'clock_correction' ORDER BY id"


def operation(about, degree):
    """Whether a cell's minutes are to be subtracted or added, by its column."""
    for item in about:
        changed = item.get("record_type") == CHANGE
        if changed and item["degree_start"] <= degree <= item["scope_end_degree"]:
            return item["operation"]
    column = one([i for i in about if i.get("record_type") == COLUMN], "column", "the cell")
    return column["header_operation"]


def tabulated(db):
    """Every cell of the table, named by sign and degree."""
    rows = []
    for found in db.execute(CELLS, (SOURCE, TABLE_PAGE)).fetchall():
        about = contexts(db, found[0])
        column = one([i for i in about if i.get("record_type") == COLUMN], "column", found[0])
        row = one([i for i in about if i.get("record_type") == ROW], "row", found[0])
        degree = int(row["within_sign_degree"])
        rows.append(
            record("Tycho's table", f"{column['sign']} {degree}", operation(about, degree), found)
        )
    if len({row["row"] for row in rows}) != len(rows):
        raise ValueError("Two cells of the table share a sign and a degree")
    return rows


def listed(db):
    """The clock time of every eclipse of the Moon in Tycho's list."""
    rows = []
    for found in db.execute(LISTED, (SOURCE, LIST_PAGE)).fetchall():
        about = everything(db, found[0])
        entries = [item for item in about if item.get("record_type") == "reported_eclipse_entry"]
        if found[2] != "recorded_clock" or len(entries) != 1:
            continue
        if entries[0].get("subject") != "Moon":
            continue
        day = one([item for item in about if item["kind"] == "recorded_date"], "date", found[0])
        when = date(int(day["year"]), int(day["month"]), int(day["day"])).isoformat()
        rows.append(record("Tycho's list", when, "clock", found[:7]))
    if len({row["row"] for row in rows}) != len(rows):
        raise ValueError("An eclipse of the list should give one time")
    return rows


def select(db):
    return sorted(tabulated(db) + listed(db), key=lambda row: (row["group"], row["id"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("catalog", type=Path, help="path to tychonides.sqlite")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    db = sqlite3.connect(f"file:{args.catalog}?mode=ro", uri=True)
    rows = select(db)
    args.output.mkdir(parents=True, exist_ok=True)
    write(args.output / "equation-of-time-inputs.csv", FIELDS, rows)
    cells = sum(row["group"] == "Tycho's table" for row in rows)
    print(f"{cells} cells of the table; {len(rows) - cells} timed eclipses of the Moon")


if __name__ == "__main__":
    main()
