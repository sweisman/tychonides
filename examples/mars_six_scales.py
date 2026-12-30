"""Compare six solar distances at one illustrative Mars-to-Sun distance ratio."""

import argparse
import csv
from functools import cache
from math import asin, cos, radians, degrees, sin
from pathlib import Path

from mars_scale_geometry import orb

TRIAL_RATIO = 0.69  # Dimensionless classroom example, independent of date and direction.


@cache
def scales():
    with (
        Path(__file__).with_name("distance-scale-inputs.csv").open(encoding="utf8", newline="") as f
    ):
        rows = {r["name"]: r for r in csv.DictReader(f) if r["group"] == "figure"}
    cases = []
    for name in (
        "tycho eccentric radius after Copernicus",
        "tycho adopted mean",
        "longomontanus adopted mean",
    ):
        row = rows[name]
        cases.append((name, float(row["value_exact"]), row["id"]))
    adopted = cases[1][1]
    return [
        *cases,
        ("10 arcseconds boundary", 1 / sin(radians(10 / 3600)), ""),
        ("18 times Tycho", 18 * adopted, ""),
        ("20 times Tycho", 20 * adopted, ""),
    ]


def spatial_ratio(place):
    """Earth–Mars distance in mean solar distances, including model latitude."""
    # Danica computes latitude with the projected distance as the adjacent side.
    return (place["seen_distance"] / orb()) / cos(radians(place["latitude"]))


def comparison(ratio=TRIAL_RATIO):
    for name, mean, source in scales():
        distance = mean * ratio
        parallax = degrees(asin(1 / distance)) * 3600
        yield dict(
            scale=name,
            mean_sun=mean,
            ratio=ratio,
            mars_radii=distance,
            mars_parallax=parallax,
            split_half_radius=0.5 * parallax,
            source=source,
        )


def write(file):
    file.parent.mkdir(parents=True, exist_ok=True)
    rows = list(comparison())
    with file.open("w", encoding="utf8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for r in rows:
            writer.writerow({k: f"{v:.9f}" if isinstance(v, float) else v for k, v in r.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    write(parser.parse_args().output)
