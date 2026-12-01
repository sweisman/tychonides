"""Compare the planetary size and distance synopses, keeping each author's configurations.

Use --rows for each input and its comparison. --catalog verifies the frozen input fields.
"""

import argparse
import csv
import math
import sqlite3
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

from body_sizes import EARTH, MODERN, SECOND, UNIT, apparent, size
from checked_study_context import check_context, has_study_contexts

HERE = Path(__file__).parent
# JPL, Approximate Positions of the Planets, table 2a. a, e and their rates per century.
ELEMENTS = {
    "Mercury": (0.38709843, 0.20563661, 0, 0.00002123),
    "Venus": (0.72332102, 0.00676399, -0.00000026, -0.00005107),
    "Earth": (1.00000018, 0.01673163, -0.00000003, -0.00003661),
    "Mars": (1.52371243, 0.09336511, 0.00000097, 0.00009149),
    "Jupiter": (5.20248019, 0.04853590, -0.00002864, 0.00018026),
    "Saturn": (9.54149883, 0.05550825, -0.00003065, -0.00032044),
}


def orbit(body):
    a, e, da, de = ELEMENTS[body]
    a -= 3.5 * da
    e -= 3.5 * de
    return a * (1 - e), a, a * (1 + e)


def distances(body, solar):
    earth = orbit("Earth")
    if body == "Sun":
        return earth
    planet = orbit(body)
    if solar:
        return planet
    # Radius bounds for coplanar collinear orbits with freely oriented apsides.
    return (
        max(earth[0] - planet[2], planet[0] - earth[2]),
        max(earth[1], planet[1]),
        earth[2] + planet[2],
    )


def comparisons(db):
    reviewed = db is not None and has_study_contexts(db)
    if db:
        from body_sizes_select import select

        with (HERE / "body-sizes-bodies.csv").open(encoding="utf-8", newline="") as f:
            frozen = list(csv.DictReader(f))
        original = [{k: str(v) for k, v in r.items()} for r in select(db)]
        if original != frozen:
            raise ValueError("Tycho's fourteen-body reconstruction differs from the catalog")
        if reviewed:
            uses = defaultdict(list)
            roles = {
                "diameter_id": "apparent diameter",
                "less_id": "subtraction from apparent diameter",
                "distance_id": "assumed distance",
                "ratio_ids": "printed physical diameter ratio",
                "bulk_ids": "printed bulk ratio",
                "ancient_ids": "reported ancient bulk comparison",
            }
            for r in frozen:
                for field, label in roles.items():
                    for i in filter(None, r[field].split("; ")):
                        uses[i].append(dict(body=r["body"], computation_role=label))
            for i, roles in uses.items():
                check_context(db, i, "body-size-derivations", {"operand_uses": roles})
    with (HERE / "planet-size-comparison-cells.csv").open(encoding="utf-8", newline="") as f:
        cells = list(csv.DictReader(f))
    for r in cells:
        if db:
            check = db.execute(
                "select printed_page,expression,value_exact,unit,status from catalogue where id=?",
                (r["id"],),
            ).fetchone()
            if check != (
                int(r["page"]),
                r["expression"],
                r["catalog_value"] or None,
                r["catalog_unit"] or None,
                r["catalog_status"],
            ):
                raise ValueError("Catalog differs at " + r["id"])
            if reviewed:
                check_context(
                    db,
                    r["id"],
                    "planet-size-comparisons",
                    {
                        k: r[k]
                        for k in (
                            "group",
                            "body",
                            "author",
                            "configuration",
                            "condition",
                            "measurement",
                            "variant",
                        )
                    },
                )
        if r["catalog_value"]:
            scale = Fraction(1, 3600) if r["condition"] == "Earth radius is 60 parts" else 1
            if Fraction(r["study_value"]) != Fraction(r["catalog_value"]) * scale:
                raise ValueError("Changed conversion at " + r["id"])
        body = r["body"]
        g = r["group"]
        value = float(Fraction(r["study_value"])) if r["study_value"] else None
        measure = r["measurement"]
        ref = None
        if measure == "physical radius, Earth radii":
            ref = MODERN[body][0] / EARTH
        elif body != "Moon" and r["condition"] != "with companions":
            reach = distances(body, g == "Almagestum distance from Sun")
            n = {"apogee": 2, "greatest": 2, "mean": 1, "least": 0, "perigee": 0}[
                r["configuration"].lower()
            ]
            d = reach[n] * UNIT
            if measure == "diameter":
                ref = apparent(MODERN[body][0], d)
            elif measure == "apparent semidiameter":
                ref = apparent(MODERN[body][0], d) / 2
            else:
                ref = d / EARTH
        yield dict(
            **r,
            reference_value=ref,
            printed_over_reference=(value / ref if value is not None and ref else None),
            alternative_ratios=" | ".join(
                f"{float(x) / ref:.7g}" for x in r["expression"].split(" or ")
            )
            if r["variant"] == "two alternative distances"
            else "",
        )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rows", action="store_true")
    p.add_argument("--catalog", type=Path)
    args = p.parse_args()
    db = (
        sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)
        if args.catalog
        else None
    )
    try:
        rows = list(comparisons(db))
    finally:
        if db:
            db.close()
    if args.rows:
        w = csv.DictWriter(sys.stdout, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
        return
    print(Counter(r["group"] for r in rows))
    for angle in rows:
        if (
            angle["group"] != "Reformata diameter"
            or angle["author"] != "Riccioli and Grimaldi"
            or angle["condition"] == "with companions"
        ):
            continue
        body = angle["body"]
        conf = {"Apogee": "greatest", "Mean": "mean", "Perigee": "least"}[angle["configuration"]]
        match = next(
            r
            for r in rows
            if r["group"] == "Reformata distance"
            and r["body"] == body
            and r["configuration"] == conf
            and r["condition"] == "Riccioli solar scale"
        )
        d = size(float(Fraction(match["study_value"])), float(Fraction(angle["study_value"])))
        print(
            f"{body} {conf} {angle['variant']}: {d:.3f} Earth diameters; modern {MODERN[body][0] / EARTH:.3f}"
        )
    long = [r for r in rows if r["group"].startswith("Danica")]
    for body in ("Sun", "Moon"):
        parts = {
            r["measurement"]: float(Fraction(r["study_value"]))
            for r in long
            if r["body"] == body and r["group"] == "Danica triangle"
        }
        computed = parts["distance"] * math.tan(parts["apparent semidiameter"] * SECOND)
        print(
            f"Danica {body}: {computed:.4f} Earth radii from tangent; printed {parts['physical radius, Earth radii']:.4f}; modern {MODERN[body][0] / EARTH:.4f}"
        )
    radius = next(
        float(Fraction(r["study_value"]))
        for r in long
        if r["measurement"] == "physical radius, Earth radii" and r["body"] == "Sun"
    )
    for r in long:
        if r["group"] == "Danica extremes":
            print(
                f"Danica Sun {r['configuration']}: {math.atan(radius / float(r['study_value'])) / SECOND:.2f}″ semidiameter"
            )


if __name__ == "__main__":
    main()
