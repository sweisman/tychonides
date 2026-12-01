"""Compare the individual days of Tycho's fifteen determinations of stellar right ascension."""

import argparse
import json
import sqlite3
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

from lunar_inequalities import read, write
from zero_point import instant
from zero_point_select import hours

HERE = Path(__file__).resolve().parent
INPUT = HERE / "zero-point-daily-inputs.csv"
OUTPUT = HERE.parent / "docs" / "figures"


def input_row(db, key, ctx):
    page, expression, value = db.execute(
        "SELECT printed_page,expression,value_exact FROM catalogue WHERE id=?", (key,)
    ).fetchone()
    epoch = ""
    if ctx.get("julian_observing_date"):
        clock = db.execute(
            "SELECT value_exact FROM catalogue WHERE id=?", (ctx["source_clock_id"],)
        ).fetchone()[0]
        epoch = f"{instant(ctx['julian_observing_date'], hours(ctx['daypart'], clock)):.6f}"
    return dict(
        investigation=ctx["investigation"],
        observation=ctx["observation"],
        daytime_sun_id=ctx["daytime_sun_id"],
        observable=ctx["observable"],
        id=key,
        printed_page=page,
        expression=expression,
        exact_arcsec=value,
        alternative_arcsec=ctx.get("reading_alternatives_arcsec", ""),
        hemisphere=ctx.get("hemisphere", ""),
        hemisphere_basis=ctx.get("hemisphere_basis", ""),
        date=ctx.get("julian_observing_date", ""),
        clock_id=ctx.get("source_clock_id", ""),
        jd_ut=epoch,
    )


def select(db):
    rows = [
        input_row(db, key, json.loads(data))
        for key, data in db.execute(
            "SELECT q.id,c.value_json FROM contexts c JOIN quantity_contexts q USING(context_id,scope_id) "
            "WHERE json_extract(c.value_json,'$.study')='zero-point-days'"
        )
    ]
    return order(rows)


def order(rows):
    return sorted(
        rows,
        key=lambda r: (
            int(r["investigation"]),
            int(r["observation"]),
            r["observable"],
            r["jd_ut"],
            r["id"],
        ),
    )


def calculate(rows, sun, ephemeris, results, stars):
    solar = {r["id"]: r for r in sun}
    modern = {r["jd_ut"]: r for r in ephemeris}
    adopted = {r["investigation"]: Fraction(r["right_ascension_arcseconds_exact"]) for r in results}
    hamal = next(r for r in stars if r["hip"] == "9884")
    # The existing stellar reduction gives the mean place at the common end-of-1585 epoch.
    modern_ra = float(hamal["modern_right_ascension_degrees"]) * 3600
    daily, declinations = [], []
    cases = defaultdict(list)
    for r in rows:
        case = str(r["investigation"])
        s = solar[r["daytime_sun_id"]]
        if r["observable"] == "daily right ascension of Hamal":
            value = Fraction(r["exact_arcsec"])
            difference = float(value) - modern_ra
            sun_offset = float(s["ascension_minus_de441_arcsec"]) if s["status"] == "kept" else None
            remainder = (
                difference - sun_offset - float(s["star_apparent_minus_mean_arcsec"])
                if sun_offset is not None
                else None
            )
            cases[case].append(value)
            daily.append(
                dict(
                    investigation=case,
                    observation=r["observation"],
                    daytime_date=s["julian_date"],
                    printed_page=r["printed_page"],
                    result_id=r["id"],
                    expression=r["expression"],
                    daytime_sun_id=r["daytime_sun_id"],
                    result_minus_modern_arcsec=round(difference, 1),
                    sun_minus_modern_arcsec=sun_offset,
                    remainder_arcsec=round(remainder, 1) if remainder is not None else None,
                )
            )
            continue
        reference = float(modern[r["jd_ut"]]["venus_dec"])
        sign = -1 if r["hemisphere"] == "south" else 1
        choices = (
            r["alternative_arcsec"].split("|") if r["alternative_arcsec"] else [r["exact_arcsec"]]
        )
        for value in choices:
            declinations.append(
                dict(
                    investigation=case,
                    observation=r["observation"],
                    date=r["date"],
                    jd_ut=r["jd_ut"],
                    id=r["id"],
                    clock_id=r["clock_id"],
                    printed_page=r["printed_page"],
                    expression=r["expression"],
                    hemisphere=r["hemisphere"],
                    hemisphere_basis=r["hemisphere_basis"],
                    magnitude_arcsec=value,
                    reading_status="uncertain denominator" if len(choices) > 1 else "selected",
                    de441_declination_deg=reference,
                    observed_minus_de441_arcmin=round(
                        (sign * float(Fraction(value)) / 3600 - reference) * 60, 3
                    ),
                )
            )
    for r in daily:
        case = r["investigation"]
        r["case_mean_minus_printed_summary_arcsec"] = str(
            sum(cases[case]) / len(cases[case]) - adopted[case]
        )
    return daily, declinations


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--select", type=Path, metavar="CATALOG")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    if args.select:
        with sqlite3.connect(args.select.resolve().as_uri() + "?mode=ro", uri=True) as db:
            write(INPUT, select(db))
    data = calculate(
        read(INPUT),
        read(OUTPUT / "zero-point-sun.csv"),
        read(HERE / "zero-point-venus-ephemeris.csv"),
        read(HERE / "zero-point-results.csv"),
        read(OUTPUT / "zero-point-stars.csv"),
    )
    for name, records in zip(("days", "venus-declinations"), data, strict=True):
        write(args.output / f"zero-point-{name}.csv", records)
