"""Reconstruct the refraction components of Opera Omnia XI, pp. 173, 204–206 and 222–223.

Run with an optional catalog path to verify all selected quantities before the calculations.
Printed angles and intermediate sums are exact fractions of an arcsecond. Atmospheric comparisons
use the apparent altitude and assumptions of the accompanying Sun and Spica study.
"""

import argparse
import csv
import sqlite3
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

from refraction_logs import printed_tables, vertical
from refraction_tables import bennett

INPUT = Path(__file__).with_name("refraction-components.csv")


def inputs(database=None):
    with INPUT.open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    if database:
        connection = sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)
        try:
            for row in rows:
                selected = connection.execute(
                    "SELECT source_id, printed_page, quantity, subject, role, expression, "
                    "unit, value_exact FROM catalogue WHERE id=?",
                    (row["id"],),
                ).fetchone()
                if selected != (
                    "tycho-oo-11",
                    int(row["printed_page"]),
                    row["quantity"],
                    row["subject"],
                    row["role"],
                    row["expression"],
                    "arcsecond",
                    row["arcseconds"],
                ):
                    raise ValueError(f"Catalog differs from the study input {row['id']}")
        finally:
            connection.close()
    groups = defaultdict(dict)
    ids = set()
    for row in rows:
        group = groups[row["case"]]
        if row["id"] in ids or row["field"] in group:
            raise ValueError(f"Duplicate study input {row['id']}")
        ids.add(row["id"])
        group[row["field"]] = Fraction(row["arcseconds"])
    return groups


def comparisons(groups):
    """Yield a series name, case, and values in the units of HEADINGS."""
    solar, stellar = printed_tables()
    jupiter = groups["Jupiter, January 15"]
    for k in (1, 2):
        height = float(jupiter[f"altitude {k}"] / 3600)
        distance = jupiter["adopted distance"] - jupiter[f"distance {k}"]
        component = jupiter[f"declination {k}"] - jupiter["adopted declination"]
        lift = vertical(height, float(jupiter["adopted declination"] / 3600), float(component))
        yield (
            "Jupiter",
            f"Reading {k}",
            height,
            distance / 60,
            component / 60,
            lift / 60,
            stellar(height) / 60,
            bennett(height) / 60,
        )

    for case, group in groups.items():
        if "upper altitude" in group:
            series = case.split()[-1]
            pole = groups[f"Pole altitude, reduction {series}"]["latitude"]
            high = float(group["upper altitude"] / 3600)
            low = float(group["lower altitude"] / 3600)
            difference = group["lower altitude"] - group["upper altitude"] + 180 * 3600 - 2 * pole
            if group["refraction"] != group["tabulated refraction"]:
                raise ValueError(f"Summary table differs at {case}")
            yield (
                "Meridian stars",
                case,
                low,
                difference / 60,
                group["refraction"] / 60,
                stellar(low) / 60,
                solar(low) / 60,
                (bennett(low) - bennett(high)) / 60,
            )
        elif "observed distance" in group:
            differences = [
                (
                    group[f"reduced {field}"]
                    - group[f"observed {field}"]
                    - group[f"{field} correction"]
                )
                / 60
                for field in ("distance", "declination")
            ]
            yield ("Mercury distance and declination", case, *differences)
        elif "net correction" in group:
            height = float(group["altitude"] / 3600)
            yield (
                "Mercury in the ecliptic",
                case,
                height,
                group["refraction"] / 60,
                group["parallax"] / 60,
                (group["refraction"] - group["parallax"]) / 60,
                group["net correction"] / 60,
                stellar(height) / 60,
                bennett(height) / 60,
                *(
                    group[f"true {axis}"] - group[f"apparent {axis}"] + group[f"{axis} component"]
                    for axis in ("longitude", "latitude")
                ),
            )
        elif case == "Dog and foot of Orion":
            for k in (1, 2):
                yield (
                    "Dog and foot of Orion",
                    f"Reading {k}",
                    (group["adopted distance"] - group[f"measured distance {k}"]) / 60,
                    group[f"distance correction {k}"] / 60,
                )
        elif " table " in case:
            yield (
                "Calibration tables",
                case,
                group["altitude"] / 3600,
                group["distance correction"] / 60 if "distance correction" in group else None,
                group["declination correction"] / 60 if "declination correction" in group else None,
            )


HEADINGS = {
    "Jupiter": (
        "altitude °",
        "distance change ′",
        "declination change ′",
        "inferred lift ′",
        "stellar table ′",
        "modern ′",
    ),
    "Calibration tables": ("altitude °", "distance correction ′", "declination correction ′"),
    "Dog and foot of Orion": ("reconstructed correction ′", "printed correction ′"),
    "Mercury distance and declination": (
        "printed less reconstructed distance ′",
        "printed less reconstructed declination ′",
    ),
    "Mercury in the ecliptic": (
        "altitude °",
        "refraction ′",
        "parallax ′",
        "calculated net ′",
        "printed net ′",
        "stellar table ′",
        "modern ′",
        "printed less reconstructed longitude ″",
        "printed less reconstructed latitude ″",
    ),
    "Meridian stars": (
        "lower altitude °",
        "reconstructed ′",
        "printed ′",
        "stellar table ′",
        "solar table ′",
        "modern differential ′",
    ),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", nargs="?", type=Path)
    args = parser.parse_args()
    previous = None
    for series, name, *values in comparisons(inputs(args.database)):
        if series != previous:
            print(series, *HEADINGS[series], sep=" | ")
            previous = series
        print(
            name,
            *(f"{float(value):.2f}" if value is not None else "…" for value in values),
            sep=" | ",
        )


if __name__ == "__main__":
    main()
