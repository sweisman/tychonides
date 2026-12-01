"""Reconstruct the nine lunar diameters in the observation logs."""

import argparse
import sqlite3
from datetime import date
from fractions import Fraction
from pathlib import Path

from lunar_inequalities import SITE, read, write
from mars_ephemeris import fetch
from mars_model import jd_ut
from solar_theory import equation_of_time

HERE = Path(__file__).resolve().parent
INPUT = HERE / "lunar-diameter-inputs.csv"
CACHE = HERE / "lunar-diameter-ephemeris.csv"
FIGURES = HERE.parent / "docs/figures"

# Times in local apparent minutes since midnight of the Julian civil date.
# A pair delimits consecutive readings or the surrounding clock entries.
REVIEW = {
    "assertion-v10-f350084815018a68ab39": ("1570-01-16", "", "", "occultation calculation input"),
    "assertion-v10-89085d576976dd4002a4": ("1578-09-16", "40", "70", "sextant during eclipse"),
    "assertion-v10-aad690e5bff9067d490e": ("1578-09-16", "40", "70", "radius during eclipse"),
    "assertion-v10-c399043427f2b88e32a9": (
        "1578-09-16",
        "172",
        "172",
        "sextant and radius after eclipse",
    ),
    "assertion-v11-e8138bae1c80cf3b3fa6": (
        "1586-10-24",
        "413",
        "415",
        "upper and lower horn declinations",
    ),
    "assertion-v11-8514fc68db212f5ea758": (
        "1586-10-24",
        "416",
        "835/2",
        "upper and lower horn declinations",
    ),
    "assertion-v11-aefebe690eab827d065d": (
        "1587-08-18",
        "414",
        "414",
        "lower and upper horn declinations",
    ),
    "assertion-v11-7d3170bac7355334756b": (
        "1587-08-18",
        "433",
        "433",
        "upper and lower horn declinations",
    ),
    "assertion-v11-8112e625a31303620353": (
        "1587-08-18",
        "1306/3",
        "1306/3",
        "upper and lower horn declinations",
    ),
}
BOOK = {
    "assertion-sbrahe-progymnasmata-erara-9894894a1e99da66a421": (
        "1586-10-24",
        "372",
        "372",
        "published diameter at the ninetieth degree",
    ),
    "assertion-sbrahe-progymnasmata-erara-a8902eeb38aed5041d45": (
        "1587-08-18",
        "446",
        "446",
        "published difference of meridian altitudes",
    ),
}


def select(db):
    records = db.execute(
        "SELECT id,printed_page,expression,role,value_exact FROM catalogue "
        "WHERE source_id LIKE 'tycho-oo-%' AND quantity='angular_diameter' AND subject='Moon'"
    )
    rows = {}
    for identifier, page, expression, role, value in records:
        day, start, end, method = REVIEW[identifier]
        rows[identifier] = dict(
            id=identifier,
            page=page,
            expression=expression,
            role=role,
            arcseconds=value,
            julian_date=day,
            first_minute=start,
            last_minute=end,
            method=method,
        )
    if rows.keys() != REVIEW.keys():
        raise ValueError("The catalog selection differs from the reviewed set")
    for identifier, (day, start, end, method) in BOOK.items():
        page, expression, role, value = db.execute(
            "SELECT printed_page,expression,role,value_exact FROM catalogue "
            "WHERE id=? AND quantity='angular_diameter' AND subject='Moon'",
            (identifier,),
        ).fetchone()
        rows[identifier] = dict(
            id=identifier,
            page=page,
            expression=expression,
            role=role,
            arcseconds=value,
            julian_date=day,
            first_minute=start,
            last_minute=end,
            method=method,
        )
    return list(rows[key] for key in (*REVIEW, *BOOK))


def epochs(row):
    if not row["first_minute"]:
        return []
    instants = []
    for field in ("first_minute", "last_minute"):
        mean = jd_ut(date.fromisoformat(row["julian_date"]), float(Fraction(row[field])) / 60)
        instants.append(round(float(mean - equation_of_time(mean)), 6))
    return instants


def cache(rows):
    dates = sorted({jd for row in rows for jd in epochs(row)})
    # The shared fetcher returns the final two numbers. Request azimuth and
    # elevation (4) with disk diameter (13) to put diameter last.
    angles = fetch(dates, "301", quantities="4,13", site=SITE, source="DE441")
    return [
        dict(jd_ut=f"{jd:.6f}", diameter_arcsec=pair[1])
        for jd, pair in zip(dates, angles, strict=True)
    ]


def compare(rows, ephemeris, full_moon):
    diameters = {float(row["jd_ut"]): float(row["diameter_arcsec"]) / 60 for row in ephemeris}
    if diameters.keys() != {jd for row in rows for jd in epochs(row)}:
        raise ValueError("Cached epochs differ from the source clock review")
    low, high = (f(full_moon) for f in (min, max))
    for row in rows:
        value = float(Fraction(row["arcseconds"])) / 60
        bounds = [diameters[jd] for jd in epochs(row)]
        yield dict(
            id=row["id"],
            julian_date=row["julian_date"],
            method=row["method"],
            printed_arcmin=value,
            minus_mean_33_arcmin=value - 33,
            minus_full_table_min_arcmin=value - low,
            minus_full_table_max_arcmin=value - high,
            de441_at_start_arcmin=round(bounds[0], 4) if bounds else "",
            de441_at_end_arcmin=round(bounds[-1], 4) if bounds else "",
            printed_minus_de441_at_start=round(value - bounds[0], 3) if bounds else "",
            printed_minus_de441_at_end=round(value - bounds[-1], 3) if bounds else "",
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--select", type=Path, metavar="CATALOG")
    parser.add_argument("--ephemeris", action="store_true")
    args = parser.parse_args()
    if args.select:
        with sqlite3.connect(args.select.resolve().as_uri() + "?mode=ro", uri=True) as db:
            write(INPUT, select(db))
    inputs = read(INPUT)
    if args.ephemeris:
        write(CACHE, cache(inputs))
    table = [
        2 * float(r["full_moon_arcsec"]) / 60 for r in read(FIGURES / "semidiameters-table.csv")
    ]
    write(FIGURES / "lunar-diameter.csv", list(compare(inputs, read(CACHE), table)))
