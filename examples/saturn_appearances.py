"""Check the dated intervals and the two angular comparisons in the Saturn timeline."""

import argparse
import csv
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
TIMELINE = HERE / "saturn-appearances.csv"
SOURCE = "riccioli-astronomia-reformata"

# Positions within the *named* signs, from Riccioli X.IX §14 and the preceding rule.
# The simple degree fields of the catalog omit the 150°/180° sign origins.
POSITIONS = {
    "Hevelius": ("69fdf9636f113166500c", "27°", 27, 150),
    "May 14": ("8261dd610e1695ac94e7", "16° ♍", 16, 150),
    "October 27": ("93948b9fac1e57266696", "1° ♎", 1, 180),
}


def verify_longitudes(catalog):
    with closing(sqlite3.connect(catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        for name, (suffix, expression, degree, _origin) in POSITIONS.items():
            row = db.execute(
                "SELECT printed_page, expression, unit, value_exact FROM catalogue "
                "WHERE source_id = ? AND id = ?",
                (SOURCE, f"assertion-s{SOURCE}-{suffix}"),
            ).fetchone()
            if row != (365, expression, "arcsecond", str(degree * 3600)):
                raise ValueError(f"{name} differs from the reviewed catalog row: {row}")


def comparisons():
    with TIMELINE.open(encoding="utf-8", newline="") as stream:
        sample = {row["id"]: row for row in csv.DictReader(stream)}
    bologna = sample["bologna-round"]
    start = date.fromisoformat(bologna["first_exact_date"])
    end = date.fromisoformat(bologna["last_exact_date"])
    local_return = date.fromisoformat(sample["bologna-return"]["first_exact_date"])
    huygens_return = date.fromisoformat(sample["huygens-return"]["first_exact_date"])
    cassini_return = date.fromisoformat(sample["cassini-return"]["first_exact_date"])
    target = POSITIONS["Hevelius"][2] + POSITIONS["Hevelius"][3]
    return {
        "Bologna first to last round sight (days)": (end - start).days,
        "Bologna last round to first recovered sight (days)": (local_return - end).days,
        "Huygens to Bologna October sight (days)": (local_return - huygens_return).days,
        "June 1672 sight to start of July forecast window (days)": (
            date(1672, 7, 1) - cassini_return
        ).days,
        **{
            f"{name} separation from Hevelius's Virgo 27 (degrees)": abs(degree + origin - target)
            for name, (_suffix, _expression, degree, origin) in POSITIONS.items()
            if name != "Hevelius"
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--catalog", type=Path, help="verify the three source angles against SQLite"
    )
    args = parser.parse_args()
    if args.catalog:
        verify_longitudes(args.catalog)
    for label, value in comparisons().items():
        print(f"{label}: {value}")
