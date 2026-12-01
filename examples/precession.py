"""Recompute the advances in chapter II of the Progymnasmata, pp. 253–254."""

import argparse
import math
import sqlite3
from fractions import Fraction
from pathlib import Path

from lunar_inequalities import read, write
from mars_parallax_1587 import star_direction

HERE = Path(__file__).resolve().parent
INPUT = HERE / "precession-inputs.csv"
MODERN = HERE / "precession-modern.csv"
FIGURES = HERE.parent / "docs/figures"
PREFIX = "assertion-sbrahe-progymnasmata-erara-"
# Each ID identifies one occurrence in the edition. The scan separately gives
# Ptolemy's advance as 21 degrees 23 minutes, where the edition has 21m.
ITEMS = {
    "sidereal": ("10b4b0414d808275d2c3", 253),
    "tropical": ("c069c19830f8e2490e73", 253),
    "copernicus": ("61401b834fa3e6084e13", 253),
    "tycho_spica": ("83c4dce4d3d61e774284", 253),
    "hipparchus": ("ad7562f4ecec6bd53b0d", 253),
    "tycho_regulus": ("03e9daf6315828cf0afc", 253),
    "battani": ("7a2028d2a6f640edc250", 253),
    "timocharis": ("a36248e423b58438d7e4", 254),
    "ptolemy": ("5ce4720f54037f138b24", 254),
    "years_copernicus": ("81473a7117ced07f0253", 253),
    "years_hipparchus": ("df73228e4075fe950670", 253),
    "years_hipparchus_battani": ("253c29c78e3719c75edd", 254),
    "years_battani": ("af2bb648bff54e0a76d9", 254),
    "years_timocharis": ("19d9e15318f79c881ade", 254),
    "years_ptolemy": ("9a0a149a9795a51364fa", 254),
    "advance_ptolemy_edition": ("10dbfec3558964ece781", 254),
    "advance_timocharis": ("591f15e442b8eabbb648", 254),
}
# Julian epoch in astronomical year numbering. For the BCE places use the
# whole interval printed from 1585; the al-Battani subinterval is also tested.
PLACES = {
    "copernicus": (1515, 65474, 180),
    "tycho_spica": (1585, 65474, 180),
    "hipparchus": (-128, 49669, 90),
    "tycho_regulus": (1585, 49669, 120),
    "battani": (880, 49669, 120),
    "timocharis": (-294, 65474, 150),
    "ptolemy": (139, 65474, 150),
}


def select(db):
    for name, (suffix, page) in ITEMS.items():
        identifier = PREFIX + suffix
        expression, unit, value = db.execute(
            "SELECT expression,unit,value_exact FROM catalogue WHERE id=?", (identifier,)
        ).fetchone()
        yield dict(
            item=name, id=identifier, page=page, expression=expression, unit=unit, value_exact=value
        )


def modern_positions():
    import erfa  # Optional, needed only to rebuild the modern cache.

    stars = {int(r["hip"]): r for r in read(HERE / "meridian-stars-catalog.csv")}
    for name, (epoch, hip, _) in PLACES.items():
        jd = 2451545 + (epoch - 2000) * 365.25
        x, y, _ = erfa.ltecm(epoch) @ star_direction(stars[hip], jd)
        # Centered one-Julian-year change in general precession in longitude.
        rate = erfa.p06e(jd, 182.625)[12] - erfa.p06e(jd, -182.625)[12]
        yield dict(
            item=name,
            epoch=epoch,
            hip=hip,
            mean_longitude_degrees=f"{math.degrees(math.atan2(y, x)) % 360:.7f}",
            general_precession_arcsec_per_year=f"{math.degrees(rate) * 3600:.6f}",
        )


def calculate(source, modern):
    values = {r["item"]: Fraction(r["value_exact"]) for r in source if r["value_exact"]}
    positions = {r["item"]: r for r in modern}
    if positions.keys() != PLACES.keys():
        raise ValueError("Missing or unexpected modern stellar position")
    places, longitudes = [], {}
    for name, (epoch, hip, sign) in PLACES.items():
        record = positions[name]
        if (int(record["epoch"]), int(record["hip"])) != (epoch, hip):
            raise ValueError(f"Modern identification or epoch differs for {name}")
        alternatives = (
            [("third", Fraction(67, 3)), ("fifth", Fraction(111, 5))]
            if name == "timocharis"
            else [("", values[name] / 3600)]
        )
        for variant, degrees in alternatives:
            key = f"{name}_{variant}" if variant else name
            longitude = longitudes[key] = degrees + sign
            reference = float(record["mean_longitude_degrees"])
            places.append(
                dict(
                    observer=key,
                    epoch=epoch,
                    hip=hip,
                    historical_degrees_exact=str(longitude),
                    modern_degrees=reference,
                    historical_minus_modern_arcmin=round(60 * (float(longitude) - reference), 2),
                )
            )
    comparisons = []
    for name, start, end in (
        ("copernicus", "copernicus", "tycho_spica"),
        ("hipparchus", "hipparchus", "tycho_regulus"),
        ("hipparchus_battani", "hipparchus", "battani"),
        ("battani", "battani", "tycho_regulus"),
        ("timocharis", "timocharis_third", "tycho_spica"),
        ("timocharis", "timocharis_fifth", "tycho_spica"),
        ("ptolemy", "ptolemy", "tycho_spica"),
    ):
        years = values["years_" + name]
        advance = (longitudes[end] - longitudes[start]) * 3600
        comparisons.append(
            dict(
                start=start,
                end=end,
                printed_years=years,
                advance_arcsec_exact=str(advance),
                arcsec_per_year=round(float(advance / years), 5),
            )
        )
    return (
        places,
        comparisons,
        1296000 * (values["sidereal"] - values["tropical"]) / values["sidereal"],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--select", type=Path, metavar="CATALOG")
    parser.add_argument("--modern", action="store_true", help="refresh using PyERFA 2.0.1.5")
    args = parser.parse_args()
    if args.select:
        with sqlite3.connect(args.select.resolve().as_uri() + "?mode=ro", uri=True) as db:
            write(INPUT, list(select(db)))
    if args.modern:
        write(MODERN, list(modern_positions()))
    places, rates, year_rate = calculate(read(INPUT), read(MODERN))
    write(FIGURES / "precession-places.csv", places)
    write(FIGURES / "precession-rates.csv", rates)
    print(f"Sidereal and tropical years give {float(year_rate):.5f} arcseconds per tropical year.")
