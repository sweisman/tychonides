"""Select Longomontanus's solar theory and his table of noon altitudes from the released catalog.

The Astronomia Danica gives the Sun in two places. The commentary on the Sun
(printed pages 181 to 187) lists 36 meridian altitudes of the Sun taken at
Uraniborg near the equinoxes and near the middle of Taurus and of Leo, each
with the place reduced from it, the place from Tycho's tables, and their
difference. It also gives Longomontanus's eccentricity, a table of the greatest
equation by author, a table of the Sun's apogee by author, and one altitude of
his own at Copenhagen in 1610. The theory (pages 218 to 235) gives the epochs
and yearly motions of the Sun, the epicycle, the circle that carries the
equinox, and a worked example.

The 36 rows are every numbered row of the tables on pages 183 and 184. Each
cell is a catalog quantity. The row's number and date are the printed columns
that the catalog keeps with the row. Each other item names one catalog
quantity, chosen by reading the page:

    ./scripts/download-catalog downloads
    python examples/longomontanus_sun_select.py downloads/tychonides.sqlite

It rewrites longomontanus-sun-altitudes.csv and longomontanus-sun-inputs.csv
beside this script. No ephemeris or expected value is consulted.
"""

import argparse
import json
import sqlite3
from datetime import date
from pathlib import Path

from equation_of_time_select import PAYLOAD, contexts
from mars_select import clean, date_claim, write

HERE = Path(__file__).parent
SOURCE = "longomontanus-astronomia-danica"
PREFIX = "assertion-slongomontanus-astronomia-danica-"
ROW_PAGES = (183, 184)
MONTHS = {  # Printed month of a row, with the place its table names and the month's number.
    "Martii": ("vernal equinox", 3),
    "Septembr.": ("autumnal equinox", 9),
    "April.": ("middle of Taurus", 4),
    "Iulii": ("middle of Leo", 7),
}
CELLS = {  # Quantity and role of each printed column of a row.
    ("altitude", "recorded_reading"): "altitude",
    ("ecliptic_longitude", "reduction"): "observed",
    ("ecliptic_longitude", "calculation_intermediate"): "table",
    ("calculation_angle", "calculation_intermediate"): "difference",
}
ITEMS = {  # Item name and the catalog quantity that prints it.
    "motion in longitude in a common year": "e3c4c07b2cc03b18226e",
    "motion in anomaly in a common year": "64249263c175ca4bb4a7",
    "mean longitude at the epoch of Christ": "3cf6e01b5e00f70a07d1",
    "anomaly at the epoch of Christ": "bde55d8fce89dd44b3e5",
    "radius of the epicycle": "402c3fb9fb65397da62a",
    "radius of the orbit": "47c834240d61124b7fa7",
    "mean distance of the poles": "ea852924f9002e7ce9a1",
    "radius of the circle of the pole": "49dd8f1ccb70437d248b",
    "anomaly of the equinox at the epoch of Christ": "1280dc1150880d5b702a",
    "period of the anomaly of the equinox": "2b4373c28803a61e2441",
    "example: mean longitude": "3bc77df0a24374523dc3",
    "example: anomaly": "e04de15f7627b11d69d5",
    "example: equation of the Sun": "217463820d6fe8bbac72",
    "example: place from the mean equinox": "2a5237d13a9120309c25",
    "example: equation of the equinox": "f1c5ad8d0543a89dbdfe",
    "example: place from the true equinox": "7e194a5cd8c5dec85c0b",
    "example: observed place": "6d9f6e2568710e01e163",
    "example: place from Tycho's tables": "6ad00f837479429e5fad",
    "Tycho's eccentricity as reported": "fa9d8e423ce297f1a197",
    "Tycho's greatest equation as reported": "d4df0dd8fdad0e2337d3",
    "Tycho's apogee in Cancer as reported": "b46b4c71e1807418472b",
    "obliquity in the reduction": "a465b84ddadee4c8e0f6",
    "pole altitude in the reduction": "d2f16a38a4bc0f40cf23",
    "eccentricity": "4d0f65672158d08ff850",
    "radius for the eccentricity": "30acad608cdda367ca65",
    "altitude at Copenhagen": "a2ab7af693ea2acf1097",
    "pole altitude at Copenhagen": "2500b833f8f81e130610",
    "declination at Copenhagen": "e4cd1cf8de72b325997f",
    "observed place at Copenhagen": "2f844ee9d963cf339bfa",
    "place from Tycho's tables at Copenhagen": "df9211f69888b6710a9f",
}
AUTHOR_PAGES = {186: "greatest equation", 187: "apogee"}
MOTION_PAGE = 229
MOTION_YEARS = "6300"  # The last row of the table of the Sun's mean motions.
LOCI = "SELECT locus_id FROM locus_quantities WHERE quantity_id = ?"
ROW_FIELDS = [
    "place",
    "row",
    "julian_date",
    *(
        f"{cell}_{field}"
        for cell in ("altitude", "observed", "table", "difference")
        for field in ("id", "expression", "arcsec")
    ),
    "difference_sign",
]
ITEM_FIELDS = [
    "item",
    "id",
    "source_id",
    "printed_page",
    "quantity",
    "expression",
    "value_exact",
    "unit",
    "julian_date",
    "years_of_the_world",
]
QUERY = """SELECT id, source_id, printed_page, quantity, role, expression, status, unit, value_exact
    FROM catalogue WHERE """


def sign(expression):
    """The mark a printed difference carries: + or -, or nothing."""
    if "+" in expression:
        return "+"
    return "-" if "—" in expression or "−" in expression else ""


def column_kind(columns, held):
    """Which half of a row of the apogee table a cell stands in, by its printed columns."""
    names = {name for name, column in columns.items() if column in held}
    for kind, prefix in (("reduced", "reduced_"), ("observed", "reported_observed_")):
        if any(name.startswith(prefix) for name in names):
            return kind
    raise ValueError(f"Columns {held} hold neither the reduced nor the observed place")


def table_row(db, identifier):
    """The printed row that a cell stands in, or nothing."""
    rows = [
        item for item in contexts(db, identifier) if item.get("record_type") == "source_table_row"
    ]
    return rows[0] if len(rows) == 1 else None


def exact(status, value):
    return value if status == "exact" and value is not None else ""


def altitudes(db):
    """The 36 numbered rows of the tables of noon altitudes, one line for each."""
    rows = {}
    marks = ",".join("?" * len(ROW_PAGES))
    for found in db.execute(
        QUERY + f"source_id = ? AND printed_page IN ({marks}) ORDER BY id", (SOURCE, *ROW_PAGES)
    ).fetchall():
        identifier, _, _, quantity, role, expression, status, _, value = found
        about = table_row(db, identifier)
        if about is None or "native_row_number" not in about or (quantity, role) not in CELLS:
            continue
        place, month = MONTHS[about["recorded_month"]]
        day = date(int(about["recorded_year"]), month, int(about["recorded_day"]))
        row = rows.setdefault(
            (place, int(about["native_row_number"])),
            {"place": place, "row": about["native_row_number"], "julian_date": day},
        )
        if row["julian_date"] != day:
            raise ValueError(f"Two dates share row {row['row']} of the {place}")
        cell = CELLS[(quantity, role)]
        if f"{cell}_id" in row:
            raise ValueError(f"Two cells stand in one column of row {row['row']} of the {place}")
        row[f"{cell}_id"] = identifier
        row[f"{cell}_expression"] = clean(expression)
        row[f"{cell}_arcsec"] = exact(status, value)
        if cell == "difference":
            row["difference_sign"] = sign(expression)
    order = [name for name, _ in MONTHS.values()]
    return sorted(rows.values(), key=lambda row: (order.index(row["place"]), int(row["row"])))


def record(db, item, found, years=""):
    identifier, source, page, quantity, _, expression, status, unit, value = found
    if status != "exact":
        raise ValueError("The catalog gives no exact value for " + item)
    when, _daypart, _calendar, reason = date_claim(db, identifier)
    return {
        "item": item,
        "id": identifier,
        "source_id": source,
        "printed_page": page,
        "quantity": quantity,
        "expression": clean(expression),
        "value_exact": value,
        "unit": unit or "",
        "julian_date": "" if reason else when,
        "years_of_the_world": years,
    }


def authors(db):
    """Every cell of the two tables by author: the greatest equation and the Sun's apogee."""
    rows = []
    for page, name in AUTHOR_PAGES.items():
        for found in db.execute(
            QUERY + "source_id = ? AND printed_page = ? ORDER BY id", (SOURCE, page)
        ).fetchall():
            about = table_row(db, found[0])
            if about is None or "source_authority" not in about or found[6] != "exact":
                continue
            who = about["source_authority"].split(" [")[0]
            years = about.get("native_years_of_world", "")
            if page == 187:
                if found[3] != "ecliptic_longitude":
                    continue
                (payload,) = db.execute(PAYLOAD, (found[0],)).fetchone()
                held = json.loads(payload)["source_columns"]
                kind = column_kind(about["source_columns"], held)
                rows.append(record(db, f"{name} {kind}: {who}", found, years))
            else:
                rows.append(record(db, f"{name}: {who}", found, years))
    return sorted(rows, key=lambda row: (row["printed_page"], row["item"]))


def motions(db):
    """The two cells of the last row of the table of the Sun's mean motions.

    The catalog names the years of a row by the place of its cells on the page.
    """
    rows = []
    for found in db.execute(
        QUERY + "source_id = ? AND printed_page = ? AND quantity = 'calculation_angle' ORDER BY id",
        (SOURCE, MOTION_PAGE),
    ).fetchall():
        about = contexts(db, found[0])
        tables = [i for i in about if i.get("record_type") == "source_calculated_motion_table"]
        columns = [i for i in about if i.get("record_type") == "source_table_column"]
        if len(tables) != 1 or len(columns) != 1:
            continue
        named = tables[0]["source_labels_by_locus"]
        years = {named[locus] for (locus,) in db.execute(LOCI, (found[0],)) if locus in named}
        if years == {MOTION_YEARS}:
            kind = columns[0]["source_quantity"]
            rows.append(record(db, f"motion in {kind} in {MOTION_YEARS} Julian years", found))
    if sorted(row["item"].split()[2] for row in rows) != ["anomaly", "longitude"]:
        raise ValueError(
            f"The row for {MOTION_YEARS} years should give one longitude and one anomaly"
        )
    return sorted(rows, key=lambda row: row["item"], reverse=True)


def select(db):
    rows = altitudes(db)
    items = []
    for item, suffix in ITEMS.items():
        found = db.execute(QUERY + "id = ?", (PREFIX + suffix,)).fetchall()
        if len(found) != 1:
            raise ValueError("Missing catalog quantity for " + item)
        items.append(record(db, item, found[0]))
    return rows, items + motions(db) + authors(db)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("catalog", type=Path, help="path to tychonides.sqlite")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    db = sqlite3.connect(f"file:{args.catalog}?mode=ro", uri=True)
    rows, items = select(db)
    args.output.mkdir(parents=True, exist_ok=True)
    write(args.output / "longomontanus-sun-altitudes.csv", ROW_FIELDS, rows)
    write(args.output / "longomontanus-sun-inputs.csv", ITEM_FIELDS, items)
    print(f"{len(rows)} rows of altitudes; {len(items)} printed elements")


if __name__ == "__main__":
    main()
