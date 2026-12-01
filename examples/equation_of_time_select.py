"""Select the printed tables of the equation of time and Tycho's timed eclipses of the Moon.

    ./scripts/download-catalog downloads
    python examples/equation_of_time_select.py downloads/tychonides.sqlite

Three groups of printed values are taken from the Progymnasmata and one from
the Astronomia Danica of Longomontanus.

1. "Tycho's table": every cell of the table of the equation of time. A cell is
   named by the sign of its column and the degree of its row, as the catalog
   records them. Its operation is the one at the head of its column, to
   subtract or to add, until the column itself prints a change. The one cell
   that the edition could not read whole is kept without a value.
2. "Tycho's list": the catalogue of eclipses "observed by us". The script
   takes the clock time of every eclipse of the Moon in the list, whether the
   list calls it total or gives its digits. The date is the one the catalog
   records for the entry.
3. "Tycho's second table": the table of the equation of time that Tycho gives
   with his theory of the Moon. It holds the part that comes from the slant
   of the ecliptic and no other. A cell is named by the first sign at the
   head of its column and the degree counted down from the head, with the
   operation at the head. The catalog also records the signs at the foot, to
   which the cell applies with the degree counted up and the other operation.
4. "Longomontanus's table": the table of the equation of the natural day in
   the Astronomia Danica (p. 198). The catalog records the degree of each
   cell and the printed columns it stands in. The signs at the head of those
   columns are read from the page and declared below. The table prints no
   operation, so the cells are kept as sizes.

The script rewrites equation-of-time-inputs.csv beside it. No expected value
is consulted.
"""

import argparse
import json
import sqlite3
from datetime import date
from pathlib import Path

from eclipse_shadow_select import LIST_PAGE, everything
from eclipse_shadow_select import QUERY as LISTED
from mars_select import write
from semidiameters_select import FIELDS, LONGOMONTANUS, QUERY, SOURCE, contexts, one, record

HERE = Path(__file__).parent
TABLE_PAGE = "113"
COLUMN = "historical_time_correction_column"
ROW = "historical_equation_time_row"
CHANGE = "historical_time_correction_operation_change"
CELLS = QUERY + "printed_page = ? AND quantity = 'clock_correction' ORDER BY id"
EVERY = QUERY + "quantity = 'clock_correction' ORDER BY id"
SECOND = "historical_lunar_time_equation_table"
DANICA_PAGE = "198"
# Sign at the head of each pair of printed columns of Longomontanus's table (minutes, seconds).
DANICA_HEADS = {(2, 3): "Aries", (4, 5): "Taurus", (6, 7): "Gemini"}
PAYLOAD = "SELECT source_payload_json FROM source_records WHERE id = ?"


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


def headed(about, identifier):
    """Name and operation of a cell of the second table, by the head of its column."""
    column = one(
        [i for i in about if i.get("record_type") == "historical_table_column"],
        "column",
        identifier,
    )
    row = one(
        [i for i in about if i.get("record_type") == "historical_time_equation_row"],
        "row",
        identifier,
    )
    return f"{column['head_signs'][0]} {int(row['head_degree'])}", column["head_operation"]


def columned(about, columns, identifier):
    """Name of a cell of Longomontanus's table, by the printed columns it stands in."""
    row = one([i for i in about if i.get("record_type") == "source_table_row"], "row", identifier)
    if tuple(columns) not in DANICA_HEADS:
        raise ValueError(f"No head is declared for columns {columns} of {identifier}")
    return f"{DANICA_HEADS[tuple(columns)]} {int(row['top_degree_argument'])}"


def distinct(rows, what):
    if len({row["row"] for row in rows}) != len(rows):
        raise ValueError(f"Two cells of {what} share a sign and a degree")
    return rows


def second(db):
    """Every cell of the table that Tycho gives with his theory of the Moon."""
    rows = []
    for found in db.execute(EVERY, (SOURCE,)).fetchall():
        about = contexts(db, found[0])
        if any(item.get("record_type") == SECOND for item in about):
            rows.append(record("Tycho's second table", *headed(about, found[0]), found))
    return distinct(rows, "the second table")


def danica(db):
    """Every cell of Longomontanus's table of the equation of the natural day."""
    rows = []
    for found in db.execute(CELLS, (LONGOMONTANUS, DANICA_PAGE)).fetchall():
        (payload,) = db.execute(PAYLOAD, (found[0],)).fetchone()
        name = columned(contexts(db, found[0]), json.loads(payload)["source_columns"], found[0])
        rows.append(record("Longomontanus's table", name, "", found, LONGOMONTANUS))
    return distinct(rows, "Longomontanus's table")


def select(db):
    rows = tabulated(db) + listed(db) + second(db) + danica(db)
    return sorted(rows, key=lambda row: (row["group"], row["id"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("catalog", type=Path, help="path to tychonides.sqlite")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    db = sqlite3.connect(f"file:{args.catalog}?mode=ro", uri=True)
    rows = select(db)
    args.output.mkdir(parents=True, exist_ok=True)
    write(args.output / "equation-of-time-inputs.csv", FIELDS, rows)
    for group in sorted({row["group"] for row in rows}):
        print(f"{group}: {sum(row['group'] == group for row in rows)}")


if __name__ == "__main__":
    main()
