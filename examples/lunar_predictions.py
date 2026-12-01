"""Compare the 107 selected lunar predictions with the observing epochs in the logs."""

import argparse
import json
import sqlite3
from collections import Counter
from contextlib import closing
from fractions import Fraction
from pathlib import Path

from printed_predictions import read, write_csv


def arcminutes(model, observation, basis):
    """Signed latitude, circular longitude, or circular longitude within a sign."""
    difference = Fraction(model) - Fraction(observation)
    if basis != "printed direction":
        period = 30 if basis == "within the sign" else 360
        difference = (difference + period // 2) % period - period // 2
    return difference * 60


def comparisons():
    predictions = {r["id"]: r for r in read("printed-predictions.csv") if r["body"] == "Moon"}
    decisions = read("lunar-prediction-epochs.csv")
    if {r["prediction_id"] for r in decisions} != predictions.keys():
        raise ValueError("Epoch review and lunar prediction selection differ")
    result = []
    for review in decisions:
        p = predictions[review["prediction_id"]]
        if review["relation"] in {"common epoch", "different hours", "candidate epoch"}:
            if not review["reference_id"] or not review["reference_degrees"]:
                raise ValueError(f"Missing reference for {p['id']}")
        elif (
            review["relation"] not in {"no observed coordinate", "no common epoch"}
            or review["reference_id"]
        ):
            raise ValueError(f"Unknown or inconsistent epoch decision for {p['id']}")
        row = {
            "prediction_id": p["id"],
            "source_id": p["source_id"],
            "printed_page": p["printed_page"],
            "selection_date": p["julian_date"],
            "source_date": review["source_date"],
            "model": p["model"],
            "quantity": p["quantity"],
            "prediction_expression": p["expression"],
            "prediction_degrees": p["degrees_exact"],
            "basis": p["basis"],
            **review,
            "prediction_minus_log_arcmin": "",
            "conditional_difference_arcmin": "",
        }
        if review["reference_id"]:
            basis = (
                "within the sign" if review["reference_basis"] == "within the sign" else p["basis"]
            )
            delta = arcminutes(p["degrees_exact"], review["reference_degrees"], basis)
            column = (
                "prediction_minus_log_arcmin"
                if review["relation"] == "common epoch"
                else "conditional_difference_arcmin"
            )
            row[column] = str(delta)
        result.append(row)
    return result


def verify_catalog(rows, catalog):
    """Confirm the readings and every available normalized coordinate in the release."""
    with closing(sqlite3.connect(catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        for row in rows:
            for stem in ("prediction", "reference"):
                key = row[stem + "_id"]
                if key:
                    match = db.execute(
                        """SELECT c.expression, c.signed_value_exact, i.normalized_json
                           FROM catalogue c JOIN interpretations i
                           ON c.id=i.quantity_id AND c.version=i.version WHERE c.id=?""",
                        (key,),
                    ).fetchone()
                    if not match or " ".join(match[0].split()) != " ".join(
                        row[stem + "_expression"].split()
                    ):
                        raise ValueError(f"Reading differs for {key}")
                    norm = json.loads(match[2])
                    value = Fraction(row[stem + "_degrees"])
                    if row["quantity"] == "ecliptic_latitude" and match[1] is not None:
                        expected = Fraction(match[1]) / 3600
                    elif norm.get("zodiac_longitude_degrees") is not None:
                        expected = Fraction(norm["zodiac_longitude_degrees"])
                    elif norm.get("magnitude_degrees") is not None:
                        expected = Fraction(norm["magnitude_degrees"])
                        if row["quantity"] == "ecliptic_latitude":
                            value = abs(value)
                    else:
                        continue  # Only the source expression is normalized by this study.
                    if value != expected:
                        raise ValueError(f"Normalized value differs for {key}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="Directory for the results")
    parser.add_argument("--catalog", type=Path, help="Verify the cited readings in SQLite")
    args = parser.parse_args()
    rows = comparisons()
    if args.catalog:
        verify_catalog(rows, args.catalog)
    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(args.output / "lunar-predictions.csv", rows[0].keys(), rows)
    statuses = {r["prediction_id"]: r["relation"] for r in rows}
    for label, count in Counter(statuses.values()).items():
        print(f"{label}: {count}")


if __name__ == "__main__":
    main()
