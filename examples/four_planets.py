"""Run Longomontanus's four planetary canons from their epochs and compare with the log and DE441."""

import argparse
from datetime import date
from fractions import Fraction
from functools import cache
from pathlib import Path

import numpy as np

from four_planets_select import PLANETS
import longomontanus_mars as mars
import longomontanus_sun as solar
import mars_model as mm
from later_comets import read, write, jd as comet_jd, separation, unit
from mars_ephemeris import fetch

HERE = Path(__file__).resolve().parent
LOWER = ("Venus", "Mercury")
TARGET = {"Mercury": "1", "Venus": "2", "Jupiter": "5", "Saturn": "6"}
REFERENCE = HERE / "four-planet-ephemeris.csv"


def deg(value):
    return float(Fraction(value))


def sex(expression):
    nums = [float(n) for n in expression.split()]
    if len(nums) == 4:
        return nums[0] * 30 + nums[1] + nums[2] / 60 + nums[3] / 3600
    return nums[0] + nums[1] / 60 + nums[2] / 3600


def folded(a):
    return abs(float(mm.wrapped(a)))


def interp(fn, a):
    lo = int(np.floor(a))
    f = a - lo
    if f < 1e-12:
        return fn(lo)
    return (1 - f) * fn(lo) + f * fn(lo + 1)


@cache
def canon():
    motions = {}
    for row in read(HERE / "four-planet-epochs.csv"):
        motions[row["planet"], row["motion"]] = (
            sex(row["epoch"]),
            solar.tabled_rate(sex(row["thousand_years"]), 1000, sex(row["daily"])),
        )

    def simple(name):
        return {(r["planet"], int(r["sign"]), int(r["degree"])): r for r in read(HERE / name)}

    inner = {
        (r["planet"], r["table"], int(r["half"]), int(r["degree"])): r
        for r in read(HERE / "inferior-planet-latitude-canon.csv")
    }
    return (
        motions,
        simple("four-planet-longitude-canon.csv"),
        simple("superior-planet-latitude-canon.csv"),
        inner,
    )


def lookup(table, planet, argument, column):
    def entry(n):
        sign = min(5, n // 30)
        return deg(table[planet, sign, n - 30 * sign][column])

    return interp(entry, folded(argument))


def inferior_latitude(planet, eccentric, orb):
    """Use the corresponding half of each proportional and latitude canon (book II, ch. 25)."""
    inner = canon()[3]
    arg = (eccentric + (16 if planet == "Venus" else 0)) % 360
    latitude = 0.0
    for kind in ("declination", "reflexion"):
        if kind == "declination":
            half = int(arg >= 180)
            prop_arg = folded(2 * (arg % 180)) / 2
            orb_arg = folded(orb)
        else:
            half = int(90 <= arg < 270)
            prop_arg = folded(arg) if not half else 180 - folded(arg)
            # Each half has its own three proportional columns. In the second half
            # they run from zero at 90 to the maximum at 180.
            if half:
                prop_arg = 90 - prop_arg
            orb_arg = orb % 360

        def proportional(n, kind=kind, half=half):
            col = min(2, n // 30)
            return deg(inner[planet, kind, half, n - 30 * col][f"proportion_{col}"])

        def term(n, kind=kind, half=half):
            if kind == "declination":
                col = min(5, n // 30)
                sign = (
                    (1 if planet == "Venus" else -1) * (-1 if half else 1) * (-1 if col >= 3 else 1)
                )
            else:
                col = min(11, n // 30)
                sign = (
                    (1 if planet == "Venus" else -1) * (-1 if half else 1) * (-1 if col >= 6 else 1)
                )
            return sign * deg(inner[planet, kind, half, n - 30 * col][f"angle_{col}"])

        latitude += interp(proportional, prop_arg) * interp(term, orb_arg)
    return latitude


def place(planet, jd):
    motions, longitudes, superior_latitudes, _ = canon()
    days = mars.table_days(jd)

    def mean(name):
        zero, rate = motions[planet, name]
        return (zero + rate * days) % 360

    anomaly = mean("eccentric anomaly")
    mean_sun, sun_anomaly = mars.sun().mean(days)
    equinox = mars.sun().equinox(days)
    first = lookup(longitudes, planet, anomaly, "first_equation") * (-1 if anomaly < 180 else 1)
    proportion = lookup(longitudes, planet, anomaly, "proportion")
    if planet in LOWER:
        eccentric = (mean_sun + first) % 360
        orb = (mean("orb anomaly") - first) % 360
    else:
        eccentric = (mean("longitude") + first) % 360
        orb = (mean_sun + mars.sun().center(sun_anomaly) - eccentric) % 360
    equation = lookup(longitudes, planet, orb, "orb_equation") + proportion * lookup(
        longitudes, planet, orb, "excess"
    )
    if orb > 180:
        equation = -equation
    longitude = (eccentric + equation + equinox) % 360
    if planet in LOWER:
        latitude = inferior_latitude(planet, anomaly + first, orb)
    else:
        nodal = (eccentric - mean("north node")) % 360
        weight = lookup(superior_latitudes, planet, nodal, "proportion")
        latitude = weight * lookup(
            superior_latitudes, planet, orb, "north" if nodal < 180 else "south"
        )
    return longitude, latitude


def epochs(places):
    return sorted({(r["planet"], float(r["jd_ut"])) for r in places})


def refresh(places):
    out = []
    for p in PLANETS:
        times = [t for planet, t in epochs(places) if planet == p]
        for t, (lon, lat) in zip(times, fetch(times, TARGET[p], source="DE441"), strict=True):
            out.append(dict(planet=p, jd_ut=t, longitude=lon, latitude=lat))
    write(REFERENCE, out)


def venus_distances(refresh_cache=False):
    rows = read(HERE / "venus-1610-distances.csv")
    epochs = [comet_jd(1610, r["julian_date"], r["local_hour"]) for r in rows]
    cache_path = HERE / "venus-1610-ephemeris.csv"
    if refresh_cache:
        angles = {}
        for body, target in [("Sun", "10"), ("Venus", "2")]:
            angles[body] = fetch(epochs, target, site="12.57,55.7167,0", source="DE441")
        write(
            cache_path,
            [
                dict(jd_ut=t, sun_longitude=a, sun_latitude=b, venus_longitude=c, venus_latitude=d)
                for t, (a, b), (c, d) in zip(epochs, angles["Sun"], angles["Venus"], strict=True)
            ],
        )
    records = read(cache_path)
    for row, t, modern in zip(rows, epochs, records, strict=True):
        if float(modern["jd_ut"]) != t:
            raise ValueError("Venus distance epoch mismatch")
        modern_sep = separation(
            unit(float(modern["sun_longitude"]), float(modern["sun_latitude"])),
            unit(float(modern["venus_longitude"]), float(modern["venus_latitude"])),
        )
        days = mars.table_days(t)
        mean, anomaly = mars.sun().mean(days)
        sun_lon = mean + mars.sun().center(anomaly) + mars.sun().equinox(days)
        theory_sep = separation(unit(sun_lon, 0), unit(*place("Venus", t)))
        printed = float(row["distance_arcmin"])
        print(
            "1610 separation",
            row["julian_date"],
            "theory / Horizons minus printed (arcmin)",
            round(theory_sep - printed, 2),
            round(modern_sep - printed, 2),
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()
    rows = read(HERE / "four-planet-log.csv")
    if args.refresh:
        refresh(rows)
    ephem = {(r["planet"], float(r["jd_ut"])): r for r in read(REFERENCE)}
    if set(ephem) != set(epochs(rows)):
        raise ValueError("Cached epochs differ from the catalog selection")
    output = []
    for row in rows:
        p, t = row["planet"], float(row["jd_ut"])
        q = row["quantity"].removeprefix("ecliptic_")
        axis = 0 if q == "longitude" else 1
        theory = place(p, t)[axis]
        modern = float(ephem[p, t][q])
        historical = deg(row["degrees_exact"])
        shift = ""
        if row["time_basis"].startswith("nominal"):
            shift = round(
                max(
                    60 * abs(float(mm.wrapped(place(p, t + offset)[axis] - theory)))
                    for offset in (-0.5, 0.5)
                ),
                3,
            )
        calendar_shift = ""
        if not row["calendar"] and row["julian_date"] >= "1599-01-01":
            calendar_shift = round(60 * float(mm.wrapped(place(p, t - 10)[axis] - historical)), 3)
        output.append(
            dict(
                **row,
                theory_degrees=round(theory, 7),
                modern_degrees=modern,
                theory_minus_log_arcmin=round(60 * float(mm.wrapped(theory - historical)), 3),
                modern_minus_log_arcmin=round(60 * float(mm.wrapped(modern - historical)), 3),
                theory_minus_modern_arcmin=round(60 * float(mm.wrapped(theory - modern)), 3),
                twelve_hour_sensitivity_arcmin=shift,
                gregorian_alternative_theory_minus_log_arcmin=calendar_shift,
            )
        )
    if args.output:
        write(args.output, output)
    for p in PLANETS:
        for q in ("ecliptic_longitude", "ecliptic_latitude"):
            group = [r for r in output if r["planet"] == p and r["quantity"] == q]
            if not group:
                continue
            w = [deg(r["date_weight"]) for r in group]
            print(
                p,
                q,
                len(group),
                round(sum(w)),
                len([r for r in group if r["time_basis"].startswith("printed")]),
                [
                    round(float(np.average(np.square([r[k] for r in group]), weights=w)) ** 0.5, 2)
                    for k in (
                        "theory_minus_log_arcmin",
                        "modern_minus_log_arcmin",
                        "theory_minus_modern_arcmin",
                    )
                ],
            )
    venus_distances(args.refresh)
    for planet, day, h in [
        ("Saturn", "1591-03-17", 19.5),
        ("Jupiter", "1591-04-14", 23),
        ("Venus", "1607-04-14", 20.5),
        ("Mercury", "1607-04-14", 20.5),
    ]:
        print("worked example", planet, place(planet, mm.jd_ut(date.fromisoformat(day), h)))


if __name__ == "__main__":
    main()
