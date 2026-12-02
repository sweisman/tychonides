"""Recompute Ursus's sine examples, the Aldebaran reduction, and the Mars gear period."""

import argparse
import csv
import math
import sqlite3
from contextlib import closing
from datetime import date
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

from mars_model import julian_day_number
from printed_predictions import write_csv
from zero_point_extensions import pole_angle

HERE = Path(__file__).parent


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def inputs(db=None):
    values = {}
    for row in read("ursus-inputs.csv"):
        if db is not None:
            fields = ("printed_page", "quantity", "expression", "unit", "value_exact")
            found = db.execute(
                "SELECT printed_page,quantity,expression,unit,value_exact FROM catalogue WHERE id=?",
                (row["quantity_id"],),
            ).fetchone()
            if found is None or tuple("" if v is None else str(v) for v in found) != tuple(
                row[k] for k in fields
            ):
                raise ValueError(f"Catalog mismatch for {row['quantity_id']}")
        values[row["field"]] = Fraction(row["value_exact"]) if row["value_exact"] else None
    return values


def sines():
    def sine(arc):
        return math.sin(math.radians(arc))

    rows = []
    for arc, left, right, sign in ((27, 87, 33, -1), (54, 66, 6, -1), (66, 54, 6, 1)):
        rows.append(
            dict(
                target_degrees=arc,
                left_degrees=left,
                operation="+" if sign == 1 else "-",
                right_degrees=right,
                reconstructed_sine=f"{sine(left) + sign * sine(right):.12f}",
                direct_sine=f"{sine(arc):.12f}",
            )
        )
    return rows


def aldebaran(v):
    def polar_difference(distance, dec1, dec2):
        # The catalog stores angular quantities in arcseconds.
        angle = pole_angle(*(float(q / 3600) for q in (distance, dec1, dec2)))
        if angle is None:
            raise ValueError("The three printed sides do not form a spherical triangle")
        return angle * 3600

    day = polar_difference(v["sun_venus_distance"], -v["sun_south_dec"], v["venus_day_dec"])
    apparent = (float(v["sun_ra"]) + day) % (360 * 3600)
    true = apparent + float(v["day_parallax"] + v["day_refraction"])
    later_true = true + float(v["venus_motion"])
    later_apparent = later_true - float(v["night_parallax"])
    night = polar_difference(
        v["venus_star_distance"], 90 * 3600 - v["venus_night_polar_distance"], v["star_dec"]
    )
    rows = []
    for field, value in (
        ("day_difference", day),
        ("venus_day_apparent", apparent),
        ("venus_day_true", true),
        ("venus_night_true", later_true),
        ("venus_night_apparent", later_apparent),
        ("night_difference", night),
        ("star_1582", later_apparent + night),
    ):
        rows.append(
            dict(
                field=field,
                computed_arcseconds=f"{value:.4f}",
                tycho_printed_arcseconds=int(v[field]),
                computed_minus_printed_arcseconds=f"{value - float(v[field]):.4f}",
            )
        )
    return rows


def mars_periods(v):
    year_days = v["year"] / 86400
    relative_turn = v["mars_73"] / v["mars_156"]
    return year_days / relative_turn, year_days / (1 - relative_turn)


def oppositions(synodic):
    def noon_date(row):
        y, m, d, h, minute = (int(row[k]) for k in ("year", "month", "day", "hour", "minute"))
        return julian_day_number(date(y, m, d)) + Fraction(h * 60 + minute, 1440)

    dates = [r for r in read("mars-oppositions.csv") if 1580 <= int(r["year"]) <= 1600]
    rows = []
    for before, after in pairwise(dates):
        span = noon_date(after) - noon_date(before)
        rows.append(
            dict(
                start_row=before["number"],
                end_row=after["number"],
                start_quantity_id=before["observed_longitude_id"],
                end_quantity_id=after["observed_longitude_id"],
                end_date_basis=after["date_basis"],
                tabulated_interval_days=f"{float(span):.6f}",
                gear_interval_days=f"{float(synodic):.6f}",
                table_minus_gear_days=f"{float(span - synodic):.6f}",
            )
        )
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, help="verify the transcribed quantity fields")
    parser.add_argument("--output", type=Path, default=HERE.parent / "docs" / "figures")
    args = parser.parse_args()
    if args.catalog:
        with closing(sqlite3.connect(f"{args.catalog.resolve().as_uri()}?mode=ro", uri=True)) as db:
            v = inputs(db)
    else:
        v = inputs()
    synodic, sidereal = mars_periods(v)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, rows in (
        ("sines", sines()),
        ("aldebaran", aldebaran(v)),
        ("oppositions", oppositions(synodic)),
    ):
        write_csv(args.output / f"ursus-{name}.csv", tuple(rows[0]), rows)
    print(f"Mars relative to the Sun: {float(synodic):.6f} days per turn")
    print(f"Mars against a fixed direction about its center: {float(sidereal):.6f} days per turn")


if __name__ == "__main__":
    main()
