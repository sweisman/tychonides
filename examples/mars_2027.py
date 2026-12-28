"""Conditional forecasts from Danica for the 2027 Mars experiment.

No readings or plate fits enter here. All dates are Gregorian, at nominal
noon on the meridian of the historical tables.
"""

import argparse
import csv
from datetime import date
from functools import cache
from math import asin, cos, radians, degrees, sin
from pathlib import Path

import longomontanus_mars as lm
import longomontanus_sun as ls
from mars_scale_geometry import orb


def noon(day):
    return day.toordinal() + 1721425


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


def forecasts(day):
    for path, theory in lm.theories().items():
        p = theory.place(noon(day) - ls.EPOCH)
        projected = p["seen_distance"] / orb()
        ratio = spatial_ratio(p)
        for name, mean, source in scales():
            distance = mean * ratio
            parallax = degrees(asin(1 / distance)) * 3600
            yield dict(
                gregorian=day.isoformat(),
                path=path,
                scale=name,
                mean_sun=mean,
                longitude=p["longitude"],
                latitude=p["latitude"],
                projected_ratio=projected,
                ratio=ratio,
                mars_radii=distance,
                mars_parallax=parallax,
                split_half_radius=0.5 * parallax,
                source=source,
            )


def write(file):
    file.parent.mkdir(parents=True, exist_ok=True)
    rows = [row for i in range(1, 29) for row in forecasts(date(2027, 2, i))]
    with file.open("w", encoding="utf8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for r in rows:
            writer.writerow({k: f"{v:.9f}" if isinstance(v, float) else v for k, v in r.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    write(parser.parse_args().output)
