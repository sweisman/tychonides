"""Ask whether Tycho's noon altitudes of the Sun can tell an eccentric circle from an ellipse.

    python examples/sun_path_shape.py --output docs/figures

Tycho's Sun moves evenly on a circle whose center lies off the Earth. The
modern Sun moves on an ellipse. A circle with twice the ellipse's
eccentricity gives the same first inequality, and the two then differ by
three quarters of an arcminute in longitude at most, halfway between the
apogee and the points a quarter of the way round.

The study of the Sun's noon altitude through the year sets each day's logged
altitude beside a modern ephemeris, which follows the ellipse. This script
reads those published days. It works out the height by which a Sun on the
circle would stand above the Sun on the ellipse at each noon, and asks what
share of that pattern the days show: none for the ellipse, all of it for the
circle. An offset that depends on the altitude alone, as refraction and
parallax do, is the same in spring and in autumn at one declination. The fit
gives such an offset a polynomial in the declination.

The elements of the ellipse are those of Meeus, Astronomical Algorithms
(1998), chapters 22 and 25, for each day. The tables need NumPy.
"""

import argparse
import csv
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
DAYS = HERE.parent / "docs/figures/sun-year-days.csv"
ARCSEC = math.degrees(1) * 3600
APART = 120  # A day is used when it lies within this many arcseconds of the median of all days.
HALVES = ((1586, 1590), (1591, 1595))
FIELDS = ["quantity", "value", "error"]


def elements(julian_day):
    """Eccentricity, longitude of the Sun's apogee, and obliquity, in degrees, on a day."""
    centuries = (julian_day - 2451545.0) / 36525
    e = 0.016708634 - 0.000042037 * centuries - 0.0000001267 * centuries**2
    apogee = 102.93735 + 1.71946 * centuries + 0.00046 * centuries**2
    tilt = 23.4392911 - 0.0130042 * centuries - 1.64e-7 * centuries**2 + 5.04e-7 * centuries**3
    return e, apogee, tilt


def on_circle(anomaly, eccentricity):
    """True anomaly from the apogee on a circle whose center lies off the Earth."""
    return math.atan2(math.sin(anomaly), eccentricity + math.cos(anomaly))


def on_ellipse(anomaly, e):
    """True anomaly from the apogee on an ellipse, from the mean anomaly from the apogee."""
    mean = anomaly - math.pi
    eccentric = mean
    for _ in range(50):
        eccentric = mean + e * math.sin(eccentric)
    perigee = 2 * math.atan2(
        math.sqrt(1 + e) * math.sin(eccentric / 2), math.sqrt(1 - e) * math.cos(eccentric / 2)
    )
    return perigee + math.pi


def mean_anomaly(true, e):
    """Mean anomaly from the apogee on an ellipse, from the true anomaly from the apogee."""
    perigee = true - math.pi
    eccentric = 2 * math.atan2(
        math.sqrt(1 - e) * math.sin(perigee / 2), math.sqrt(1 + e) * math.cos(perigee / 2)
    )
    return eccentric - e * math.sin(eccentric) + math.pi


def ahead(anomaly, e):
    """Arcseconds by which a circle of twice the eccentricity leads the ellipse in longitude."""
    lead = on_circle(anomaly, 2 * e) - on_ellipse(anomaly, e)
    return ((lead + math.pi) % (2 * math.pi) - math.pi) * ARCSEC


def lift(longitude, declination, apogee, e, tilt):
    """Arcseconds by which the Sun on the circle stands north of the Sun on the ellipse."""
    anomaly = mean_anomaly(math.radians(longitude - apogee), e)
    return (
        ahead(anomaly, e)
        * math.sin(math.radians(tilt))
        * math.cos(math.radians(longitude))
        / math.cos(math.radians(declination))
    )


def parts(longitude, declination, apogee, e, tilt):
    """The lift in two parts: one the same on both sides of the solstice, one that changes sign.

    The Sun has one declination at a longitude and at the longitude as far on the other side
    of the solstice. An offset that depends on the altitude cannot be told from the first part.
    """
    here = lift(longitude, declination, apogee, e, tilt)
    there = lift(180.0 - longitude, declination, apogee, e, tilt)
    return (here + there) / 2, (here - there) / 2


def fit(days, degree):
    """Share of the pattern in the days' residuals, its error, and the scatter of one day.

    The residuals are fitted with a polynomial in the declination and the pattern together.
    """
    declination = np.array([day["declination"] for day in days]) / 23.5
    design = np.column_stack(
        [declination**power for power in range(degree + 1)] + [[day["pattern"] for day in days]]
    )
    residual = np.array([day["residual"] for day in days])
    solution, *_ = np.linalg.lstsq(design, residual, rcond=None)
    left = residual - design @ solution
    freedom = len(days) - design.shape[1]
    scatter = math.sqrt(float(left @ left) / freedom)
    error = scatter * math.sqrt(float(np.linalg.inv(design.T @ design)[-1, -1]))
    return float(solution[-1]), error, scatter


def read():
    """The published days with the pattern of each."""
    days = []
    with DAYS.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            longitude = float(row["de441_longitude_degrees"])
            declination = float(row["de441_declination_degrees"])
            e, apogee, tilt = elements(float(row["jd_ut"]))
            same, turned = parts(longitude, declination, apogee, e, tilt)
            anomaly = mean_anomaly(math.radians(longitude - apogee), e)
            days.append(
                {
                    "year": int(row["julian_date"][:4]),
                    "longitude": longitude,
                    "declination": declination,
                    "residual": float(row["log_minus_de441_arcsec"]),
                    "lead": ahead(anomaly, e),
                    "pattern": same + turned,
                    "turned": turned,
                    # A step in longitude moves the right ascension, and so the Sun's own time.
                    "seconds": ahead(anomaly, e)
                    * math.cos(math.radians(tilt))
                    / math.cos(math.radians(declination)) ** 2
                    / 15,
                }
            )
    return days


def study():
    """Rows of the summary table."""
    days = read()
    middle = float(np.median([day["residual"] for day in days]))
    used = [day for day in days if abs(day["residual"] - middle) < APART]
    rows = [
        ("Days of the study of the Sun's noon altitude", len(days), ""),
        (f"Days within {APART}″ of the median of all days", len(used), ""),
        (
            "Largest lead of the circle in longitude, arcseconds",
            f"{max(abs(day['lead']) for day in used):.1f}",
            "",
        ),
        (
            "Largest difference in noon altitude, arcseconds",
            f"{max(abs(day['pattern']) for day in used):.1f}",
            "",
        ),
        (
            "Largest part that changes sign across the solstice, arcseconds",
            f"{max(abs(day['turned']) for day in used):.1f}",
            "",
        ),
        (
            "Root mean square of that part, arcseconds",
            f"{math.sqrt(sum(day['turned'] ** 2 for day in used) / len(used)):.1f}",
            "",
        ),
        (
            "Largest difference in the equation of time, seconds",
            f"{max(abs(day['seconds']) for day in used):.1f}",
            "",
        ),
    ]
    for name, degree in (("the same at every altitude", 0), ("a curve of the second degree", 2)):
        share, error, _scatter = fit(used, degree)
        rows.append(
            (f"Share of the circle, offset in altitude {name}", f"{share:.2f}", f"{error:.2f}")
        )
    share, error, scatter = fit(used, 4)
    rows.append(
        (
            "Share of the circle, offset in altitude a curve of the fourth degree",
            f"{share:.2f}",
            f"{error:.2f}",
        )
    )
    for first, last in HALVES:
        part = [day for day in used if first <= day["year"] <= last]
        share, error, _scatter = fit(part, 4)
        rows.append(
            (
                f"The same from the {len(part)} days of {first} to {last}",
                f"{share:.2f}",
                f"{error:.2f}",
            )
        )
    rows.append(("Scatter of one day about that fit, arcseconds", f"{scatter:.1f}", ""))
    return [dict(zip(FIELDS, row, strict=True)) for row in rows]


def write_tables(output):
    rows = study()
    with (output / "sun-path-shape.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for row in write_tables(args.output):
        print(row["quantity"], row["value"], f"± {row['error']}" if row["error"] else "")


if __name__ == "__main__":
    main()
