"""Recompute Riccioli's lunar anomaly and apogee tables from the quantities on p. 141."""

import argparse
import csv
import sqlite3
from contextlib import closing
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUT = HERE / "riccioli-lunar-rates-inputs.csv"
OUTPUT = HERE.parent / "docs/figures/riccioli-lunar-rates.csv"
TURN = 360 * 3600  # Arcseconds


def inputs(catalog=None):
    with INPUT.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if catalog is not None:
        with closing(sqlite3.connect(catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            for row in rows:
                expected = (
                    int(row["printed_page"]),
                    row["expression"],
                    row["unit"],
                    row["value_exact"],
                )
                actual = db.execute(
                    "SELECT printed_page,expression,unit,value_exact FROM catalogue "
                    "WHERE source_id='riccioli-astronomia-reformata' AND id=?",
                    (row["id"],),
                ).fetchone()
                if actual != expected:
                    raise ValueError(f"Catalog mismatch for {row['field']}")
    return {row["field"]: Fraction(row["value_exact"]) for row in rows}


def sexagesimal_digits(arcseconds):
    """Degree followed by its first six base-60 digits, with no rounding."""
    angle = arcseconds / 3600
    digits = [int(angle)]
    for _ in range(6):
        angle = (angle - int(angle)) * 60
        digits.append(int(angle))
    return digits


def comparison(operation, period, arc, printed):
    turns, computed = divmod(arc, TURN)
    computed_digits = sexagesimal_digits(computed)
    printed_digits = sexagesimal_digits(printed)
    same = 0
    for actual, reference in zip(computed_digits, printed_digits, strict=True):
        if actual != reference:
            break
        same += 1
    return {
        "operation": operation,
        "period": period,
        "whole_turns_removed": turns,
        "computed_arcsec_exact": computed,
        "printed_arcsec_exact": printed,
        "computed_deg_I_to_VI": " ".join(map(str, computed_digits)),
        "printed_deg_I_to_VI": " ".join(map(str, printed_digits)),
        "matching_places_after_degree": same - 1,
        "computed_minus_printed_arcsec_exact": computed - printed,
    }


def study(values):
    days = values["elapsed_time"] / 86400
    daily = (values["anomaly_turns"] * TURN + values["anomaly_remainder"]) / days
    periods = {"daily": Fraction(1), "annual": Fraction(365), "hourly": Fraction(1, 24)}
    rows = []
    for period, length in periods.items():
        # The §2 daily and annual entries recur in §4. The hourly entry first appears in §4.
        printed = values.get(f"{period}_anomaly", values[f"{period}_anomaly_operand"])
        rows.append(comparison("anomaly from eclipse interval", period, daily * length, printed))
        if period != "daily":
            rows.append(
                comparison(
                    "anomaly from printed daily rate",
                    period,
                    values["daily_anomaly"] * length,
                    printed,
                )
            )
        apogee = values[f"{period}_zodiac_operand"] - values[f"{period}_anomaly_operand"]
        rows.append(
            comparison(
                "printed zodiac motion minus printed anomaly",
                period,
                apogee,
                values[f"{period}_apogee"],
            )
        )
    return rows


def write(rows, path):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--catalog", type=Path, help="Check source inputs against the released SQLite catalog."
    )
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    write(study(inputs(args.catalog)), args.output)
