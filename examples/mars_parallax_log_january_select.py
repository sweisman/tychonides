"""Select what the log states about clocks and instruments on January 16 to 19, 1583.

    python examples/mars_parallax_log_january_select.py downloads/tychonides.sqlite

Each row is a record of the catalog, named by its identifier and checked
against the expression the log prints. The catalog carries the size of a clock
error and the reading of a distance. The sense of the error (slower or faster)
and the instrument named for a distance are the log's words, declared here
with the page that states them.
"""

import argparse
import json
import sqlite3
from pathlib import Path

from mars_select import write

HERE = Path(__file__).parent
SOURCE = "tycho-oo-10"
FIELDS = ["kind", "id", "printed_page", "night", "subject", "expression", "seconds", "stated"]
# kind, identifier, night of the readings it bears on, expression, the log's word.
DECLARED = [
    ("clock at noon", "assertion-v10-209bfbfc7aaeec3e43fb", "1583-01-17", "5^m^", "slower"),
    ("clock at noon", "assertion-v10-049b42413d33f4a8f215", "1583-01-18", "2′ 20″", "faster"),
    ("clock at noon", "assertion-v10-ea09c3ffaba70cc14473", "1583-01-19", "3′ 45″", "slower"),
    ("transit", "assertion-v10-5d0c4843aca52739e430", "1583-01-16", "10 30′ 55″", ""),
    ("transit", "assertion-v10-0478088a06b3df1d8ec2", "1583-01-16", "10 42 55", ""),
    ("transit", "assertion-v10-b8feac4fe29b144a43d7", "1583-01-18", "10 26′ 25″", ""),
    ("transit", "assertion-v10-d7995e4acc6eeb0a8a27", "1583-01-18", "10′ 38′ 12″", ""),
    ("instrument", "assertion-v10-2a97deee6c6649c8d870", "1583-01-16", "23 M. 29", "sextant"),
    ("instrument", "assertion-v10-fc74a55828c18f78d770", "1583-01-18", "8 2½", "radius"),
    ("instrument", "assertion-v10-33198de4c0b4b0e0bba2", "1583-01-18", "8 3", "radius"),
    ("instrument", "assertion-v10-cd0ebf6028e163cc7e1f", "1583-01-18", "8 3½", "radius"),
]


def plain(text):
    return " ".join(text.replace("\xa0", " ").split())


def select(db):
    rows = []
    for kind, key, night, expression, stated in DECLARED:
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
