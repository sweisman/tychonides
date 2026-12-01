"""At each recorded bearing compare the Sun's or Venus's altitude with DE441 at Uraniborg.

Run offline using the two CSV inputs. --ephemeris refreshes six intervals
per local day from JPL Horizons. --output writes each east/west solution.
"""

import argparse
import json
import math
import sqlite3
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path
from statistics import median

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq

from checked_study_context import check_context, has_study_contexts
from mars_ephemeris import fetch
from mars_model import jd_ut, wrapped
from moon_parallax import sidereal
from refraction_logs import altitude_at, azimuth_at, printed_tables
from refraction_tables import bennett
from solar_theory import equation_of_time
from stellar_catalogs import HERE, read, write

INPUT = HERE / "solar-venus-azimuths.csv"
CACHE = HERE / "solar-venus-azimuth-ephemeris.csv"
SITE = "12.6967,55.90786,0"


def ephemeris(rows, keep_cached=False):
    out = read(CACHE) if keep_cached and CACHE.exists() else []
    present = {(r["target"], r["jd_ut"]) for r in out}
    for body, target in (("Sun", "10"), ("Venus", "299")):
        days = sorted({r["date"] for r in rows if r["target"] == body})
        epochs = sorted(
            {jd_ut(date.fromisoformat(day), h) for day in days for h in range(0, 25, 4)}
        )
        epochs = [jd for jd in epochs if (body, f"{jd:.9f}") not in present]
        if not epochs:
            continue
        coords = fetch(epochs, target, "2", site=SITE, source="DE441")
        out.extend(
            dict(target=body, jd_ut=f"{jd:.9f}", ra=ra, dec=dec)
            for jd, (ra, dec) in zip(epochs, coords, strict=True)
        )
    write(CACHE, out)


def bearings(row):
    a = float(Fraction(row["azimuth_arcsec"])) / 3600
    reference = row["reference"]
    if reference == "east toward south":
        return [("eastern point toward south", float(wrapped(a - 90)))]
    if reference == "north through west or south toward east":
        return [
            ("north through west", float(wrapped(180 - a))),
            ("south toward east", float(wrapped(-a))),
        ]
    if reference == "north toward east":
        return [("north toward east", float(wrapped(a - 180)))]
    if reference.endswith("west"):
        return [("west from south", float(wrapped(a)))]
    if reference.endswith("east"):
        return [("east from south", float(wrapped(-a)))]
    if a in (0, 180):
        return [("on the meridian", a)]
    return [("east from south", float(wrapped(-a))), ("west from south", float(wrapped(a)))]


def sky(day, body, coords):
    origin = jd_ut(date.fromisoformat(day), 0)
    pairs = [coords[body, f"{origin + h / 24:.9f}"] for h in range(0, 25, 4)]
    hours = np.arange(0, 25, 4)
    ra = CubicSpline(hours, np.rad2deg(np.unwrap(np.deg2rad([p[0] for p in pairs]))))
    dec = CubicSpline(hours, [p[1] for p in pairs])

    def horizontal(h):
        jd = origin + h / 24
        ha = float(wrapped(sidereal(jd) - float(ra(h))))
        return azimuth_at(ha, float(dec(h))), altitude_at(ha, float(dec(h)))

    return origin, horizontal


def crossings(bearing, horizontal, grid, azimuths):
    """All forward intersections with the indicated vertical semicircle during this local date."""
    sin = np.sin(np.deg2rad(azimuths - bearing))

    def fn(h):
        return math.sin(math.radians(horizontal(h)[0] - bearing))

    roots = []
    for i in range(len(grid) - 1):
        if sin[i] * sin[i + 1] > 0:
            continue
        h = brentq(fn, grid[i], grid[i + 1], xtol=1e-8)
        az, height = horizontal(h)
        if math.cos(math.radians(az - bearing)) > 0 and not any(
            abs(h - k) < 1e-5 for k, _ in roots
        ):
            roots.append((h, height))
    return roots


def clock_checks(seconds, apparent, daypart):
    for offset, basis in ((0, "midnight"), (12, "noon")):
        indicated = (float(Fraction(seconds)) / 3600 + offset) % 24
        if (daypart == "morning" and indicated >= 12) or (
            daypart == "afternoon" and indicated < 12
        ):
            continue
        yield basis, ((indicated - apparent + 12) % 24 - 12) * 60


def compare(rows, coords):
    sun_table, star_table = printed_tables()
    groups = defaultdict(list)
    for r in rows:
        groups[r["date"], r["target"]].append(r)
    for (day, body), group in groups.items():
        origin, horizontal = sky(day, body, coords)
        grid = np.linspace(0, 24, 49)
        azimuths = np.array([horizontal(h)[0] for h in grid])
        for row in group:
            observed = float(Fraction(row["altitude_arcsec"])) / 3600
            for branch, bearing in bearings(row):
                for h, true in crossings(bearing, horizontal, grid, azimuths):
                    apparent = h + 24 * equation_of_time(origin + h / 24)
                    lift = (observed - true) * 60
                    rr = dict(
                        row,
                        branch=branch,
                        bearing_from_south=bearing,
                        local_apparent_hour=apparent,
                        airless_altitude_deg=true,
                        conditional_lift_arcmin=lift,
                        crossing_matches_daypart=(
                            not row["daypart"]
                            or ((apparent % 24 < 12) == (row["daypart"] == "morning"))
                            if row["daypart"] != "noon"
                            else abs(apparent - 12) < 1 / 60
                        ),
                        tycho_solar_table_arcmin=sun_table(observed) / 60
                        if body == "Sun"
                        else None,
                        tycho_star_table_arcmin=star_table(observed) / 60,
                        standard_refraction_arcmin=float(bennett(observed)) / 60
                        if observed > 0
                        else None,
                    )
                    for c, key in [
                        ("clock_seconds", "clock"),
                        ("corrected_clock_seconds", "corrected_clock"),
                    ]:
                        diffs = (
                            dict(clock_checks(row[c], apparent, row["daypart"])) if row[c] else {}
                        )
                        for basis in ("midnight", "noon"):
                            rr[f"{key}_from_{basis}_minus_crossing_min"] = diffs.get(basis)
                    other = []
                    for c in json.loads(row["other_clock_ids"] or "[]"):
                        other.append(
                            dict(
                                c,
                                minutes_minus_crossing=dict(
                                    clock_checks(c["seconds"], apparent, row["daypart"])
                                ),
                            )
                        )
                    rr["other_clock_checks"] = (
                        json.dumps(other, separators=(",", ":")) if other else ""
                    )
                    yield rr


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ephemeris", action="store_true")
    p.add_argument(
        "--fill-ephemeris", action="store_true", help="fetch only missing Horizons samples"
    )
    p.add_argument("--catalog", type=Path)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    rs = read(INPUT)
    paired = [r for r in rs if r["review"] == "paired"]
    if args.catalog:
        with sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True) as db:
            reviewed = has_study_contexts(db)
            for r in paired:
                if reviewed:
                    ctx = dict(
                        record_type="Horizontal observing pair",
                        observed_body=r["target"],
                        altitude_quantity_id=r["altitude_id"],
                        source_date=r["date"],
                        altitude_point=r["altitude_point"],
                        azimuth_reference=r["reference"],
                        observing_daypart=r["daypart"],
                    )
                    for field in (
                        "azimuth_instrument",
                        "altitude_instrument",
                        "clock_id",
                        "clock_name",
                        "corrected_clock_id",
                    ):
                        ctx[field] = r[field]
                    if r["other_clock_ids"]:
                        ctx["additional_clocks"] = json.loads(r["other_clock_ids"])
                    if r["clock_seconds"] and not r["clock_id"]:
                        ctx["printed_clock_seconds"] = int(r["clock_seconds"])
                    if r["reduced_time_seconds"]:
                        ctx["reduced_time_seconds"] = int(r["reduced_time_seconds"])
                    check_context(db, r["azimuth_id"], "solar-venus-azimuths", ctx)
                    for key, kind in (("altitude_id", "altitude"), ("azimuth_id", "azimuth")):
                        if db.execute(
                            "SELECT quantity,subject FROM catalogue WHERE id=?", (r[key],)
                        ).fetchone() != (kind, r["target"]):
                            raise ValueError(f"Changed {kind} identity at {r[key]}")
                for id, value in [
                    ("azimuth_id", "azimuth_arcsec"),
                    ("altitude_id", "altitude_arcsec"),
                    ("clock_id", "clock_seconds"),
                    ("corrected_clock_id", "corrected_clock_seconds"),
                ]:
                    if r[id] and db.execute(
                        "select value_exact from catalogue where id=?", (r[id],)
                    ).fetchone() != (r[value],):
                        raise ValueError(f"Input changed at {r[id]}")
                for c in json.loads(r["other_clock_ids"] or "[]"):
                    if db.execute(
                        "select value_exact from catalogue where id=?", (c["id"],)
                    ).fetchone() != (c["seconds"],):
                        raise ValueError(f"Clock changed at {c['id']}")
    if args.ephemeris or args.fill_ephemeris:
        ephemeris(paired, keep_cached=not args.ephemeris)
    coords = {(r["target"], r["jd_ut"]): (float(r["ra"]), float(r["dec"])) for r in read(CACHE)}
    out = list(compare(paired, coords))
    if args.output:
        keep = (
            "azimuth_id",
            "target",
            "date",
            "reference",
            "branch",
            "daypart",
            "crossing_matches_daypart",
            "bearing_from_south",
            "local_apparent_hour",
            "airless_altitude_deg",
            "conditional_lift_arcmin",
            "tycho_solar_table_arcmin",
            "tycho_star_table_arcmin",
            "standard_refraction_arcmin",
            "clock_from_midnight_minus_crossing_min",
            "clock_from_noon_minus_crossing_min",
            "corrected_clock_from_midnight_minus_crossing_min",
            "corrected_clock_from_noon_minus_crossing_min",
            "other_clock_checks",
        )
        write(
            args.output,
            [{k: round(r[k], 6) if isinstance(r[k], float) else r[k] for k in keep} for r in out],
        )
    print("Survey", Counter(r["review"] for r in rs))
    for target in ("Sun", "Venus"):
        sample = [r for r in paired if r["target"] == target]
        print(
            target,
            len(sample),
            "pairs on",
            len({r["date"] for r in sample}),
            "days,",
            sum(bool(r["clock_seconds"]) for r in sample),
            "with clocks",
        )
        # A primary summary needs a directed bearing from the meridian in the source.
        primary = [
            r
            for r in out
            if r["target"] == target
            and r["reference"] in ("meridian west", "meridian east", "north toward east")
            and r["crossing_matches_daypart"]
        ]
        unique = Counter(r["azimuth_id"] for r in primary)
        directed = [r for r in primary if unique[r["azimuth_id"]] == 1]
        by_day = defaultdict(list)
        for r in directed:
            by_day[r["date"]].append(r["conditional_lift_arcmin"])
        print(
            "directed one-crossing rows",
            len(directed),
            "days",
            len(by_day),
            "median across daily medians",
            median(median(v) for v in by_day.values()),
        )
        print("directed altitude bands, count and median lift")
        for low, high in ((0, 2), (2, 5), (5, 10), (10, 20), (20, 91)):
            band = [
                r["conditional_lift_arcmin"]
                for r in directed
                if low <= float(Fraction(r["altitude_arcsec"])) / 3600 < high
            ]
            if band:
                print(low, high, len(band), round(median(band), 2))
    print("All conditional branches", len(out))


if __name__ == "__main__":
    main()
