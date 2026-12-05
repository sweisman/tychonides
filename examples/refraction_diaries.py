"""Compare solar sights in the cited diaries with the four northern stars of OO XI, p. 223.

The normal run works offline. --fetch-ephemeris refreshes the short geocentric solar
declination cache from Horizons. --catalog verifies the stellar reductions by identity.
"""

import argparse
import csv
import sqlite3
from collections import defaultdict
from contextlib import closing
from datetime import date
from pathlib import Path

import numpy as np

from mars_ephemeris import fetch
from mars_model import jd_ut
from refraction_components import inputs
from refraction_logs import (
    MODERN_SOLAR_PARALLAX,
    TYCHO_SOLAR_PARALLAX,
    altitude_from_azimuth,
    azimuth_from_declination,
    hour_angle_on,
    lifted,
    printed_tables,
)
from refraction_tables import bennett, write_csv
from solar_theory import equation_of_time

HERE = Path(__file__).parent
CACHE = HERE / "refraction-diary-ephemeris.csv"
MATCH_RADIUS = 0.5  # Degrees, half the spacing of Tycho's final tables.


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def verify_solar_events(sights, database):
    with closing(sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        for sight in sights:
            if not sight["event_id"]:
                continue
            found = sorted(
                db.execute(
                    "SELECT quantity, value_exact FROM catalogue WHERE event_id=? "
                    "AND source_id='tycho-oo-11' AND printed_page=2 AND subject='Sun' "
                    "AND quantity IN ('altitude','declination') AND unit='arcsecond'",
                    (sight["event_id"],),
                )
            )
            expected = [
                ("altitude", sight["altitude_arcseconds"]),
                ("declination", str(abs(int(sight["signed_declination_arcseconds"])))),
            ]
            if found != expected:
                raise ValueError(f"Solar sight differs from catalog event {sight['event_id']}")


def apparent_jd(day, hours):
    mean = jd_ut(date.fromisoformat(day), hours)
    return mean - equation_of_time(mean)


def fetch_cache(sights):
    epochs = [
        (day, hour, apparent_jd(day, hour))
        for day in sorted({r["julian_date"] for r in sights})
        for hour in (0, 6, 12, 18, 24)
    ]
    places = fetch([jd for _, _, jd in epochs], "10", "2", source="DE441")
    write_csv(
        CACHE,
        [
            {"julian_date": day, "apparent_hour": hour, "jd_ut": f"{jd:.6f}", "dec_degrees": dec}
            for (day, hour, jd), (_, dec) in zip(epochs, places, strict=True)
        ],
    )


def solar_lift(sight, samples):
    """Use the hour implied by the two instruments to interpolate the Sun's declination."""
    h = int(sight["altitude_arcseconds"]) / 3600
    observed = int(sight["signed_declination_arcseconds"]) / 3600
    azimuth = azimuth_from_declination(h, observed)
    hours, values = zip(*samples, strict=True)
    if hours != (0, 6, 12, 18, 24):
        raise ValueError(f"Incomplete solar ephemeris for {sight['julian_date']}")
    declination = values[2]
    sign = 1 if sight["half"] == "PM" else -1
    for _ in range(3):
        hour = 12 + sign * hour_angle_on(azimuth, declination) / 15
        declination = float(np.interp(hour, hours, values))
    true = altitude_from_azimuth(azimuth, declination)
    return (
        h,
        declination,
        lifted(h, true, MODERN_SOLAR_PARALLAX) / 60,
        lifted(h, true, TYCHO_SOLAR_PARALLAX) / 60,
    )


def calculate(sights, places, groups):
    stars = {}
    for case, fields in groups.items():
        if case.endswith(", reduction 2") and "upper altitude" in fields:
            pole = groups["Pole altitude, reduction 2"]["latitude"]
            low, high = fields["lower altitude"], fields["upper altitude"]
            difference = low - high + 180 * 3600 - 2 * pole
            if difference != fields["tabulated refraction"]:
                raise ValueError(f"Stellar reduction differs from the diary for {case}")
            stars[case.removesuffix(", reduction 2")] = (
                float(low / 3600),
                float(high / 3600),
                float(difference / 60),
            )
    samples = defaultdict(list)
    for row in places:
        samples[row["julian_date"]].append((int(row["apparent_hour"]), float(row["dec_degrees"])))
    solar, stellar = printed_tables()
    results = []
    for sight in sights:
        h, dec, modern, historical = solar_lift(sight, samples[sight["julian_date"]])
        result = dict(sight) | {
            "reference_declination_degrees": f"{dec:.7f}",
            "solar_refraction_arcmin": f"{modern:.3f}",
            "solar_with_tycho_parallax_arcmin": f"{historical:.3f}",
            "printed_solar_arcmin": f"{solar(h) / 60:.3f}",
            "printed_stellar_arcmin": f"{stellar(h) / 60:.3f}",
        }
        name = min(stars, key=lambda star: abs(h - stars[star][0]))
        low, high, differential = stars[name]
        if abs(h - low) <= MATCH_RADIUS:
            # The log gives R(low) - R(high). Transfer the Sun to the star's lower
            # altitude and subtract estimated upper-culmination refraction for like units.
            transfer = (bennett(low) - bennett(h)) / 60
            upper = bennett(high) / 60
            result.update(
                star=name,
                star_altitude_degrees=f"{low:.6f}",
                star_differential_arcmin=f"{differential:.3f}",
                solar_altitude_transfer_arcmin=f"{transfer:.3f}",
                upper_star_refraction_arcmin=f"{upper:.3f}",
                unadjusted_sun_minus_star_arcmin=f"{modern - differential:.3f}",
                sun_minus_star_arcmin=f"{modern + transfer - upper - differential:.3f}",
                sun_minus_star_tycho_parallax_arcmin=f"{historical + transfer - upper - differential:.3f}",
            )
        results.append(result)
    return results


def plot(results, path):
    import matplotlib.pyplot as plt

    matches = [r for r in results if "star" in r]
    labels = [f"{r['julian_date']} {r['half']}   {r['altitude_expr']}" for r in matches]
    y = np.arange(len(matches))
    small = [float(r["sun_minus_star_arcmin"]) for r in matches]
    large = [float(r["sun_minus_star_tycho_parallax_arcmin"]) for r in matches]
    fig, ax = plt.subplots(figsize=(8, 4.3), layout="constrained")
    ax.axvline(0, color="0.70", lw=1)
    ax.axvline(4.5, color="#6e366c", ls="--", lw=1.5, label="Tycho's reported 4½′")
    ax.hlines(y, small, large, color="0.77", lw=1)
    ax.scatter(small, y, color="#00699a", label="8.8″ solar parallax", zorder=3)
    ax.scatter(large, y, color="#a2541d", marker="s", label="3′ solar parallax", zorder=3)
    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    ax.set_xlabel("Solar minus stellar refraction at matched altitude (arcminutes)")
    ax.set_title("Nine solar sights compared with four northern stars", loc="left")
    ax.spines[["top", "right", "left"]].set_visible(False)
    fig.legend(loc="outside lower center", ncols=3, frameon=False)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE.parent / "docs/figures")
    parser.add_argument("--catalog", type=Path)
    parser.add_argument("--fetch-ephemeris", action="store_true")
    parser.add_argument("--tables-only", action="store_true")
    args = parser.parse_args()
    sights = read(HERE / "refraction-diary-sights.csv")
    if args.catalog:
        verify_solar_events(sights, args.catalog)
    if args.fetch_ephemeris:
        fetch_cache(sights)
    results = calculate(sights, read(CACHE), inputs(args.catalog))
    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(args.output / "refraction-diary-comparison.csv", results)
    if not args.tables_only:
        plot(results, args.output / "refraction-diary-comparison.png")
    for row in results:
        if row.get("star"):
            print(
                row["julian_date"],
                row["half"],
                row["altitude_expr"],
                row["star"],
                row["sun_minus_star_arcmin"],
                row["sun_minus_star_tycho_parallax_arcmin"],
            )


if __name__ == "__main__":
    main()
