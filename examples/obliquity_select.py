"""Select Riccioli's table of the obliquity of the ecliptic from the catalog.

    python examples/obliquity_select.py tychonides.sqlite

Riccioli closes his chapter on the obliquity in the Astronomia Reformata with
a table of the values that astronomers from Pytheas to himself reported, some
of them followed by his own correction. The catalog holds each value with the
label, the marginal number, and the year that its row prints. It does not hold
the order of the rows, so the table is set out below in printed order, and the
selection checks every declared cell against the catalog. It stops if a row of
the table is missing here or a row declared here is missing from the catalog.

Each row is given an author and a series.

- "author": the value printed under an author's name.
- "second": a second value that the table prints for the same author.
- "corrected": Riccioli's correction of the author's value.

A row that prints no year takes the year printed for its author, from the
nearest row above or else below. The basis is written beside each year. Years
before Christ are declared from the table's column heads.
"""

import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from mars_select import write

HERE = Path(__file__).parent
SOURCE = "riccioli-astronomia-reformata"
PAGE = 21
FIELDS = [
    "order",
    "marginal_number",
    "label",
    "printed_year",
    "author",
    "series",
    "year",
    "year_basis",
    "id",
    "source_id",
    "printed_page",
    "expression",
    "value_exact",
    "unit",
]
# Marginal number, label, expression, year cell, author, series, and era, in printed order.
ROWS = [
    ("1", "Pytheas Massiliensis", "23 | 52 | 41", "324", "Pytheas", "author", "BC"),
    ("2", "Hipparchus ex Strabonis", "23 | 33 | 57", "140", "Hipparchus", "author", "BC"),
    ("3", "Sed ex Ptolemæo", "23 | 51 | 20", "", "Hipparchus", "second", ""),
    (
        "",
        "Tatius rotundo numero",
        "24 | 0 | 0",
        "*Christum*",
        "Geminus, Proclus, and Achilles Tatius",
        "author",
        "",
    ),
    ("3", "Ptolemæus", "23 | 51 | 20", "140", "Ptolemy", "author", ""),
    ("5", "Ptolemæus aliunde", "23 | 30 | 0", "140", "Ptolemy", "second", ""),
    ("6", "Pappus Alexandrinus", "23 | 30 | 0", "390", "Pappus", "author", ""),
    ("4", "Eratosthenes fallaciter", "23 | 46 | 0", "*Ante Chr.*", "Eratosthenes", "author", "BC"),
    ("", "vel", "23 | 51 | 20", "230", "Eratosthenes", "second", "BC"),
    (
        "7",
        "Sed necessariò correctus",
        "23 | 31 | 5",
        "*Anni Chr.*",
        "Eratosthenes",
        "corrected",
        "",
    ),
    ("7", "Albatenius", "23 | 35 | 0", "880", "al-Battānī", "author", ""),
    ("8", "Arzachel Hispanus", "23 | 34 | 0", "1070", "Arzachel", "author", ""),
    ("8", "Almæon Almansoris", "23 | 33 | 30", "1140", "Almæon", "author", ""),
    ("8", "Thebit Coræ filius", "23 | 33 | 30", "1210", "Thebit", "author", ""),
    ("8", "Prophatius Iudæus", "23 | 32 | 0", "1300", "Prophatius", "author", ""),
    (
        "9",
        "Purbachius, & Regiomontanus, sed elegit hic po-",
        "23 | 28 | 0",
        "1460",
        "Peurbach and Regiomontanus",
        "author",
        "",
    ),
    ("", "stea", "23 | 30 | 0", "", "Peurbach and Regiomontanus", "second", ""),
    (
        "10",
        "Bernardus Vualtherus / non maiorem, nec",
        "23 | 30 | 0",
        "1476",
        "Walther",
        "author",
        "",
    ),
    ("", "minorem", "23 | 29 | 31", "1498", "Walther", "second", ""),
    ("10", "Dominicus Maria Ferrar.", "23 | 29 | 0", "1500", "Domenico Maria", "author", ""),
    ("10", "Ioannes Vernerius", "23 | 28 | 30", "1500", "Werner", "author", ""),
    ("10", "Copernicus fallaciter,", "23 | 28 | 30", "1525", "Copernicus", "author", ""),
    ("", "sed correctus", "23 | 30 | 5", "", "Copernicus", "corrected", ""),
    ("11", "Petrus Apianus, & Orōtius", "23 | 30 | 0", "1530", "Apian and Fine", "author", ""),
    ("11", "Petrus Nonius", "23 | 30 | 0", "1555", "Nunes", "author", ""),
    ("11", "Egnatius Dantes fallaciter,", "23 | 29 | 0", "1570", "Danti", "author", ""),
    ("", "sed correctus", "23 | 30 | 35", "", "Danti", "corrected", ""),
    (
        "12",
        "Christophorus Rothmannus, / & Byrgius",
        "23 | 30 | 20",
        "1570",
        "Rothmann and Bürgi",
        "author",
        "",
    ),
    ("12", "Ioannes Homelius correct.", "23 | 30 | 0", "1570", "Homelius", "author", ""),
    ("13", "Tycho, sed fallaciter", "23 | 31 | 30", "1587", "Tycho", "author", ""),
    ("", "sed correctus, vt summū", "23 | 30 | 27", "", "Tycho", "corrected", ""),
    ("", "& bis", "23 | 30 | 22", "", "Tycho", "corrected", ""),
    ("13", "Keplerus", "23 | 30 | 30", "1627", "Kepler", "author", ""),
    ("14", "Lansbergius fallaciter", "23 | 30 | 10", "1589", "Lansbergen", "author", ""),
    ("", "sed correctus", "23 | 30 | 40", "", "Lansbergen", "corrected", ""),
    (
        "11",
        "Clauius, Galilæus, Scheiner.",
        "23 | 30 | 0",
        "1612",
        "Clavius, Galileo, and Scheiner",
        "author",
        "",
    ),
    ("15", "Petrus Gassendus nō maior", "23 | 31 | 0", "1636", "Gassendi", "author", ""),
    ("", "Nos ex Vendelino", "23 | 30 | 6", "", "Wendelin", "corrected", ""),
    ("15", "Gottefridus Vuendelinus", "23 | 30 | 24", "1650", "Wendelin", "author", ""),
    ("16", "Nos cum Patre Grimaldo", "23 | 30 | 20", "1646", "Riccioli and Grimaldi", "author", ""),
    ("17", "Vinceslaus de Noua Pilzna", "23 | 30 | 30", "1416", "Venceslaus", "author", ""),
]


def years(rows):
    """Give each row a year and its basis: printed, or taken from a row of the same author."""

    def printed(row):
        if not row["printed_year"].isdigit():
            return ""
        return f"{row['printed_year']} BC" if row["era"] == "BC" else row["printed_year"]

    dated = []
    for index, row in enumerate(rows):
        year, basis = printed(row), "printed"
        if not year:
            above = [printed(other) for other in rows[:index] if other["author"] == row["author"]]
            below = [
                printed(other) for other in rows[index + 1 :] if other["author"] == row["author"]
            ]
            year, basis = next(
                (
                    (found, name)
                    for found, name in (
                        *((value, "row above") for value in reversed(above)),
                        *((value, "row below") for value in below),
                    )
                    if found
                ),
                ("", "none"),
            )
        dated.append({**row, "year": year, "year_basis": basis})
    return dated


def table_rows(db):
    """The catalog's rows of the table, keyed by label and expression."""
    found = {}
    for ident, source, page, expression, value, unit in db.execute(
        "SELECT id, source_id, printed_page, expression, value_exact, unit FROM catalogue "
        "WHERE source_id = ? AND printed_page = ? AND quantity = 'obliquity' AND status = 'exact'",
        (SOURCE, PAGE),
    ):
        for (text,) in db.execute(
            "SELECT c.value_json FROM quantity_contexts q JOIN contexts c USING (context_id) "
            "WHERE q.id = ?",
            (ident,),
        ):
            record = json.loads(text)
            if record.get("record_type") != "source_table_row":
                continue
            key = (record["source_authority_or_continuation"], expression)
            if key in found:
                raise ValueError(f"two rows of the table read {key}")
            found[key] = {
                "marginal_number": record["source_marginal_number"],
                "printed_year": record["source_year_or_era"],
                "id": ident,
                "source_id": source,
                "printed_page": page,
                "expression": expression,
                "value_exact": value,
                "unit": unit,
            }
    return found


def select(db):
    found = table_rows(db)
    declared = {(label, expression) for _, label, expression, *_ in ROWS}
    if declared != set(found):
        raise ValueError(f"rows differ from the catalog: {sorted(declared ^ set(found))}")
    rows = []
    for order, (marginal, label, expression, cell, author, series, era) in enumerate(ROWS, 1):
        record = found[label, expression]
        if (record["marginal_number"], record["printed_year"]) != (marginal, cell):
            raise ValueError(f"the catalog prints other cells for {label}: {record}")
        rows.append(
            {
                **record,
                "order": order,
                "label": label,
                "author": author,
                "series": series,
                "era": era,
            }
        )
    return [{key: row[key] for key in FIELDS} for row in years(rows)]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("catalog", type=Path)
    args = parser.parse_args()
    with closing(sqlite3.connect(f"file:{args.catalog}?mode=ro", uri=True)) as db:
        rows = select(db)
    write(HERE / "obliquity-history-inputs.csv", FIELDS, rows)
    dated = sum(1 for row in rows if row["year"])
    print(f"{len(rows)} values of the table, {dated} with a year")


if __name__ == "__main__":
    main()
