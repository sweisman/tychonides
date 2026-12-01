"""Set the clock from a lunar limb crossing and compare the other heights in the log."""

import argparse
import json
import sqlite3
from collections import defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path
from statistics import median

from scipy.optimize import brentq

import moon_parallax as moon
from lunar_inequalities import read, write
from moon_parallax_ephemeris import table

HERE = Path(__file__).resolve().parent
INPUT = HERE / "lunar-session-inputs.csv"
CACHE = HERE / "lunar-session-ephemeris.csv"
OUTPUT = HERE.parent / "docs/figures"


def select(db):
    rows = []
    for key, page, expr, mag, data in db.execute(
        "SELECT q.id,c.printed_page,c.expression,c.value_exact,s.value_json FROM contexts s "
        "JOIN quantity_contexts q USING(context_id,scope_id) JOIN catalogue c ON c.id=q.id "
        "WHERE json_extract(s.value_json,'$.study')='lunar-clock-series'"
    ):
        ctx = json.loads(data)
        role = ctx["observable"]
        clock = ctx["source_clock_id"]
        seconds = db.execute("SELECT value_exact FROM catalogue WHERE id=?", (clock,)).fetchone()[0]
        if seconds is not None and Fraction(seconds) != Fraction(ctx["reviewed_clock_seconds"]):
            raise ValueError("Clock reading changed: " + clock)
        if (
            role != "limb at meridian"
            and mag is not None
            and Fraction(mag) != Fraction(ctx["reviewed_angle_arcseconds"])
        ):
            raise ValueError("Angle changed: " + key)
        rows.append(
            dict(
                day=ctx["julian_date"],
                segment=ctx["clock_segment"],
                role=role,
                part=ctx["part"],
                side=ctx.get("side_of_meridian", ""),
                instrument=ctx.get("instrument", ""),
                printed_page=page,
                id=key,
                expression=expr,
                arcseconds=ctx["reviewed_angle_arcseconds"],
                clock_id=clock,
                clock_seconds=ctx["reviewed_clock_seconds"],
                clock_basis=ctx["clock_basis"],
            )
        )
    return sorted(rows, key=lambda r: (r["day"], r["segment"], r["clock_id"], r["role"], r["id"]))


def refresh(inputs):
    held = moon.load_ephemeris()
    epochs = sorted(
        {
            j
            for r in inputs
            for j in moon.window(date.fromisoformat(r["day"]))
            if f"{j:.6f}" not in held
        }
    )
    planets = table(epochs, "301", "2,20")
    solar = table(epochs, "10", "2")
    write(
        CACHE,
        [
            dict(
                jd_ut=f"{j:.6f}",
                moon_ascension_degrees=m[0],
                moon_declination_degrees=m[1],
                moon_distance_au=m[2],
                sun_ascension_degrees=s[0],
                sun_declination_degrees=s[1],
            )
            for j, m, s in zip(epochs, planets, solar, strict=True)
        ],
    )


def clock_time(day, r, path):
    return dict(moon.clock_instants(day, r["clock_seconds"], path))[r["clock_basis"]]


def clock_lead(r, day, path, limb):
    indicated = clock_time(day, r, path)
    sign = -1 if r["side"] == "east" else 1
    target = sign * float(Fraction(r["arcseconds"])) / 3600

    def difference(jd):
        seen = moon.place(path, jd)
        shift = 0 if limb == "centre" else moon.limb_shift(limb, seen)
        return moon.wrapped(seen["azimuth"] + shift - target)

    # The source identifies the branch. Search within an hour of the clock on
    # that branch, rejecting a wrap across north or a missing crossing.
    a, b = indicated - 1 / 24, indicated + 1 / 24
    left, right = difference(a), difference(b)
    if left * right > 0 or abs(left - right) > 180:
        return None
    crossing = brentq(difference, a, b, xtol=1e-9, rtol=1e-15)
    return (indicated - crossing) * 1440


def session_track(day, held):
    times = moon.window(day)
    eph = [held[f"{jd:.6f}"] for jd in times]

    def column(key):
        return [float(row[key]) for row in eph]

    return moon.Track(
        times,
        column("moon_ascension_degrees"),
        column("moon_declination_degrees"),
        [x * moon.AU for x in column("moon_distance_au")],
        times,
        column("sun_ascension_degrees"),
        column("sun_declination_degrees"),
    )


def calculate(rows, extra):
    held = {**moon.load_ephemeris(), **{r["jd_ut"]: r for r in extra}}
    groups = defaultdict(list)
    for r in rows:
        groups[r["day"], r["segment"]].append(r)
    clocks = []
    heights = []
    for (iso, segment), group in sorted(groups.items()):
        day = date.fromisoformat(iso)
        path = session_track(day, held)
        anchors = [r for r in group if r["role"] != "altitude"]
        limbs = (
            ("eastern", "centre", "western")
            if any(r["part"] == "unspecified" for r in anchors)
            else ("as stated",)
        )
        for limb in limbs:
            offsets = []
            for r in anchors:
                selected = limb if r["part"] == "unspecified" else r["part"]
                offset = clock_lead(r, day, path, selected)
                if offset is not None:
                    offsets.append(offset)
                clocks.append(
                    dict(
                        day=iso,
                        segment=segment,
                        assumed_limb=limb,
                        anchor_id=r["id"],
                        clock_id=r["clock_id"],
                        clock_lead_minutes=round(offset, 3) if offset is not None else None,
                    )
                )
            if not offsets:
                continue
            lead = median(offsets)
            for r in group:
                if r["role"] != "altitude":
                    continue
                apparent_clock = clock_time(day, r, path)
                seen = moon.place(path, apparent_clock - lead / 1440)
                parts = {
                    "unspecified": ("lower", "centre", "upper"),
                    "lower horn or lower limb": ("lower horn", "lower limb"),
                }.get(r["part"], (r["part"],))
                for part in parts:
                    alt = seen["altitude"] + moon.offset(part, seen) * seen["semidiameter"]
                    refracted, _ = moon.refracted(alt)
                    err = (float(Fraction(r["arcseconds"])) / 3600 - refracted) * 60
                    parallax = seen["horizontal"] * 60 * (1 - err / (seen["parallax"] * 60))
                    heights.append(
                        dict(
                            day=iso,
                            segment=segment,
                            assumed_azimuth_limb=limb,
                            part=part,
                            altitude_id=r["id"],
                            clock_id=r["clock_id"],
                            instrument=r["instrument"],
                            anchors=len(offsets),
                            median_clock_lead_minutes=round(lead, 3),
                            measured_minus_refracted_de441_arcmin=round(err, 3),
                            conditional_horizontal_parallax_arcmin=round(parallax, 3),
                            de441_horizontal_parallax_arcmin=round(seen["horizontal"] * 60, 3),
                        )
                    )
    return clocks, heights


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--select", type=Path, metavar="CATALOG")
    parser.add_argument("--ephemeris", action="store_true")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    if args.select:
        with sqlite3.connect(args.select.resolve().as_uri() + "?mode=ro", uri=True) as db:
            write(INPUT, select(db))
    records = read(INPUT)
    if args.ephemeris:
        refresh(records)
    for name, results in zip(
        ("crossings", "heights"), calculate(records, read(CACHE)), strict=True
    ):
        write(args.output / f"lunar-session-{name}.csv", results)
