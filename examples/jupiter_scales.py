"""Test fixed Jupiter proportions at labeled clocks and with Tycho's time tables."""

import argparse
import csv
from fractions import Fraction
from functools import cache
from pathlib import Path

import body_sizes
import equation_of_time as eot
import jupiter_orb as orb
import planet_scales


def ratios():
    bodies, distances = planet_scales.inputs()
    tycho = {r["body"]: r for r in bodies}
    j = tycho["Jupiter"]
    inferred = body_sizes.distance_for(
        Fraction(j["ratio_exact"]), Fraction(j["diameter_arcseconds_exact"])
    )
    sun = float(Fraction(tycho["Sun"]["distance_semidiameters_exact"]))
    result = {**orb.SCALES, "disk": sun / inferred}
    for r in planet_scales.compare(bodies, distances):
        if r["configuration"] == "mean" and r["body"] == "Jupiter":
            result[r["scale"]] = float(1 / r["ratio"])
    return result


@cache
def full_table():
    return {row[0]: row[-1] for row in eot.table()}


def minutes(clock, longitude):
    """Apparent minus even time, retaining each table's zero."""
    if clock == "labeled":
        return 0.0
    if clock == "full":
        # There is no numeric 30 Pisces cell. Interpolate across it, as for eclipses.
        return eot.printed_equation(full_table(), longitude)
    if clock == "second":
        return eot.quadrant(eot.second_table(), longitude)
    raise ValueError(clock)


def clocks(clock):
    equinoxes, items = orb.solar.inputs()

    def anchor(row):
        raw = orb.solar.printed_instant(row, apparent=False)
        return raw - minutes(clock, orb.solar.TARGETS[row["item"]]) / 1440

    sun = orb.solar.Model(items, equinoxes, instant=anchor)
    ledger = Path(__file__).resolve().parents[1] / "docs/figures/jupiter-screen.csv"
    with ledger.open(encoding="utf8", newline="") as stream:
        rows = orb.sample(csv.DictReader(stream), orb.worksheets())
    for r in rows:
        # Solve for even time at the eccentric Sun's longitude. Use this same
        # clock for both downstream choices of annual displacement.
        labeled = r["jd_ut"]
        for _ in range(4):
            r["jd_ut"] = labeled - minutes(clock, sun.longitude(r["jd_ut"])) / 1440
    return sun, rows


def solve(sun, rows):
    models, _ = orb.solve(sun, rows, scales=ratios())
    return [r for r in models if r["path"] == "compound"]


def write(path):
    rows = []
    for clock in ("labeled", "full", "second"):
        sun, sample = clocks(clock)
        rows.extend(dict(clock=clock, **r) for r in solve(sun, sample))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    write(parser.parse_args().output)
