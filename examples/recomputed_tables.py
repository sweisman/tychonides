"""Recompute each reviewed coordinate and equation-of-time table cell.

Run without arguments for per-table summaries. --rows writes the full residual table to stdout.
Use --catalog to compare the selected identities and exact values with a downloaded catalog.
"""

import argparse
import csv
import math
import sqlite3
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean, median
from danica_readings import reading, revisions
from checked_study_context import check_context, has_study_contexts

from equation_of_time import (
    TYCHO_OBLIQUITY,
    modern_equation,
    oblique_part,
    printed_equation,
    quadrant,
    second_table,
    table,
    when_sun_at,
)

HERE = Path(__file__).parent
INPUTS = ("ecliptic-coordinate-cells.csv", "equation-time-comparison-cells.csv")


def wrap(degrees):
    return (degrees + 180) % 360 - 180


def coordinate(kind, longitude, obliquity, latitude):
    lon, eps = map(math.radians, (longitude, obliquity))
    delta = math.asin(math.sin(eps) * math.sin(lon))
    alpha = math.degrees(math.atan2(math.cos(eps) * math.sin(lon), math.cos(lon)))
    if kind == "declination":
        return math.degrees(delta)
    if kind != "right_ascension":
        ad = math.degrees(math.asin(math.tan(math.radians(latitude)) * math.tan(delta)))
        alpha += ad if kind == "oblique_descension" else -ad
    return alpha % 360


def plot_ecliptic(path):
    """Draw the yearly solar path on an equatorial sky chart at Tycho's obliquity."""
    import matplotlib.pyplot as plt

    longitude = range(360)
    ra = [coordinate("right_ascension", lon, TYCHO_OBLIQUITY, 0) for lon in longitude]
    dec = [coordinate("declination", lon, TYCHO_OBLIQUITY, 0) for lon in longitude]
    fig, ax = plt.subplots(figsize=(7.6, 3), layout="constrained")
    ax.axhline(0, color="#526775", linewidth=1)
    ax.plot([*ra, 360], [*dec, 0], color="#984481", linewidth=2.2)
    for lon, label, offset in (
        (0, "March equinox", -15),
        (90, "June solstice", 8),
        (180, "September equinox", 8),
        (270, "December solstice", -15),
    ):
        ax.plot(ra[lon], dec[lon], "o", color="#984481", markersize=4)
        ax.annotate(
            label,
            (ra[lon], dec[lon]),
            xytext=(3 if lon in (0, 180) else 0, offset),
            textcoords="offset points",
            ha="left" if lon in (0, 180) else "center",
        )
    ax.set(
        xlabel="Right ascension (degrees east from the March equinox)",
        ylabel="Declination (degrees)",
        xlim=(-2, 362),
        ylim=(-34, 34),
        xticks=[0, 90, 180, 270, 360],
        yticks=[-TYCHO_OBLIQUITY, 0, TYCHO_OBLIQUITY],
        yticklabels=["23½° S", "Equator  0°", "23½° N"],
    )
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(path, dpi=150)
    plt.close(fig)


def rows(database=None):
    reviewed = database is not None and has_study_contexts(database)
    if database:
        with (HERE / "equation-of-time-inputs.csv").open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                if r["group"] not in ("Tycho's table", "Tycho's second table"):
                    continue
                record = database.execute(
                    "select source_id,printed_page,quantity,expression,value_exact,unit from catalogue where id=?",
                    (r["id"],),
                ).fetchone()
                expected = (
                    r["source_id"],
                    r["quantity"],
                    r["expression"],
                    r["value_exact"] or None,
                    r["unit"] or None,
                )
                if (
                    not record
                    or (record[0], record[2], " ".join(record[3].split()), *record[4:]) != expected
                    or (r["printed_page"] and int(r["printed_page"]) != record[1])
                ):
                    raise ValueError("Changed Tycho comparator: " + r["id"])
    tycho = {place: printed for place, *_, printed in table()}
    for filename in INPUTS:
        with (HERE / filename).open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                if database:
                    check = database.execute(
                        "SELECT printed_page, quantity, expression, unit, value_exact, status FROM catalogue WHERE id=?",
                        (row["id"],),
                    ).fetchone()
                    if check and row["id"] in revisions():
                        page, quantity, expression, unit, value, status = check
                        expression, value = reading(
                            row["id"], expression, value, page, "30°", "historical_input"
                        )
                        check = page, quantity, expression, unit, value, status
                    if check != (
                        int(row["page"]),
                        row["quantity"],
                        row["expression"],
                        row["unit"] or None,
                        row["value"] or None,
                        row["status"],
                    ):
                        raise ValueError("Input differs from the catalog: " + row["id"])
                group, arg = row["table"], float(Fraction(row["argument_degrees"]))
                if reviewed:
                    study = "coordinate-tables" if filename == INPUTS[0] else "equation-of-time"
                    check_context(
                        database,
                        row["id"],
                        study,
                        dict(
                            table=group,
                            argument_degrees=row["argument_degrees"],
                            operation=row["operation"],
                            latitude=row["latitude_deg"],
                            obliquity=row["obliquity_deg"],
                        ),
                    )
                unit = "arcseconds" if filename == INPUTS[0] else "seconds of time"
                printed = float(Fraction(row["value"])) if row["value"] else None
                reference = other = None
                if filename == INPUTS[0]:
                    reference = 3600 * coordinate(
                        row["quantity"],
                        arg,
                        float(Fraction(row["obliquity_deg"])),
                        float(row["latitude_deg"] or 0),
                    )
                elif group.startswith("Origanus"):
                    reference = 60 * modern_equation(when_sun_at(arg, 1620))
                    other = 60 * printed_equation(tycho, arg)
                    if row["operation"] == "S" and printed is not None:
                        printed = -printed
                    if row["operation"] not in ("S", "A"):
                        printed = None
                elif group == "Riccioli obliquity":
                    reference = 60 * oblique_part(arg, float(row["obliquity_deg"]))
                    other = 60 * quadrant(second_table(), arg)
                else:
                    # For the magnitude printed under the first three signs of anomaly,
                    # compare at true anomaly counted from apogee. Eccentricity at 1650.
                    t = (1650 - 2000) / 100
                    e = 0.016708634 - 0.000042037 * t - 0.0000001267 * t * t
                    v = math.radians(arg - 180)
                    E = math.atan2(math.sqrt(1 - e * e) * math.sin(v), e + math.cos(v))
                    reference = 240 * wrap(math.degrees(E - e * math.sin(E) - v))
                residual = None if printed is None else printed - reference
                if residual is not None and unit == "arcseconds":
                    residual = 3600 * wrap(residual / 3600)
                yield {
                    "table": group,
                    "id": row["id"],
                    "page": row["page"],
                    "argument_degrees": arg,
                    "unit": unit,
                    "printed": printed,
                    "reference": reference,
                    "printed_minus_reference": residual,
                    "unamended_minus_reference": 353 * 3600 + 69 * 60 - reference
                    if row["id"]
                    == "assertion-slongomontanus-astronomia-danica-8373fe9f2c9650196df9"
                    else None,
                    "tycho_comparison": other,
                }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path)
    parser.add_argument("--rows", action="store_true")
    parser.add_argument(
        "--plot-ecliptic", type=Path, metavar="PNG", help="save the equatorial sky chart"
    )
    args = parser.parse_args()
    if args.plot_ecliptic:
        plot_ecliptic(args.plot_ecliptic)
    db = (
        sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)
        if args.catalog
        else None
    )
    try:
        results = list(rows(db))
    finally:
        if db:
            db.close()
    if args.rows:
        writer = csv.DictWriter(sys.stdout, fieldnames=results[0])
        writer.writeheader()
        writer.writerows(results)
        return
    groups = defaultdict(list)
    for row in results:
        groups[row["table"]].append(row)
    for name, group in groups.items():
        diffs = [
            r["printed_minus_reference"] for r in group if r["printed_minus_reference"] is not None
        ]
        centred = [d - mean(diffs) for d in diffs]
        print(
            f"{name}: {len(diffs)}/{len(group)}, {group[0]['unit']}, mean {mean(diffs):+.2f}, "
            f"median absolute {median(map(abs, diffs)):.2f}, maximum absolute {max(map(abs, diffs)):.2f}, "
            f"RMS about mean {math.sqrt(mean(d * d for d in centred)):.2f}"
        )
        paired = [
            r["printed"] - r["tycho_comparison"]
            for r in group
            if r["printed"] is not None and r["tycho_comparison"] is not None
        ]
        if paired:
            print(
                f"  RMS difference from Tycho's corresponding table: {math.sqrt(mean(v * v for v in paired)):.2f} seconds of time"
            )
    # Riccioli's worked example enters Taurus 16 by longitude and IX 8 by anomaly.
    upper = next(
        r for r in results if r["table"] == "Riccioli obliquity" and r["argument_degrees"] == 46
    )
    lower = next(
        r for r in results if r["table"] == "Riccioli anomaly" and r["argument_degrees"] == 82
    )
    print(
        f"Riccioli apparent minus mean in the worked example: {upper['printed'] - lower['printed']:.2f} s"
    )


if __name__ == "__main__":
    main()
