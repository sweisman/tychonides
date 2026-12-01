"""Reproduce the two-star extension and the January 16–17 alignment from catalog readings.

With --catalog PATH, regenerate the source-linked input. The default runs
offline using the same DE441 cache and corrections as the original study.
"""

import argparse
import csv
from fractions import Fraction
import math
from pathlib import Path
import sqlite3

import numpy as np

import mars_parallax_1583 as campaign
import mars_parallax_1583_select as selection
import mars_parallax_1587 as base

HERE = Path(__file__).resolve().parent
INPUT = HERE / "mars-parallax-1583-extension.csv"
KNEE, ARMPIT = 32246, 37740
EXTRA = {
    "star in upper knee of Gemini": KNEE,
    "star in knee of northern Gemini": KNEE,
    "star in armpit of lower Gemini": ARMPIT,
    "star in shoulder of lower Gemini": ARMPIT,
}
# Hipparcos new reduction (VizieR I/311/hip2), degrees at 1991.25, proper motions in mas/year.
ASTROMETRY = {
    KNEE: ("eps Gem", 100.98304103, 25.13115545, -5.57, -12.36),
    ARMPIT: ("kap Gem", 116.11195230, 24.39812909, -23.39, -54.57),
}


def select(db):
    rows, rejected, _ = selection.select(db, selection.STARS | EXTRA)
    wanted = [dict(row, use="parallax") for row in rows if row["hip"] in (ARMPIT, KNEE)]
    for id_, page, star, expr, value, event in selection.candidates(db, "angular_separation"):
        if not (star == "heart of Leo" and page == 243):
            continue
        clock = selection.timed(db, id_, event, page)
        if str(clock["julian_date"]) == "1583-01-17" and clock["daypart"] == "after_midnight":
            wanted.append(
                dict(
                    clock,
                    use="alignment",
                    id=id_,
                    printed_page=page,
                    star=star,
                    hip=49669,
                    expression=expr,
                    event_id=event,
                    separation_arcseconds_exact=value,
                    session="morning",
                )
            )
    if sum(r["use"] == "alignment" for r in wanted) != 1:
        raise ValueError("Expected the single 5 o'clock Regulus distance on p. 243")
    return wanted, [r for r in rejected if r["hip"] in (KNEE, ARMPIT)]


def extend_sky():
    sky = campaign.Sky()
    for hip, (name, ra, dec, pmra, pmdec) in ASTROMETRY.items():
        years = 8.75 / 3600000
        sky.stars[str(hip)] = dict(
            star=name,
            ra_degrees=ra + pmra * years / math.cos(math.radians(dec)),
            dec_degrees=dec + pmdec * years,
            pm_ra_mas_per_year=pmra,
            pm_dec_mas_per_year=pmdec,
        )
    return sky


def study(rows):
    sky = extend_sky()
    additions = [r for r in rows if r["use"] == "parallax"]
    earlier = campaign.read("mars-parallax-1583-readings.csv")
    for label, selected in [
        ("Knee", [r for r in additions if int(r["hip"]) == KNEE]),
        ("Armpit", [r for r in additions if int(r["hip"]) == ARMPIT]),
        ("Two stars", additions),
        ("Six stars", earlier + additions),
    ]:
        print(
            label,
            len(selected),
            "readings, horizontal parallax and internal SE (arcsec)",
            base.implied(campaign.evaluate(sky, selected))[:2],
        )
    first = next(
        r
        for r in earlier
        if r["night"] == "1583-01-16"
        and r["hip"] == "25428"
        and Fraction(r["clock_seconds"]) == 27000
    )
    last = next(r for r in rows if r["use"] == "alignment")
    pair = campaign.evaluate(sky, [first, last])
    t0, t1 = (r["jd"] for r in pair)
    m, _ = sky.planet(t1)
    m = base.of_date(m, t1)
    a, b = (base.of_date(base.star_direction(sky.stars[k], t1), t1) for k in ("25428", "49669"))
    pole = np.cross(a, b)
    cross = math.degrees(math.asin(m @ pole / np.linalg.norm(pole))) * 60
    motion = sky.distance(t1, "25428", air=None) - sky.distance(t0, "25428", air=None)
    sep = base.angle(a, b)
    print("Evening and dawn angles (arcsec)", [r["observed"] for r in pair])
    print("Foot-to-Mars motion, star arc, cross-track:", motion, sep, cross)
    factor = sum(r["factor"] for r in pair)
    residual = sum(r["left"] for r in pair)
    print("Joint parallax factor, residual, implied parallax:", factor, residual, residual / factor)
    print("Refracted minus airless sum:", sum(r["refraction"] for r in pair))
    print(
        "Clock sensitivity:",
        [
            (delta, round(sum(r["left"] for r in alt) / sum(r["factor"] for r in alt), 1))
            for delta in (-5, 5)
            for alt in [campaign.evaluate(sky, [first, last], shift=lambda *_, delta=delta: delta)]
        ],
    )
    p, k = (base.of_date(base.star_direction(sky.stars[h], t1), t1) for h in ("37826", str(ARMPIT)))
    print(
        "Armpit minus Pollux: RA seconds of time, declination degrees",
        math.degrees(math.atan2(k[1], k[0]) - math.atan2(p[1], p[0])) * 240,
        math.degrees(math.asin(k[2]) - math.asin(p[2])),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path)
    args = parser.parse_args()
    if args.catalog:
        with sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True) as db:
            chosen, rejected = select(db)
        print(
            "Explicitly named stars omitted under the original timing and session rules:",
            len(rejected),
        )
        selection.write(INPUT, ["use", *selection.FIELDS], chosen)
    with INPUT.open(newline="", encoding="utf-8") as f:
        study(list(csv.DictReader(f)))
