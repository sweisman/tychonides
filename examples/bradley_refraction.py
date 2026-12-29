"""Test the annual and daily patterns in Bradley's selected meridian differences.

Angles in the comparison tables are arcseconds. Bradley's dates use the Julian
calendar. Airy's 1871 table uses the Gregorian calendar. No modern ephemeris.
"""

import argparse
from datetime import date, timedelta
from pathlib import Path

import numpy as np

from archive_angles import save
import mars_parallax_log as log
import refraction_tables as rt

# Philosophical Transactions 35, pp. 656 and 658. Positive in the original
# tables means south for gamma Draconis and north for eta Ursae Majoris.
# Each tuple is (month, day, observed difference, Bradley's prediction).
GAMMA = (
    (10, 20, 4.5, 4.5),
    (11, 17, 11.5, 12),
    (12, 6, 17.5, 18.5),
    (12, 28, 25, 26),
    (1, 24, 34, 34),
    (2, 10, 38, 37),
    (3, 7, 39, 39),
    (3, 24, 37, 38),
    (4, 6, 36, 36.5),
    (5, 6, 28.5, 29.5),
    (6, 5, 18.5, 20),
    (6, 15, 17.5, 17),
    (7, 3, 11.5, 11.5),
    (8, 2, 4, 4),
    (9, 6, 0, 0),
)
ETA = (
    (9, 14, 29.5, 28.5),
    (9, 24, 24.5, 25.5),
    (10, 16, 19.5, 19.5),
    (11, 11, 11.5, 10.5),
    (12, 14, 4, 3),
    (2, 17, 2, 3),
    (3, 21, 11.5, 10.5),
    (4, 16, 18.5, 18),
    (5, 5, 24.5, 23.5),
    (6, 5, 32, 31.5),
    (6, 25, 35, 34.5),
    (7, 17, 36, 36),
    (8, 2, 35, 35.5),
    (9, 20, 26.5, 26.5),
)
# Additional peak-to-peak reports on p. 655. The final one is approximate.
EXTRA = (
    ("alpha Per", 15863, 23),
    ("alpha Cas", 3179, 34),
    ("beta Dra", 85670, 39),
    ("Capella", 24608, 16),
)

# Airy, Proceedings of the Royal Society 20, p. 38. Date, instrumental
# distance north of zenith, latitude seconds and adopted aberration magnitude.
SPRING = (
    ("02-28", 85.30, 34.0, 18.71),
    ("03-01", 85.71, 33.4, 18.82),
    ("03-03", 84.19, 34.7, 19.02),
    ("03-04", 82.18, 36.6, 19.11),
    ("03-16", 83.63, 34.4, 19.73),
    ("03-17", 84.58, 33.4, 19.74),
    ("03-21", 83.87, 34.0, 19.73),
    ("03-23", 82.73, 35.2, 19.69),
    ("03-24", 84.18, 33.8, 19.66),
    ("03-26", 84.04, 34.1, 19.59),
    ("03-27", 83.48, 34.7, 19.54),
)
AUTUMN = (
    ("08-29", 122.10, 32.3, 18.25),
    ("09-05", 121.84, 33.2, 19.01),
    ("09-07", 121.62, 33.5, 19.18),
    ("09-09", 120.27, 34.9, 19.33),
    ("09-11", 122.98, 32.3, 19.45),
    ("09-15", 122.20, 33.2, 19.64),
    ("09-17", 121.53, 34.0, 19.70),
    ("09-22", 121.38, 34.1, 19.74),
    ("09-24", 120.01, 35.4, 19.72),
    ("10-01", 120.62, 34.5, 19.46),
    ("10-02", 120.29, 34.8, 19.40),
    ("10-03", 121.31, 33.7, 19.33),
    ("10-04", 124.41, 30.5, 19.26),
    ("10-06", 120.60, 34.2, 19.10),
)


def geometry(hip):
    """Tycho's ecliptic direction carried to 1728 with his tabular rate."""
    lon, lat = log.tycho_places()[str(hip)]
    x, y, z = log.ecliptic(lon + (1728 - log.CATALOG_YEAR) * log.PRECESSION, lat)
    return np.arctan2(y, x) % (2 * np.pi), np.arcsin(z)


def factors(ra, dec, longitude):
    """Northward projections of minus the solar tangent and the solar radius."""
    s, c = np.sin(longitude), np.cos(longitude)
    a = -np.cos(ra) * np.sin(dec)
    b = -np.sin(ra) * np.sin(dec) * np.cos(log.OBLIQUITY) + np.cos(dec) * np.sin(log.OBLIQUITY)
    return a * s - b * c, a * c + b * s


def noon(day):
    # Eleven days for 1727–28, unlike the sixteenth-century date helper.
    gregorian = day + timedelta(days=11)
    p = log.theory_place(gregorian.toordinal() + 1721425)
    return np.deg2rad((p["sun"] + p["equinox"]) % 360)


def sights():
    """One row per printed comparison. Keep the original reference and both signs."""
    groups = (("gamma Dra", 87833, 656, -1, GAMMA), ("eta UMa", 67301, 658, 1, ETA))
    for name, hip, page, sense, data in groups:
        ra, dec = geometry(hip)
        year = 1727
        previous = 0
        for m, d, y, predicted in data:
            if m < previous:
                year += 1
            previous = m
            day = date(year, m, d)
            lon = noon(day)
            sun_ra = np.arctan2(np.sin(lon) * np.cos(log.OBLIQUITY), np.cos(lon))
            hour = (ra - sun_ra) % (2 * np.pi)
            clock = (12 * hour / np.pi + 12) % 24
            annual, parallax = factors(ra, dec, lon)
            yield dict(
                star=name,
                hip=hip,
                page=page,
                day=day.isoformat(),
                observed=y,
                printed=predicted,
                north=sense * y,
                printed_north=sense * predicted,
                ra_deg=np.rad2deg(ra),
                dec_deg=np.rad2deg(dec),
                sun_deg=np.rad2deg(lon),
                solar_hour=clock,
                annual=annual,
                parallax=parallax,
                daily_sin=np.sin(hour),
                daily_cos=np.cos(hour),
                day_number=(day - date(1727, 9, 1)).days,
            )


def rms(v):
    return float(np.sqrt(np.mean(np.square(v))))


def compare(rows, drift=False):
    """Compare equal-weight fits with separate origins and the same held stars."""
    y = np.array([r["north"] for r in rows])
    t = np.array([r["day_number"] for r in rows]) / 365.25
    first = np.array([r["page"] == 656 for r in rows])
    groups = [first, ~first]

    # Remove the unknown origin in each series. Allow separate trends only
    # in the sensitivity fit. Prediction on the other star is of changes alone.
    def center(v):
        a = np.array(v, dtype=float)
        for group in groups:
            x = np.column_stack((np.ones(group.sum()), t[group]))[:, : 1 + int(drift)]
            a[group] -= x @ np.linalg.lstsq(x, a[group], rcond=None)[0]
        return a

    y = center(y)
    basis = {
        "calendar": np.column_stack((np.sin(2 * np.pi * t), np.cos(2 * np.pi * t))),
        "clock": np.array([[r["daily_sin"], r["daily_cos"]] for r in rows]),
        "tangent": np.array([[r["annual"]] for r in rows]),
        "radius": np.array([[r["parallax"]] for r in rows]),
    }
    basis["calendar_clock"] = np.column_stack((basis["calendar"], basis["clock"]))
    for name, base in basis.items():
        x = center(base)
        for train, s in (
            ("both", np.ones(len(y), bool)),
            ("gamma Dra", first),
            ("eta UMa", ~first),
        ):
            if name == "calendar_clock" and train != "both":
                # One star samples almost the same pair of seasonal functions twice.
                continue
            coef = np.linalg.lstsq(x[s], y[s], rcond=None)[0]
            residual = y - x @ coef
            if train == "both" and not drift:
                for row, observed, value in zip(rows, y, x @ coef, strict=True):
                    row["centered_north"] = float(observed)
                    row[name + "_fit"] = float(value)
            yield dict(
                model=name,
                drift=int(drift),
                train=train,
                fit_count=int(sum(s)),
                coefficient_1=coef[0],
                coefficient_2=coef[1] if len(coef) > 1 else "",
                coefficient_3=coef[2] if len(coef) > 2 else "",
                coefficient_4=coef[3] if len(coef) > 2 else "",
                amplitude=np.linalg.norm(coef) if len(coef) <= 2 else "",
                fit_rms=rms(residual[s]),
                other_rms=rms(residual[~s]) if (~s).any() else "",
            )


def ranges(fits):
    coefs = {
        r["model"]: [r[f"coefficient_{i}"] for i in range(1, 5)]
        for r in fits
        if r["train"] == "both" and not r["drift"]
    }
    k = coefs["tangent"][0]
    phi = 2 * np.pi * np.arange(366) / 365.25
    sun = np.array([noon(date(1727, 9, 1) + timedelta(days=i)) for i in range(366)])
    sun_ra = np.arctan2(np.sin(sun) * np.cos(log.OBLIQUITY), np.cos(sun))
    for name, hip, span in EXTRA:
        ra, dec = geometry(hip)
        projected = np.hypot(*factors(ra, dec, 0))
        hour = ra - sun_ra
        design = np.column_stack((np.sin(phi), np.cos(phi), np.sin(hour), np.cos(hour)))
        yield dict(
            star=name,
            hip=hip,
            ra_deg=np.rad2deg(ra),
            dec_deg=np.rad2deg(dec),
            printed=span,
            projected=2 * k * projected,
            clock=2 * np.linalg.norm(coefs["clock"][:2]),
            calendar_clock=np.ptp(design @ coefs["calendar_clock"]),
            approximate=int(name == "Capella"),
        )


def water():
    for season, sign, series in (("spring", -1, SPRING), ("autumn", 1, AUTUMN)):
        for day, observed, latitude, adopted in series:
            yield dict(
                season=season,
                day="1871-" + day,
                north=observed,
                latitude_seconds=latitude,
                almanac=sign * adopted,
                mean_lift=58.2 * np.tan(np.deg2rad(observed / 3600)),
            )


def weather(z, state):
    return 58.2 * np.tan(np.deg2rad(z)) * state[0] / 1010 * 283 / (273 + state[1])


def chart(out, trials):
    """Draw the test stars only, with a shared axis in arcseconds."""
    import matplotlib.pyplot as plt

    with plt.rc_context(
        {
            "svg.fonttype": "none",
            "svg.hashsalt": "bradley",
            "font.size": 12,
            "text.color": "#17334a",
            "axes.labelcolor": "#17334a",
            "xtick.color": "#17334a",
            "ytick.color": "#17334a",
        }
    ):
        fig, ax = plt.subplots(figsize=(9, 4.4), layout="constrained")
        y = np.arange(4)
        ax.set(
            xlim=(10, 42),
            ylim=(3.55, -0.55),
            yticks=y,
            yticklabels=["Alpha Persei", "Alpha Cassiopeiae", "Beta Draconis", "Capella*"],
            xlabel="Full change in declination (arcseconds)",
        )
        ax.grid(axis="x", color="#d1d8dd")
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=9)
        for position, (key, label, color, marker) in enumerate(
            [
                ("printed", "Bradley report", "#17334a", "o"),
                ("projected", "Annual tangent", "#006963", "D"),
                ("calendar_clock", "Season + hour", "#b94e1b", "s"),
                ("clock", "Hour alone", "#754997", "^"),
            ]
        ):
            ax.scatter(
                [r[key] for r in trials],
                y + (position - 1.5) * 0.175,
                label=label,
                color=color,
                s=64,
                marker=marker,
                zorder=3,
            )
        ax.legend(
            loc="lower center",
            bbox_to_anchor=(0.44, 1.00),
            frameon=False,
            ncol=4,
            fontsize=11,
            handletextpad=0.25,
            columnspacing=0.75,
        )
        fig.suptitle("Four stars outside the fit", weight="bold")
        fig.supxlabel("* Bradley questioned the measurements of Capella.", fontsize=11)
        svg = out / "bradley-ranges.svg"
        fig.savefig(svg, metadata={"Date": None})
        plt.close(fig)
        lines = svg.read_text(encoding="utf-8").splitlines()
        svg.write_text("".join(line.rstrip() + "\n" for line in lines), encoding="utf-8")


def write(out, plot=False):
    rows = list(sights())
    fits = list(compare(rows)) + list(compare(rows, True))
    trials = list(ranges(fits))
    for name, values in (
        ("angles", rows),
        ("fits", fits),
        ("ranges", trials),
        ("water", water()),
    ):
        save(out, "bradley-" + name, values)
    for state in (rt.STANDARD, rt.WARM, rt.COLD):
        print(state, weather(6.25, state), weather(100 / 3600, state))
    if plot:
        chart(out, trials)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--figure", action="store_true")
    args = parser.parse_args()
    write(args.output, args.figure)
