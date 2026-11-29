"""Find the obliquity and the Sun's parallax from Tycho's noon altitudes at the solstices.

The readings come from solstice-altitudes.csv beside this script, which
solstice_select.py builds from the catalog. Tycho's printed constants come
from solar-theory-inputs.csv and his refraction tables from
refraction-tables.csv. The DE441 positions of the Sun at each noon come from
solstice-ephemeris.csv, which solstice_ephemeris.py caches from JPL Horizons.

    python examples/solstice_altitudes.py --output docs/figures

The script does four things.

1. It takes the median of each day's readings as that day's noon altitude.
2. It measures two accounts of the Sun from those altitudes: DE441 seen through
   modern refraction and parallax, and Tycho's own printed constants.
3. It turns each altitude into a declination under four sets of corrections and
   carries it to the solstice with sin(declination) = sin(obliquity) x
   sin(longitude). The longitude of the Sun at each noon is the DE441 one.
4. It asks which horizontal parallax of the Sun makes the summer and the winter
   solstice give one obliquity, for a refraction and a pole altitude that owe
   nothing to the Sun.

The tables need NumPy. The figure needs Matplotlib.
"""

import argparse
import csv
import statistics
from datetime import date
from fractions import Fraction
from pathlib import Path

import mars_model as mm
import numpy as np
from refraction_tables import COLD, MODERN_SOLAR_PARALLAX, STANDARD, bennett
from refraction_tables import load as load_refraction
from solar_theory import SITE_LATITUDE, equation_of_time, inputs, number

HERE = Path(__file__).parent
SEASONS = ("summer", "winter")
DAY_FIELDS = [
    "julian_date",
    "season",
    "readings",
    "altitude_degrees",
    "spread_arcsec",
    "jd_ut",
    "de441_longitude_degrees",
    "de441_declination_degrees",
    "de441_minus_log_arcsec",
    "tycho_constants_minus_log_arcsec",
    "obliquity_as_read_degrees",
    "obliquity_tycho_degrees",
    "obliquity_stellar_degrees",
    "obliquity_modern_degrees",
]
SUMMARY_FIELDS = [
    "model",
    "season",
    "days",
    "mean_arcsec",
    "median_arcsec",
    "sd_arcsec",
    "largest_arcsec",
]
OBLIQUITY_FIELDS = [
    "basis",
    "refraction",
    "parallax_arcsec",
    "pole_altitude_degrees",
    "summer_days",
    "summer_degrees",
    "summer_error_arcsec",
    "winter_days",
    "winter_degrees",
    "winter_error_arcsec",
    "both_degrees",
    "pole_altitude_from_both_degrees",
]
PARALLAX_FIELDS = [
    "refraction",
    "pole_altitude",
    "pole_altitude_degrees",
    "summer_days",
    "winter_days",
    "parallax_arcsec",
    "scatter_arcsec",
    "obliquity_degrees",
]
YEAR_FIELDS = [
    "year",
    "summer_days",
    "winter_days",
    "summer_obliquity_degrees",
    "winter_obliquity_degrees",
    "parallax_arcsec",
]
INSTRUMENT_FIELDS = ["instrument", "season", "readings", "days", "mean_arcsec", "sd_arcsec"]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def noon(day):
    """UT Julian date of apparent noon at Uraniborg on a Julian-calendar date."""
    instant = mm.jd_ut(day, 12.0)
    return float(instant - equation_of_time(instant))


def days(readings=None):
    """One row for each day: the median of its readings in degrees, and their spread."""
    grouped = {}
    for row in read("solstice-altitudes.csv") if readings is None else readings:
        value = float(Fraction(row["value_exact"]))
        grouped.setdefault((row["julian_date"], row["season"]), []).append(value)
    return [
        {
            "julian_date": day,
            "season": season,
            "readings": len(values),
            "altitude": statistics.median(values) / 3600,
            "spread": max(values) - min(values),
            "jd": f"{noon(date.fromisoformat(day)):.6f}",
        }
        for (day, season), values in sorted(grouped.items())
    ]


def instants():
    """Every UT Julian date the study needs from the ephemeris."""
    return [row["jd"] for row in days()]


def load_ephemeris():
    """Longitude, latitude, and declination of the Sun in degrees for each cached instant."""
    return {
        row["jd_ut"]: (
            float(row["longitude_degrees"]),
            float(row["latitude_degrees"]),
            float(row["declination_degrees"]),
        )
        for row in read("solstice-ephemeris.csv")
    }


def air(summer=STANDARD, winter=None):
    """Bennett's refraction in arcseconds, with its own air for the low Sun of winter.

    The noon Sun of the summer window stands above 57° and that of the winter
    window below 12°, so the altitude tells the season.
    """
    winter = winter or summer

    def refraction(altitude):
        return float(bennett(altitude, *(winter if altitude < 30 else summer)))

    return refraction


def printed(body):
    """A printed table of Tycho, read by linear interpolation, with nothing above its end."""
    rows = load_refraction()[("Tycho", body, "")]
    altitudes = [row["altitude"] for row in rows]
    values = [row["refraction"] for row in rows]
    return lambda altitude: float(np.interp(altitude, altitudes, values, right=0.0))


def none(altitude):
    return 0.0


class Corrections:
    """What turns an observed altitude of the Sun into its declination."""

    def __init__(self, refraction, parallax, pole):
        self.refraction = refraction  # Arcseconds at an altitude in degrees.
        self.parallax = parallax  # Horizontal, in arcseconds.
        self.pole = pole  # Pole altitude in degrees.

    def lift(self, altitude):
        """Arcseconds added to an observed altitude: the parallax less the refraction."""
        return self.parallax * np.cos(np.deg2rad(altitude)) - self.refraction(altitude)

    def declination(self, altitude):
        return altitude + self.lift(altitude) / 3600 - (90 - self.pole)


def seen(true, corrections):
    """Altitude in degrees at which the Sun's center appears for its geocentric altitude."""
    apparent = true
    for _ in range(6):
        apparent = true - corrections.lift(apparent) / 3600
    return float(apparent)


def obliquity(declination, longitude):
    """Obliquity in degrees that puts the Sun at a declination when it stands at a longitude."""
    ratio = abs(np.sin(np.deg2rad(declination)) / np.sin(np.deg2rad(longitude)))
    return float(np.rad2deg(np.arcsin(ratio)))


def season_values(rows, ephemeris, corrections, season):
    """The obliquity each day of a season gives under a set of corrections."""
    return np.array(
        [
            obliquity(corrections.declination(row["altitude"]), ephemeris[row["jd"]][0])
            for row in rows
            if row["season"] == season
        ]
    )


def error(values):
    """Standard error of a mean in the unit of the values, or nothing for a single value."""
    return float(values.std(ddof=1) / np.sqrt(len(values))) if len(values) > 1 else float("nan")


def root(gap, low, high):
    """Where a nearly linear function crosses zero, and its slope there."""
    for _ in range(4):
        slope = (gap(high) - gap(low)) / (high - low)
        low -= gap(low) / slope
        high = low + 1.0
    return low, slope


def solve_parallax(rows, ephemeris, refraction, pole):
    """The horizontal parallax, in arcseconds, at which both solstices give one obliquity."""

    def both(parallax):
        corrections = Corrections(refraction, parallax, pole)
        return [season_values(rows, ephemeris, corrections, season) for season in SEASONS]

    def gap(parallax):
        summer, winter = both(parallax)
        return summer.mean() - winter.mean()

    parallax, slope = root(gap, 0.0, 180.0)
    summer, winter = both(parallax)
    return {
        "parallax": parallax,
        "scatter": float(np.hypot(error(summer), error(winter)) / abs(slope)),
        "obliquity": float((summer.mean() + winter.mean()) / 2),
        "summer_days": len(summer),
        "winter_days": len(winter),
    }


def solve_pole(rows, ephemeris, refraction, parallax, start):
    """The pole altitude in degrees at which both solstices give one obliquity."""

    def gap(pole):
        corrections = Corrections(refraction, parallax, pole)
        summer, winter = (season_values(rows, ephemeris, corrections, s) for s in SEASONS)
        return summer.mean() - winter.mean()

    return root(gap, start, start + 0.01)[0]


def arcseconds(value):
    return "" if np.isnan(value) else f"{value:.1f}"


def study():
    """Rows of the six output tables, and the figures quoted on the study page."""
    _, items = inputs()
    pole = number(items["pole altitude"]) / 3600
    earlier = number(items["earlier pole altitude"]) / 3600
    tycho_parallax = number(items["horizontal parallax of the Sun"])
    tycho_obliquity = number(items["obliquity"]) / 3600
    solar, stellar, standard = printed("Sun"), printed("fixed stars"), air()
    ephemeris = load_ephemeris()
    rows = days()
    bases = {  # Name, refraction, its label, and horizontal parallax in arcseconds.
        "as_read": ("As read", none, "none", 0.0),
        "tycho": ("Tycho's corrections", solar, "his solar table", tycho_parallax),
        "stellar": ("His stellar refraction and no parallax", stellar, "his stellar table", 0.0),
        "modern": ("Modern corrections", standard, "Bennett", MODERN_SOLAR_PARALLAX),
    }
    corrections = {key: Corrections(base[1], base[3], pole) for key, base in bases.items()}
    modern_sky = Corrections(standard, MODERN_SOLAR_PARALLAX, SITE_LATITUDE)
    tycho_sky = corrections["tycho"]

    day_rows, offsets = [], {"de441": {}, "tycho": {}}
    for row in rows:
        longitude, _latitude, declination = ephemeris[row["jd"]]
        de441 = seen(90 - SITE_LATITUDE + declination, modern_sky)
        printed_declination = np.rad2deg(
            np.arcsin(np.sin(np.deg2rad(tycho_obliquity)) * np.sin(np.deg2rad(longitude)))
        )
        constants = seen(90 - pole + printed_declination, tycho_sky)
        offsets["de441"][row["jd"]] = (de441 - row["altitude"]) * 3600
        offsets["tycho"][row["jd"]] = (constants - row["altitude"]) * 3600
        found = {
            key: obliquity(item.declination(row["altitude"]), longitude)
            for key, item in corrections.items()
        }
        day_rows.append(
            {
                "julian_date": row["julian_date"],
                "season": row["season"],
                "readings": row["readings"],
                "altitude_degrees": f"{row['altitude']:.5f}",
                "spread_arcsec": f"{row['spread']:.0f}",
                "jd_ut": row["jd"],
                "de441_longitude_degrees": f"{longitude:.5f}",
                "de441_declination_degrees": f"{declination:.5f}",
                "de441_minus_log_arcsec": f"{offsets['de441'][row['jd']]:.1f}",
                "tycho_constants_minus_log_arcsec": f"{offsets['tycho'][row['jd']]:.1f}",
                "obliquity_as_read_degrees": f"{found['as_read']:.5f}",
                "obliquity_tycho_degrees": f"{found['tycho']:.5f}",
                "obliquity_stellar_degrees": f"{found['stellar']:.5f}",
                "obliquity_modern_degrees": f"{found['modern']:.5f}",
            }
        )

    summary = []
    for key, name in (
        ("de441", "DE441 through modern refraction and parallax"),
        ("tycho", "Tycho's printed constants"),
    ):
        for season in (*SEASONS, "both"):
            values = np.array(
                [offsets[key][row["jd"]] for row in rows if season in (row["season"], "both")]
            )
            summary.append(
                {
                    "model": name,
                    "season": season,
                    "days": len(values),
                    "mean_arcsec": f"{values.mean():.1f}",
                    "median_arcsec": f"{np.median(values):.1f}",
                    "sd_arcsec": f"{values.std(ddof=1):.1f}",
                    "largest_arcsec": f"{values[np.argmax(abs(values))]:.1f}",
                }
            )

    obliquities = []
    for key, (name, refraction, label, parallax) in bases.items():
        summer, winter = (season_values(rows, ephemeris, corrections[key], s) for s in SEASONS)
        obliquities.append(
            {
                "basis": name,
                "refraction": label,
                "parallax_arcsec": f"{parallax:.1f}",
                "pole_altitude_degrees": f"{pole:.5f}",
                "summer_days": len(summer),
                "summer_degrees": f"{summer.mean():.5f}",
                "summer_error_arcsec": arcseconds(error(summer) * 3600),
                "winter_days": len(winter),
                "winter_degrees": f"{winter.mean():.5f}",
                "winter_error_arcsec": arcseconds(error(winter) * 3600),
                "both_degrees": f"{(summer.mean() + winter.mean()) / 2:.5f}",
                "pole_altitude_from_both_degrees": (
                    f"{solve_pole(rows, ephemeris, refraction, parallax, pole):.5f}"
                ),
            }
        )
    true = {
        season: np.array(
            [
                obliquity(ephemeris[row["jd"]][2], ephemeris[row["jd"]][0])
                for row in rows
                if row["season"] == season
            ]
        )
        for season in SEASONS
    }
    obliquities.append(
        {
            "basis": "DE441 on the same days",
            "refraction": "",
            "parallax_arcsec": "",
            "pole_altitude_degrees": f"{SITE_LATITUDE:.5f}",
            "summer_days": len(true["summer"]),
            "summer_degrees": f"{true['summer'].mean():.5f}",
            "summer_error_arcsec": "",
            "winter_days": len(true["winter"]),
            "winter_degrees": f"{true['winter'].mean():.5f}",
            "winter_error_arcsec": "",
            "both_degrees": f"{(true['summer'].mean() + true['winter'].mean()) / 2:.5f}",
            "pole_altitude_from_both_degrees": "",
        }
    )

    parallaxes = []
    for refraction, label, height, place in (
        (stellar, "Tycho's stellar table", pole, "Tycho's, from the stars"),
        (stellar, "Tycho's stellar table", earlier, "Tycho's earlier value"),
        (standard, "Bennett, standard air", pole, "Tycho's, from the stars"),
        (standard, "Bennett, standard air", SITE_LATITUDE, "modern latitude of Uraniborg"),
        (
            air(winter=COLD),
            "Bennett, cold winter air",
            SITE_LATITUDE,
            "modern latitude of Uraniborg",
        ),
        (solar, "Tycho's solar table", pole, "Tycho's, from the stars"),
    ):
        found = solve_parallax(rows, ephemeris, refraction, height)
        parallaxes.append(
            {
                "refraction": label,
                "pole_altitude": place,
                "pole_altitude_degrees": f"{height:.5f}",
                "summer_days": found["summer_days"],
                "winter_days": found["winter_days"],
                "parallax_arcsec": f"{found['parallax']:.1f}",
                "scatter_arcsec": arcseconds(found["scatter"]),
                "obliquity_degrees": f"{found['obliquity']:.5f}",
            }
        )

    years = []
    for year in sorted({row["julian_date"][:4] for row in rows}):
        part = [row for row in rows if row["julian_date"].startswith(year)]
        summer, winter = (season_values(part, ephemeris, corrections["modern"], s) for s in SEASONS)
        paired = len(summer) and len(winter)
        years.append(
            {
                "year": year,
                "summer_days": len(summer),
                "winter_days": len(winter),
                "summer_obliquity_degrees": f"{summer.mean():.5f}" if len(summer) else "",
                "winter_obliquity_degrees": f"{winter.mean():.5f}" if len(winter) else "",
                "parallax_arcsec": (
                    f"{solve_parallax(part, ephemeris, standard, pole)['parallax']:.1f}"
                    if paired
                    else ""
                ),
            }
        )

    by_day = {row["julian_date"]: row for row in rows}
    grouped = {}
    for reading in read("solstice-altitudes.csv"):
        if reading["instrument"]:
            day = by_day[reading["julian_date"]]
            model = day["altitude"] * 3600 + offsets["de441"][day["jd"]]
            key = (reading["instrument"], reading["season"])
            grouped.setdefault(key, []).append(
                (reading["julian_date"], model - float(Fraction(reading["value_exact"])))
            )
    instruments = []
    for (name, season), found in sorted(grouped.items()):
        values = np.array([value for _, value in found])
        instruments.append(
            {
                "instrument": name,
                "season": season,
                "readings": len(values),
                "days": len({day for day, _ in found}),
                "mean_arcsec": f"{values.mean():.1f}",
                "sd_arcsec": arcseconds(float(values.std(ddof=1)) if len(values) > 1 else np.nan),
            }
        )
    return day_rows, summary, obliquities, parallaxes, years, instruments


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_tables(output):
    """Write every numerical output. Needs NumPy only."""
    day_rows, summary, obliquities, parallaxes, years, instruments = study()
    write_csv(output / "solstice-altitudes-days.csv", DAY_FIELDS, day_rows)
    write_csv(output / "solstice-altitudes-summary.csv", SUMMARY_FIELDS, summary)
    write_csv(output / "solstice-altitudes-obliquity.csv", OBLIQUITY_FIELDS, obliquities)
    write_csv(output / "solstice-altitudes-parallax.csv", PARALLAX_FIELDS, parallaxes)
    write_csv(output / "solstice-altitudes-years.csv", YEAR_FIELDS, years)
    write_csv(output / "solstice-altitudes-instruments.csv", INSTRUMENT_FIELDS, instruments)
    return day_rows, summary, obliquities, parallaxes, years, instruments


def plot(plt, output, day_rows, obliquities):
    """The obliquity each day gives under Tycho's corrections and under modern ones."""
    fig, ax = plt.subplots(figsize=(9.5, 4.8), layout="constrained")
    for key, color, name in (
        ("obliquity_tycho_degrees", "#c8553d", "Tycho's corrections"),
        ("obliquity_modern_degrees", "#00699a", "Modern corrections"),
    ):
        for season, marker, filled in (("summer", "o", True), ("winter", "D", False)):
            part = [row for row in day_rows if row["season"] == season]
            when = [date.fromisoformat(row["julian_date"]) for row in part]
            ax.scatter(
                [day.year + (day.timetuple().tm_yday - 0.5) / 365.25 for day in when],
                [(float(row[key]) - 23) * 60 for row in part],
                s=34,
                marker=marker,
                facecolor=color if filled else "none",
                edgecolor="white" if filled else color,
                linewidth=0.6 if filled else 1.4,
                zorder=3,
                label=f"{name}, {season}",
            )
    _, items = inputs()
    printed_value = (number(items["obliquity"]) / 3600 - 23) * 60
    modern_value = (float(obliquities[-1]["both_degrees"]) - 23) * 60
    ax.axhline(printed_value, color="#c8553d", lw=1.2, ls="--")
    ax.axhline(modern_value, color="#00699a", lw=1.2, ls="--")
    ax.text(1596.3, printed_value + 0.1, "Tycho prints\n23° 31½′", color="#263445", va="bottom")
    ax.text(1596.3, modern_value - 0.1, "DE441 on\nthese days", color="#263445", va="top")
    ax.set_xlim(1586.0, 1597.9)
    ax.set_xticks(range(1586, 1597))
    ax.set(
        xlabel="Year",
        ylabel="Obliquity above 23° (arcminutes)",
        title="The obliquity from each noon altitude of the Sun",
    )
    ax.legend(frameon=False, loc="lower left", fontsize=9.5, ncols=2)
    ax.grid(axis="y", alpha=0.18)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(output / "solstice-altitudes.png", dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tables-only", action="store_true", help="skip the figure")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    day_rows, _summary, obliquities, parallaxes, _years, _instruments = write_tables(args.output)
    print(f"{len(day_rows)} days; both solstices agree at a parallax of", end=" ")
    print(", ".join(row["parallax_arcsec"] + "″" for row in parallaxes))
    if args.tables_only:
        return
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 11, "axes.titleweight": "bold", "axes.labelcolor": "#263445"})
    plot(plt, args.output, day_rows, obliquities)


if __name__ == "__main__":
    main()
