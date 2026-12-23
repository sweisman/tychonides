"""Select what the log states about clocks and instruments on January 16 to 19, 1583.

    python examples/mars_parallax_log_january_select.py downloads/tychonides.sqlite

Each row is a record of the catalog, named by its identifier and checked
against the expression the log prints. The catalog carries the size of a clock
error with its sense, as the flag clock_runs_slow or clock_runs_fast, and the
instrument that the log names for a distance, as source_instrument_label. Both
are read from the catalog. The night that a clock error bears on is the rule
of the study and is declared here.
"""

import argparse
import json
import sqlite3
from pathlib import Path

from mars_select import write

HERE = Path(__file__).parent
SOURCE = "tycho-oo-10"
FIELDS = ["kind", "id", "printed_page", "night", "subject", "expression", "seconds", "stated"]
# kind, identifier, night of the readings it bears on, expression.
DECLARED = [
    ("clock at noon", "assertion-v10-209bfbfc7aaeec3e43fb", "1583-01-17", "5^m^"),
    ("clock at noon", "assertion-v10-049b42413d33f4a8f215", "1583-01-18", "2′ 20″"),
    ("clock at noon", "assertion-v10-ea09c3ffaba70cc14473", "1583-01-19", "3′ 45″"),
    ("transit", "assertion-v10-5d0c4843aca52739e430", "1583-01-16", "10 30′ 55″"),
    ("transit", "assertion-v10-0478088a06b3df1d8ec2", "1583-01-16", "10 42 55"),
    ("transit", "assertion-v10-b8feac4fe29b144a43d7", "1583-01-18", "10 26′ 25″"),
    ("transit", "assertion-v10-d7995e4acc6eeb0a8a27", "1583-01-18", "10′ 38′ 12″"),
    ("instrument", "assertion-v10-2a97deee6c6649c8d870", "1583-01-16", "23 M. 29"),
    ("instrument", "assertion-v10-fc74a55828c18f78d770", "1583-01-18", "8 2½"),
    ("instrument", "assertion-v10-33198de4c0b4b0e0bba2", "1583-01-18", "8 3"),
    ("instrument", "assertion-v10-cd0ebf6028e163cc7e1f", "1583-01-18", "8 3½"),
]
SENSES = {"clock_runs_slow": "slower", "clock_runs_fast": "faster"}


def plain(text):
    return " ".join(text.replace("\xa0", " ").split())


def sense(db, key):
    """The sense of a clock error, from the flags of the reading's current interpretation."""
    (flags,) = db.execute(
        "select flags_json from interpretations where quantity_id = ? order by version desc limit 1",
        (key,),
    ).fetchone()
    found = [word for flag, word in SENSES.items() if flag in json.loads(flags)]
    if len(found) != 1:
        raise SystemExit(f"{key}: the catalog gives no single sense for the clock error")
    return found[0]


def instrument(db, key):
    """The instrument that the catalog records for a distance."""
    (metadata,) = db.execute(
        "select scientific_metadata_json from quantities where id = ?", (key,)
    ).fetchone()
    label = json.loads(metadata).get("source_instrument_label")
    if not label:
        raise SystemExit(f"{key}: the catalog names no instrument")
    return label.lower()


def select(db):
    rows = []
    for kind, key, night, expression in DECLARED:
        found = db.execute(
            "select printed_page, expression, original_json from quantities "
            "where id = ? and source_id = ?",
            (key, SOURCE),
        ).fetchone()
        if found is None:
            raise SystemExit(f"{key} is not in the catalog")
        page, printed, original = found
        if plain(printed) != expression:
            raise SystemExit(f"{key}: the catalog reads {plain(printed)!r}, not {expression!r}")
        original = json.loads(original)
        seconds = original["normalized"]["magnitude"] if kind != "instrument" else ""
        if kind == "clock at noon":
            stated = sense(db, key)
        elif kind == "instrument":
            stated = instrument(db, key)
        else:
            stated = ""
        rows.append(
            {
                "kind": kind,
                "id": key,
                "printed_page": page,
                "night": night,
                "subject": original["subject"],
                "expression": expression,
                "seconds": seconds,
                "stated": stated,
            }
        )
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("catalog", type=Path, help="path to tychonides.sqlite")
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    db = sqlite3.connect(f"file:{args.catalog}?mode=ro", uri=True)
    found = select(db)
    write(args.output / "mars-parallax-log-january-inputs.csv", FIELDS, found)
    for row in found:
        print(row["kind"], row["night"], row["subject"], row["expression"], row["stated"])


if __name__ == "__main__":
    main()
