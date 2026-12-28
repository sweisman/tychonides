"""Separate solar scale from Earth-distance proportions on Riccioli's p. 374."""

import argparse
import csv
from fractions import Fraction
from itertools import product
from pathlib import Path

BODIES = ("Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn")
SCALES = ("lower solar scale", "Riccioli solar scale", "Wendelen solar scale", "upper solar scale")
CONFIGURATIONS = ("least", "mean", "greatest")


def read(name):
    with Path(__file__).with_name(name).open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


def inputs():
    tycho = [r for r in read("body-sizes-bodies.csv") if r["body"] in BODIES]
    distances = [
        r for r in read("planet-size-comparison-cells.csv") if r["group"] == "Reformata distance"
    ]
    return tycho, distances


def compare(tycho, distances):
    base = {r["body"]: r for r in tycho}
    if len(tycho) != len(BODIES) or base.keys() != set(BODIES):
        raise ValueError("Check Tycho's six distances")
    table = {(r["condition"], r["body"], r["configuration"]): r for r in distances}
    if len(table) != len(distances) or table.keys() != set(product(SCALES, BODIES, CONFIGURATIONS)):
        raise ValueError("Incomplete or duplicate distance in the four columns")
    if any(
        r["page"] != "374"
        or r["catalog_unit"] != "source_semidiameter"
        or r["study_value"] != r["catalog_value"]
        for r in distances
    ):
        raise ValueError("Check page, units and numerical interpretation")
    original_sun = Fraction(base["Sun"]["distance_semidiameters_exact"])
    for scale, body, config in product(SCALES, BODIES, CONFIGURATIONS):
        cell = table[scale, body, config]
        sun = table[scale, "Sun", "mean"]
        solar = Fraction(sun["study_value"])
        distance = Fraction(cell["study_value"])
        ratio = distance / solar
        row = dict(
            scale=scale,
            body=body,
            configuration=config,
            distance=distance,
            distance_id=cell["id"],
            mean_sun=solar,
            solar_id=sun["id"],
            ratio=ratio,
        )
        if config == "mean":
            original = Fraction(base[body]["distance_semidiameters_exact"])
            shape = ratio / (original / original_sun)
            row.update(
                tycho=original,
                tycho_id=base[body]["distance_id"],
                tycho_solar_id=base["Sun"]["distance_id"],
                printed_factor=distance / original,
                solar_factor=solar / original_sun,
                shape_factor=shape,
                trial_factor=20 * shape,
            )
        yield row


def write(path):
    rows = list(compare(*inputs()))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf8", newline="") as stream:
        writer = csv.DictWriter(
            stream, fieldnames=dict.fromkeys(k for r in rows for k in r), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    write(parser.parse_args().output)
