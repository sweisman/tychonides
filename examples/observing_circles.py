"""Reconstruct the November lunar clock series and three revolving-quadrant series at Hven.

--ephemeris refreshes the topocentric Saturn and Venus right ascensions and declinations with
JPL Horizons. Cached positions suffice for ordinary offline use.
"""

import argparse
import csv
import sqlite3
from collections import defaultdict
from datetime import date
from fractions import Fraction
from checked_study_context import check_context, has_study_contexts
from pathlib import Path
from statistics import median

import numpy as np
from scipy.optimize import least_squares
import mars_model as mars
import moon_parallax as moon
from mars_ephemeris import fetch
from equation_of_time import modern_equation, sun as solar_orbit
from mars_parallax_1587 import star_direction, of_date
from refraction_logs import altitude_at, azimuth_at, azimuth_from_declination, star_place, REGULUS
from refraction_tables import bennett

HERE = Path(__file__).parent
VENUS_DAY = date(1586, 12, 22)


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def ephemeris():
    # The clocks are post-noon local apparent time. This UT interval brackets the print.
    times = [mars.julian_day_number(VENUS_DAY) - 0.5 + h / 24 for h in range(15, 20)]
    rows = []
    for name, target in (("Saturn", "6"), ("Venus", "2")):
        places = fetch(times, target, "2", site="12.6967,55.90778,0.0", source="DE441")
        rows.extend(
            (name, f"{jd:.9f}", alpha, delta)
            for jd, (alpha, delta) in zip(times, places, strict=True)
        )
    with (HERE / "azimuth-clock-ephemeris.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("body", "jd_ut", "ra", "dec"))
        writer.writerows(rows)


def january_ephemeris():
    from moon_parallax_ephemeris import table

    day = date(1596, 1, 2)
    times = [mars.julian_day_number(day) - 0.5 + h / 24 for h in range(18, 24)]
    lunar = table(times, "301", "2,20", source="DE441")
    solar = table(times, "10", "2", source="DE441")
    with (HERE / "azimuth-january-ephemeris.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("jd_ut", "moon_ra", "moon_dec", "moon_distance_au", "sun_ra", "sun_dec"))
        for moment, (a, d, r, *_), (sa, sd, *_) in zip(times, lunar, solar, strict=True):
            w.writerow((moment, a, d, r, sa, sd))


def angle(row, field):
    return float(Fraction(row[field])) / 3600


def verify_catalog(filename):
    db = sqlite3.connect(filename.resolve().as_uri() + "?mode=ro", uri=True)
    reviewed = has_study_contexts(db)

    def check(i, exact, expression=None):
        if not i:
            return
        row = db.execute("select expression,value_exact from catalogue where id=?", (i,)).fetchone()
        if row is None or (expression is not None and row[0].split() != expression.split()):
            raise ValueError("Missing or changed catalog expression: " + i)
        if row[1] is None and expression is not None:
            return
        if row[1] is None or Fraction(row[1]) != Fraction(exact):
            raise ValueError("Changed catalog value: " + i)

    try:
        for r in read(HERE / "lunar-clock-altitudes.csv"):
            check(r["id"], r["altitude_arcseconds"])
            check(r["clock_id"], r["clock_seconds"])
            if reviewed:
                if r["instrument"]:
                    check_context(
                        db, r["id"], "horizontal-instruments", {"instrument": r["instrument"]}
                    )
                if not check_context(
                    db,
                    r["id"],
                    "observing-clocks",
                    {"recorded_clock_id": r["clock_id"]},
                    optional=True,
                ):
                    same = db.execute(
                        "select a.event_id=b.event_id from catalogue a,catalogue b where a.id=? and b.id=?",
                        (r["id"], r["clock_id"]),
                    ).fetchone()
                    if same != (1,):
                        raise ValueError("Clock association differs at " + r["id"])
        for r in read(HERE / "lunar-armillary-declinations.csv"):
            check(r["id"], r["value_arcseconds"], r["expression"])
            check(r["clock_id"], r["clock_seconds"])
            if reviewed:
                check_context(
                    db,
                    r["id"],
                    "observing-clocks",
                    dict(
                        recorded_clock_id=r["clock_id"], part=r["part"], meaning="lunar declination"
                    ),
                )
        for r in read(HERE / "azimuth-january-1596.csv"):
            check(r["id"], r["value_exact"], r["expression"])
            if reviewed:
                check_context(
                    db,
                    r["id"],
                    "observing-clocks",
                    dict(
                        meaning=r["quantity"],
                        body=r["body"],
                        part=r["part"],
                        instrument=r["instrument"],
                        reference=r["reference"],
                        source_value=r["value_exact"],
                    ),
                )
        for r in read(HERE / "azimuth-clock-series.csv"):
            check(r["clock_id"], r["clock_seconds"])
            check(r["azimuth_or_hour_angle_id"], r["angle_arcseconds"])
            check(r["altitude_id"], r["altitude_arcseconds"])
        check("assertion-v11-9c6ee99516b269dd8844", 357)
        check("assertion-v11-776b7b307c8c3043a1a2", 180)
        for r in moon.observations():
            if not r["side"]:
                continue
            check(r["altitude_id"], r["altitude_arcseconds_exact"], r["altitude_expression"])
            check(r["azimuth_id"], r["azimuth_arcseconds_exact"], r["azimuth_expression"])
            check(r["clock_id"], r["clock_seconds"], r["clock_expression"])
    finally:
        db.close()


def lunar():
    day = date(1586, 11, 24)
    path = moon.track(day)
    # One observation of the azimuth may accompany two altitudes. Use each azimuth once.
    anchors = {
        r["azimuth_id"]: r
        for r in moon.observations()
        if r["julian_date"] == day.isoformat() and r["side"] == "west"
    }
    late = []
    for row in anchors.values():
        opts = [s for s in moon.candidates(row, path) if s["hour_basis"] == "from midnight"]
        if len(opts) != 1:
            raise ValueError("Ambiguous lunar clock anchor")
        late.append(opts[0]["late"])
    print(
        f"Lunar clock on {day}, {len(late)} westward azimuths, clock less modern apparent time: median {median(late):+.3f} min, range {min(late):+.3f} to {max(late):+.3f} min"
    )
    results = defaultdict(list)
    for row in read(HERE / "lunar-clock-altitudes.csv"):
        if row["part"] == "unspecified":
            continue
        clock = next(
            t
            for basis, t in moon.clock_instants(day, row["clock_seconds"], path)
            if basis == "from midnight"
        )
        h = angle(row, "clock_seconds")
        drift = 5.95 * (h + 12) / 24
        between_checks = -2 + (5.95 + 2) * (h - 7.25) / (12 - 7.25)
        answer = []
        for correction in (median(late), min(late), max(late), drift, between_checks):
            seen = moon.place(path, clock - correction / 1440)
            limb = moon.offset(row["part"], seen) * seen["semidiameter"]
            apparent, _ = moon.refracted(seen["altitude"] + limb)
            diff = (angle(row, "altitude_arcseconds") - apparent) * 60
            answer.append(
                (
                    diff,
                    seen["horizontal"] * 60 * (1 - diff / (seen["parallax"] * 60)),
                    seen["horizontal"] * 60,
                )
            )
        results[row["instrument"] or "instrument unstated"].append(answer)
    for name, group in results.items():
        avg = np.mean(group, axis=0)
        print(
            f"{name}, {len(group)} clocked heights: mean observed less DE441 {avg[0, 0]:+.2f}′, horizontal parallax {avg[0, 1]:.2f}′ (clock endpoints {avg[1, 1]:.2f}′, {avg[2, 1]:.2f}′), noon-to-noon drift {avg[3, 1]:.2f}′, Regulus-to-noon drift {avg[4, 1]:.2f}′, modern {avg[0, 2]:.2f}′"
        )
    decls = read(HERE / "lunar-armillary-declinations.csv")
    dres = []
    conditional = []
    for k in sorted({r["clock_id"] for r in decls}):
        paired = [r for r in decls if r["clock_id"] == k]
        assert len(paired) == 2
        seconds = paired[0]["clock_seconds"]
        h = float(Fraction(seconds)) / 3600
        clock = next(
            t for basis, t in moon.clock_instants(day, seconds, path) if basis == "from midnight"
        )
        jd = clock - (-2 + 7.95 * (h - 7.25) / 4.75) / 1440
        seen = moon.place(path, jd)
        ap_h, _ = moon.refracted(seen["altitude"])

        def dec(height, azimuth):
            rad = np.deg2rad(height)
            az = np.deg2rad(azimuth)
            return np.rad2deg(
                np.arcsin(
                    np.sin(moon.LATITUDE) * np.sin(rad)
                    - np.cos(moon.LATITUDE) * np.cos(rad) * np.cos(az)
                )
            )

        middle = np.mean([angle(r, "value_arcseconds") for r in paired])
        res = (middle - dec(ap_h, seen["azimuth"])) * 60
        parall = (path.moon(jd)[1] - dec(seen["altitude"], seen["azimuth"])) * 60
        dres.append(res)
        conditional.append(seen["horizontal"] * 60 * (1 - res / parall))
    print(
        f"Armillary lunar declinations: {len(dres)} edge midpoints, recorded minus refracted center {np.mean(dres):+.2f}′ ({min(dres):+.2f} to {max(dres):+.2f}); treating the midpoint as the center gives {np.mean(conditional):.2f}′ horizontal parallax"
    )


def star(hip, jd):
    row = next(r for r in read(HERE / "mars-kassel-stars.csv") if r["hip"] == hip)
    vec = of_date(star_direction(row, jd), jd)
    return float(np.rad2deg(np.arctan2(vec[1], vec[0])) % 360), float(np.rad2deg(np.arcsin(vec[2])))


def apparent(day, hours):
    start = mars.jd_ut(day, hours)
    return start - modern_equation(start) / 1440


def solar_meridian(z, y):
    noon = apparent(date(1587, 3, 12), 12)

    def model(indicated, zero):
        angle = indicated - zero
        ha = angle
        for _ in range(5):
            _, lon, eps, _ = solar_orbit(noon + ha / 360)
            dec = np.rad2deg(np.arcsin(np.sin(np.deg2rad(eps)) * np.sin(np.deg2rad(lon))))
            rate = (azimuth_at(ha + 0.001, dec) - azimuth_at(ha - 0.001, dec)) / 0.002
            ha -= (azimuth_at(ha, dec) - angle) / rate
        h = altitude_at(ha, dec)
        return h + float(bennett(h)) / 3600

    def residual(params):
        return (y - [model(a, params[0]) + params[1] for a in z]) * 60

    best = least_squares(residual, [0, 0], diff_step=1e-3)
    res = best.fun
    se = np.sqrt(np.sum(res**2) / (len(z) - 2) * np.linalg.inv(best.jac.T @ best.jac)[0, 0])
    print(
        f"March 12 solar zero including changing declination: {best.x[0] * 60:+.2f}′ west, within-series standard error {se * 60:.2f}′; altitude offset {best.x[1] * 60:+.2f}′, RMS {np.mean(res**2) ** 0.5:.2f}′"
    )


def circles():
    series = read(HERE / "azimuth-clock-series.csv")
    coords = read(HERE / "azimuth-clock-ephemeris.csv")

    def position(name, jd):
        chosen = [r for r in coords if r["body"] == name]
        times = [float(r["jd_ut"]) for r in chosen]
        if not min(times) <= jd <= max(times):
            raise ValueError("Clock outside ephemeris")
        return tuple(
            float(np.interp(jd, times, [float(r[k]) for r in chosen])) for k in ("ra", "dec")
        )

    def apparent_jd(row):
        # Local apparent solar time equals mean local time plus equation of time.
        from equation_of_time import modern_equation

        start = mars.jd_ut(VENUS_DAY, 12 + angle(row, "clock_seconds"))
        return start - modern_equation(start) / 1440

    clock = []
    for r in series:
        if r["target"] != "Saturn":
            continue
        jd = apparent_jd(r)
        for _ in range(4):
            alpha, _ = position("Saturn", jd)
            jd -= (
                moon.wrapped(moon.sidereal(jd) - alpha + angle(r, "angle_arcseconds")) / 360.985647
            )
        clock.append((apparent_jd(r) - jd) * 1440)
    print("Dec. 22 Saturn clock, minutes:", *(round(x, 3) for x in clock))
    aries = next(r for r in series if r["target"] == "bright star of Aries")
    start = jd = apparent_jd(aries)
    for _ in range(4):
        ra, _ = star("9884", jd)
        jd -= moon.wrapped(moon.sidereal(jd) - ra + angle(aries, "angle_arcseconds")) / 360.985647
    print(f"Aries check if 21° 5½′ is equatorial meridian distance: {(start - jd) * 1440:+.3f} min")
    venus = []
    for r in series:
        if r["target"] != "Venus":
            continue
        jd = apparent_jd(r) - median(clock) / 1440
        alpha, delta = position("Venus", jd)
        hour = moon.wrapped(moon.sidereal(jd) - alpha)
        h = angle(r, "altitude_arcseconds")
        a = angle(r, "angle_arcseconds")
        venus.append(
            (
                h,
                (a - azimuth_at(hour, delta)) * 60,
                (h - altitude_at(hour, delta)) * 60,
                float(bennett(h)) / 60,
            )
        )
    print(
        "Venus: altitude deg, azimuth less modern arcmin, inferred lift arcmin, modern lift arcmin"
    )
    for row in venus:
        print(*(round(x, 2) for x in row))
    sun = [r for r in series if r["target"] == "Sun"]
    z = np.array([angle(r, "angle_arcseconds") * (-1 if r["side"] == "east" else 1) for r in sun])
    y = np.array([angle(r, "altitude_arcseconds") for r in sun])
    a, b, _ = np.polyfit(z, y, 2)
    print(f"March 12 Sun: apparent vertex {(-b / (2 * a)) * 60:+.2f}′ west of indicated zero")
    solar_meridian(z, y)
    reg = [r for r in series if r["target"] == "heart of Leo"]
    _, delta = star_place(REGULUS, reg[0]["day"])
    diffs = []
    for r in reg:
        h = angle(r, "altitude_arcseconds")
        a = angle(r, "angle_arcseconds")
        calculated = azimuth_from_declination(h - float(bennett(h)) / 3600, delta)
        diffs.append((calculated - a) * 60)  # positive west
    print(
        f"January 16 Regulus, assumed standard refraction: mean signed azimuth residual {np.mean(diffs):+.2f}′ west, range {min(diffs):+.2f}′ to {max(diffs):+.2f}′"
    )


def lunar_circles():
    nights = {
        "1586-10-25": "from midnight",
        "1586-11-12": "from noon",
        "1586-11-18": "from noon of the day before",
        "1586-11-24": "from midnight",
        "1587-08-31": "from noon",
        "1587-09-06": "from noon",
    }
    for iso, basis in nights.items():
        day = date.fromisoformat(iso)
        path = moon.track(day)
        readings = {
            r["azimuth_id"]: r for r in moon.observations() if r["julian_date"] == iso and r["side"]
        }
        offsets = []
        zeros = []
        for r in readings.values():
            matches = [x for x in moon.candidates(r, path) if x["hour_basis"] == basis]
            if len(matches) != 1:
                continue
            offsets.append(matches[0]["late"])
            if iso == "1586-10-25":
                hours = angle(r, "clock_seconds")
                lead = 5.5 * (hours - 4.5) / (10 + 21 / 60 - 4.5)
                jd = (
                    next(
                        j
                        for k, j in moon.clock_instants(day, r["clock_seconds"], path)
                        if k == basis
                    )
                    - lead / 1440
                )
                seen = moon.place(path, jd)
                zeros.append(
                    (
                        angle(r, "azimuth_arcseconds_exact")
                        - seen["azimuth"]
                        - moon.limb_shift(r["limb"], seen)
                    )
                    * 60
                )
        if offsets:
            print(
                f"{iso} clock assuming zero circle error, {len(offsets)}/{len(readings)} crossings: {median(offsets):+.2f} min ({min(offsets):+.2f} to {max(offsets):+.2f})"
            )
        if zeros:
            print(
                f"October 25 revolving zero, clock drift from 4h30 to 10h21: {np.mean(zeros):+.2f}′ west, range {min(zeros):+.2f}′ to {max(zeros):+.2f}′"
            )


def january():
    data = read(HERE / "azimuth-january-1596.csv")
    hourly = read(HERE / "azimuth-january-ephemeris.csv")

    def values(field):
        return np.array([float(x[field]) for x in hourly])

    t = values("jd_ut")
    path = moon.Track(
        t,
        values("moon_ra"),
        values("moon_dec"),
        values("moon_distance_au") * moon.AU,
        t,
        values("sun_ra"),
        values("sun_dec"),
    )
    lower = {}
    upper = {}
    clocks = []
    alt_res = []
    parallaxes = []
    for group in sorted({x["group"] for x in data if x["body"] == "Moon"}, key=int):
        rows = [r for r in data if r["group"] == group]
        f = {r["quantity"]: r for r in rows}
        if "clock" not in f:
            r = rows[0]
            target = upper if r["part"] == "upper limb" else lower
            target[r["instrument"]] = angle(r, "value_exact")
            continue
        start = apparent(date(1596, 1, 2), 12 + angle(f["clock"], "value_exact"))
        a = -angle(f["azimuth"], "value_exact")
        (jd,) = moon.crossings(path, a, "western", start - 0.025, start + 0.025)
        clocks.append((start - jd) * 1440)
        seen = moon.place(path, jd)
        for r in rows:
            if r["quantity"] != "altitude":
                continue
            expected, _ = moon.refracted(
                seen["altitude"] + moon.offset(r["part"], seen) * seen["semidiameter"]
            )
            diff = (angle(r, "value_exact") - expected) * 60
            alt_res.append(diff)
            parallaxes.append(seen["horizontal"] * 60 * (1 - diff / (seen["parallax"] * 60)))
    print(
        f"Jan 2 Moon, 6 crossings, conditional clock lead {median(clocks):+.2f} min ({min(clocks):+.2f} to {max(clocks):+.2f}); 12 limb-height differences mean {np.mean(alt_res):+.2f}′, horizontal parallax {np.mean(parallaxes):.2f}′"
    )
    print(
        "Steel minus revolving at the transit, lower and upper limb:",
        *((g["steel instrument"] - g["revolving quadrant"]) * 60 for g in (lower, upper)),
    )
    alde = [x for x in data if x["body"] == "Aldebaran"]
    transit = next(r for r in alde if r["reference"] == "star at meridian")
    start = jd = apparent(date(1596, 1, 3), 12 + angle(transit, "value_exact"))
    for _ in range(4):
        ra, dec = star("21421", jd)
        jd -= moon.wrapped(moon.sidereal(jd) - ra) / 360.985647
    lead = (start - jd) * 1440
    az = []
    alts = []
    for group in {r["group"] for r in alde if r["reference"] != "star at meridian"}:
        f = {r["quantity"]: r for r in alde if r["group"] == group}
        j = apparent(date(1596, 1, 3), 12 + angle(f["clock"], "value_exact")) - lead / 1440
        ha = moon.wrapped(moon.sidereal(j) - ra)
        h = angle(f["altitude"], "value_exact")
        az.append((-angle(f["azimuth"], "value_exact") - azimuth_at(ha, dec)) * 60)
        alts.append((h - altitude_at(ha, dec)) * 60 - float(bennett(h)) / 60)
    print(
        f"Jan 3 Aldebaran: meridian clock lead {lead:+.2f} min; 5 east azimuths, zero {np.mean(az):+.2f}′ west ({min(az):+.2f} to {max(az):+.2f}); height less refracted star {np.mean(alts):+.2f}′"
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ephemeris", action="store_true")
    p.add_argument("--january-ephemeris", action="store_true")
    p.add_argument("--lunar-only", action="store_true")
    p.add_argument("--catalog", type=Path)
    args = p.parse_args()
    if args.catalog:
        verify_catalog(args.catalog)
    if args.ephemeris:
        ephemeris()
    if args.january_ephemeris:
        january_ephemeris()
    lunar()
    if not args.lunar_only:
        circles()
        lunar_circles()
        january()


if __name__ == "__main__":
    main()
