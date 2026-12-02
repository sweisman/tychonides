"""Reconstruct the Sun–Venus sextant angle at Copenhagen in December 1610."""

import argparse
from fractions import Fraction
from pathlib import Path

from later_comets import CPH, jd, read, separation, unit, write
from mars_ephemeris import fetch
from planetary_parallax import modern, tycho
from refraction_tables import load

HERE = Path(__file__).parent
CACHE = HERE / "venus-1610-horizon.csv"
OFFSETS = (-15, -5, 0, 5, 15)
SITE = f"{CPH},55.7167,0"


def refresh():
    rows = []
    for r in read(HERE / "venus-1610-distances.csv"):
        for offset in OFFSETS:
            hour = Fraction(r["local_hour"]) + Fraction(offset, 60)
            rows.append(
                dict(
                    date=r["julian_date"],
                    minutes_from_1420=offset,
                    jd_ut=jd(1610, r["julian_date"], hour),
                )
            )
    for body, target in (("sun", "10"), ("venus", "2")):
        coordinates = fetch(
            [r["jd_ut"] for r in rows], target, quantities="4", site=SITE, source="DE441"
        )
        for row, (az, alt) in zip(rows, coordinates, strict=True):
            row[body + "_az"], row[body + "_alt"] = az, alt
    write(CACHE, rows)


def apparent(height, rule):
    """Solve apparent altitude = airless altitude + tabulated refraction."""
    seen = height
    for _ in range(20):
        updated = height + rule(seen) / 3600
        if abs(updated - seen) < 1e-11:
            return updated
        seen = updated
    raise ArithmeticError(f"Refraction did not converge at {height} degrees")


def comparison(row, reading, rules, basis):
    sun_az, sun_alt, venus_az, venus_alt = (
        float(row[key]) for key in ("sun_az", "sun_alt", "venus_az", "venus_alt")
    )
    airless = separation(unit(sun_az, sun_alt), unit(venus_az, venus_alt))
    out = []
    for name, sun, venus in rules:
        seen_sun, seen_venus = apparent(sun_alt, sun), apparent(venus_alt, venus)
        sep = separation(unit(sun_az, seen_sun), unit(venus_az, seen_venus))
        out.append(
            dict(
                date=reading["julian_date"],
                reading_id=reading["id"],
                epoch_basis=reading["epoch_basis"],
                time_case=basis,
                minutes_from_1420=round(float(row["minutes_from_1420"]), 4),
                rule=name,
                solar_airless_alt_deg=round(sun_alt, 5),
                venus_airless_alt_deg=round(venus_alt, 5),
                solar_lift_arcmin=round(60 * (seen_sun - sun_alt), 4),
                venus_lift_arcmin=round(60 * (seen_venus - venus_alt), 4),
                apparent_separation_arcmin=round(sep, 4),
                airless_separation_arcmin=round(airless, 4),
                refraction_change_arcmin=round(sep - airless, 4),
                recorded_arcmin=reading["distance_arcmin"],
                calculated_minus_recorded_arcmin=round(sep - float(reading["distance_arcmin"]), 4),
            )
        )
    return out


def study():
    import numpy as np
    from scipy.optimize import brentq

    tables = load()

    def sun(h):
        return tycho(tables["Tycho", "Sun", ""], h)

    def star(h):
        return tycho(tables["Tycho", "fixed stars", ""], h)

    rules = [
        ("airless", lambda h: 0, lambda h: 0),
        ("Tycho Sun and fixed stars", sun, star),
        ("Tycho Sun and Longomontanus mean for Venus", sun, lambda h: (sun(h) + star(h)) / 2),
        ("Bennett standard", modern, modern),
    ]
    observations = {r["julian_date"]: r for r in read(HERE / "venus-1610-distances.csv")}
    cache = read(CACHE)
    if [(r["date"], int(r["minutes_from_1420"])) for r in cache] != [
        (d, m) for d in observations for m in OFFSETS
    ]:
        raise ValueError("Incomplete Copenhagen horizon cache")
    result = []
    for row in cache:
        offset = float(row["minutes_from_1420"])
        if offset in (-5, 5):
            continue
        result.extend(
            comparison(
                row,
                observations[row["date"]],
                rules,
                "nominal" if offset == 0 else "clock sensitivity",
            )
        )
    # Interpolate each local direction only inside the five-minute bracket. The
    # same solar altitude also has the same lift under each fixed atmosphere.
    ref = next(r for r in cache if r["date"] == "1610-12-12" and r["minutes_from_1420"] == "0")
    day = "1610-12-15"
    near = [r for r in cache if r["date"] == day and abs(int(r["minutes_from_1420"])) <= 5]
    coords = {}
    for key in ("sun_az", "sun_alt", "venus_az", "venus_alt"):
        coords[key] = np.polynomial.Polynomial.fit([-5, 0, 5], [float(r[key]) for r in near], 2)
    minute = brentq(lambda t: coords["sun_alt"](t) - float(ref["sun_alt"]), -5, 5)
    matched = {k: v(minute) for k, v in coords.items()} | dict(minutes_from_1420=minute)
    result.extend(
        comparison(matched, observations[day], rules, "same modeled solar altitude as Dec 12")
    )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--refresh", action="store_true", help="request airless azimuth and elevation from Horizons"
    )
    parser.add_argument(
        "--output", type=Path, default=HERE.parent / "docs/figures/venus-1610-refraction.csv"
    )
    args = parser.parse_args()
    if args.refresh:
        refresh()
    write(args.output, study())
