"""Separate the proportions of the Tychonic theory of Mars from the size of the system.

    python examples/mars_scale_geometry.py --output docs/figures

A planetary theory fixes the proportions of the orbs. The size of the system
in semidiameters of the Earth enters a computed place in one way: through the
parallax by which an observer on the Earth's surface sees the planet displaced.
This script tests that statement on the theory of Mars that Longomontanus
printed, then asks how far the dated longitudes of Tycho's logs depend on the
parallax that each scale implies.

The rules were fixed before any result was read.

Rows. The first sample is the 65 dated longitudes of mars_withheld.py, read
from its published table with their weights. The second is every longitude of
1580 to 1597 in longomontanus-mars-observations.csv with a printed hour, near
an opposition or away from one. In the second sample each date weighs one.

Parallax. For each row the theory gives the place of Mars and of the Sun, the
printed hour gives the zenith, and the theory's distance of Mars in parts of
the Sun's mean distance gives the horizontal parallax on each scale. The
parallax in longitude is the horizontal parallax times a factor computed from
that geometry. A row dated to an hour at which the theory puts Mars below the
horizon takes no parallax and stays in its sample. That rule was added after
the first run showed six such rows.

Cases. The longitudes are fitted as they stand, then after a parallax on each
scale is taken out of them, then after a parallax on Tycho's and on
Longomontanus's scale is put back, as if the log had already removed one.

Fit. The mean longitude and the apogee at the epoch are free, as in
mars_withheld.py. A second fit also frees the least semidiameter of the annual
orb, which sets the proportion of the Sun's orb to Mars's.

The tables need NumPy. The figure needs Matplotlib. The script runs offline.
"""

import argparse
import csv
from collections import Counter
from datetime import date
from fractions import Fraction
from pathlib import Path

import longomontanus_mars as lm
import mars_model as mm
import mars_parallax_1583 as early
import mars_parallax_log as log
import numpy as np
from planetary_parallax import AU_IN_EARTH_RADII, load_inputs

HERE = Path(__file__).parent
FIGURES = HERE.parent / "docs" / "figures"
ARCSECONDS = 206264.80624709636
PROBE = 60.0
YEARS = (1580, 1597)
SESSION_BOUND = -37 + 2 * 48  # The estimate of the 1582 and 1583 log plus two session errors.
SCALES = {
    "Copernicus, as the log uses him": 1142.0,
    "Tycho": 1150.0,
    "Longomontanus": 1288.0,
    "modern": AU_IN_EARTH_RADII,
}
CASES = (  # Name, scale, and the sign with which the parallax in longitude enters.
    ("as recorded", None, 0),
    ("a modern parallax taken out", "modern", -1),
    ("a parallax on Longomontanus's scale taken out", "Longomontanus", -1),
    ("a parallax on Tycho's scale taken out", "Tycho", -1),
    ("a parallax on Longomontanus's scale put back", "Longomontanus", 1),
    ("a parallax on Tycho's scale put back", "Tycho", 1),
)
SAMPLES = ("near the ten oppositions", "1580 to 1597 with a printed hour")


def orb():
    """Mean semidiameter of the annual orb, with the radius of Mars's orb as one."""
    return lm.value("mean semidiameter of the annual orb") / 1e6


def moment(row):
    """Julian date in local time at Uraniborg."""
    return float(row["jd_ut"]) + mm.SITE_EAST_LONGITUDE / 360


def into_ecliptic(direction):
    x, y, z = direction
    turned = (
        y * np.cos(log.OBLIQUITY) + z * np.sin(log.OBLIQUITY),
        -y * np.sin(log.OBLIQUITY) + z * np.cos(log.OBLIQUITY),
    )
    return np.rad2deg(np.arctan2(turned[0], x)), np.rad2deg(np.arcsin(turned[1]))


def geometry(sky, row):
    """Altitude of Mars, its distance in the Sun's mean distance, and its parallax factors."""
    when = moment(row)
    up, mars = sky.up(when), sky.planet(when)[0]
    near = mars / np.sin(PROBE / ARCSECONDS) - up
    near /= np.linalg.norm(near)
    (longitude, latitude), (moved, raised) = into_ecliptic(mars), into_ecliptic(near)
    place = log.theory_place(round(when, 6))
    altitude = float(np.rad2deg(np.arcsin(mars @ up)))
    # A longitude dated to an hour at which Mars had set was not observed then
    # and takes no parallax.
    seen = altitude > 0
    return {
        "altitude": altitude,
        "proportion": place["seen_distance"] / orb(),
        "longitude_factor": float(mm.wrapped(moved - longitude) * 3600 / PROBE) if seen else 0.0,
        "latitude_factor": float((raised - latitude) * 3600 / PROBE) if seen else 0.0,
    }


def horizontal(proportion, sun):
    return float(np.arcsin(1 / (proportion * sun)) * ARCSECONDS)


def samples():
    """The two samples, each row with its observed longitude, weight, and geometry."""
    sky = log.LogSky("1582-83")
    ephemeris = lm.load_ephemeris()
    with (FIGURES / "mars-withheld-predictions.csv").open(encoding="utf-8", newline="") as handle:
        near = [
            {
                **row,
                "weight": float(row["campaign_weight"]),
                "de441": float(row["de441_longitude_deg"]),
            }
            for row in csv.DictReader(handle)
        ]
    wide = [
        row
        for row in lm.observations()
        if row["time_basis"].startswith("printed")
        and YEARS[0] <= date.fromisoformat(row["julian_date"]).year <= YEARS[1]
    ]
    dates = Counter(row["julian_date"] for row in wide)
    for row in wide:
        row["weight"] = 1 / dates[row["julian_date"]]
        row["de441"] = lm.cached(ephemeris, row["longitude_id"], row["jd_ut"])[0]
    found = {}
    for name, rows in zip(SAMPLES, (near, wide), strict=True):
        for row in rows:
            row["observed"] = float(Fraction(row["longitude_degrees_exact"]))
            row.update(geometry(sky, row))
        found[name] = rows
    return found


def shifted(rows, scale, sign):
    """Observed longitudes in degrees after a parallax on a scale is taken out or put back."""
    observed = np.array([row["observed"] for row in rows])
    if not sign:
        return observed
    term = [horizontal(row["proportion"], SCALES[scale]) * row["longitude_factor"] for row in rows]
    return observed + sign * np.array(term) / 3600


class Fit:
    """Least squares on the epoch angles, and on the annual orb when `free` is three."""

    STEPS = (1e-3, 1e-3, 1e-2)  # Degrees, degrees, and thousandths of the radius of Mars's orb.

    def __init__(self, rows, free=2):
        self.days = [lm.table_days(float(row["jd_ut"])) for row in rows]
        self.weights = np.array([row["weight"] for row in rows])
        self.free = free
        self.theory = lm.Theory(lm.items(), lm.sun())
        self.start = (self.theory.longitude0, self.theory.apogee0, self.theory.least)

    def predicted(self, delta, days=None):
        delta = [*delta, 0.0, 0.0, 0.0][:3]
        self.theory.longitude0 = self.start[0] + delta[0]
        self.theory.apogee0 = self.start[1] + delta[1]
        self.theory.least = self.start[2] + delta[2] / 1e3
        return np.array([self.theory.place(day)["longitude"] for day in days or self.days])

    def differences(self, delta, observed):
        """Theory minus log in arcminutes."""
        return mm.wrapped(self.predicted(delta) - observed) * 60

    def rms(self, delta, observed):
        return float(
            np.sqrt(np.average(self.differences(delta, observed) ** 2, weights=self.weights))
        )

    def solve(self, observed):
        scale, delta = np.sqrt(self.weights), np.zeros(self.free)
        for _ in range(20):
            now = scale * self.differences(delta, observed)
            slopes = []
            for axis, step in zip(np.eye(self.free), self.STEPS, strict=False):
                ahead = scale * self.differences(delta + step * axis, observed)
                behind = scale * self.differences(delta - step * axis, observed)
                slopes.append((ahead - behind) / (2 * step))
            jacobian = np.column_stack(slopes)
            move = np.linalg.lstsq(jacobian, -now, rcond=None)[0]
            delta = delta + move
            if np.max(np.abs(move)) < 1e-7:
                break
        return delta, float(np.linalg.cond(jacobian))


def fit_rows(found):
    lines = []
    for name, rows in found.items():
        for free in (2, 3):
            fit = Fit(rows, free)
            for case, scale, sign in CASES:
                observed = shifted(rows, scale, sign)
                delta, condition = fit.solve(observed)
                lines.append(
                    {
                        "sample": name,
                        "rows": len(rows),
                        "free": "epoch angles" if free == 2 else "epoch angles and annual orb",
                        "case": case,
                        "mean_longitude_shift_arcmin": f"{60 * delta[0]:.2f}",
                        "apogee_shift_arcmin": f"{60 * delta[1]:.2f}",
                        "annual_orb_shift_percent": f"{100 * delta[2] / 1e3 / orb():.3f}"
                        if free == 3
                        else "",
                        "condition": f"{condition:.1f}",
                        "printed_rms_arcmin": f"{fit.rms(np.zeros(free), observed):.2f}",
                        "refitted_rms_arcmin": f"{fit.rms(delta, observed):.2f}",
                    }
                )
    return lines


def withheld_rows(rows):
    """Leave each opposition out of a two-angle refit and predict it, case by case."""
    lines = []
    for case, scale, sign in (CASES[0], CASES[3], CASES[5]):
        observed = shifted(rows, scale, sign)
        printed, refitted = [], []
        for opposition in dict.fromkeys(row["opposition"] for row in rows):
            inside = np.array([row["opposition"] == opposition for row in rows])
            training = [row for row, held in zip(rows, inside, strict=True) if not held]
            delta, _ = Fit(training).solve(observed[~inside])
            testing = Fit([row for row, held in zip(rows, inside, strict=True) if held])
            printed.append(testing.rms(np.zeros(2), observed[inside]))
            refitted.append(testing.rms(delta, observed[inside]))
            if not sign:
                lines.append(
                    {
                        "case": case,
                        "opposition": opposition,
                        "withheld_printed_rms_arcmin": f"{printed[-1]:.2f}",
                        "withheld_refitted_rms_arcmin": f"{refitted[-1]:.2f}",
                    }
                )
        lines.append(
            {
                "case": case,
                "opposition": "all ten",
                "withheld_printed_rms_arcmin": f"{np.sqrt(np.mean(np.square(printed))):.2f}",
                "withheld_refitted_rms_arcmin": f"{np.sqrt(np.mean(np.square(refitted))):.2f}",
            }
        )
    return lines


def split_rows(found):
    """How much of the difference from the log moves with a parallax on Tycho's scale."""
    lines = []
    for name, rows in found.items():
        weights = np.array([row["weight"] for row in rows])
        observed = np.array([row["observed"] for row in rows])
        term = np.array(
            [
                horizontal(row["proportion"], SCALES["Tycho"]) * row["longitude_factor"] / 60
                for row in rows
            ]
        )
        fit = Fit(rows)
        for reference, values in (
            ("Longomontanus's theory", fit.predicted(np.zeros(2))),
            ("DE441", np.array([row["de441"] for row in rows])),
        ):
            gap = mm.wrapped(values - observed) * 60
            design = np.column_stack([np.ones(len(rows)), term]) * np.sqrt(weights)[:, None]
            solution, *_ = np.linalg.lstsq(design, gap * np.sqrt(weights), rcond=None)
            left = gap * np.sqrt(weights) - design @ solution
            spread = np.sqrt(left @ left / (len(rows) - 2) * np.linalg.inv(design.T @ design)[1, 1])
            lines.append(
                {
                    "sample": name,
                    "reference": reference,
                    "rows": len(rows),
                    "difference_rms_arcmin": f"{np.sqrt(np.average(gap**2, weights=weights)):.2f}",
                    "parallax_term_rms_arcmin": f"{np.sqrt(np.average(term**2, weights=weights)):.2f}",
                    "parallax_term_greatest_arcmin": f"{np.max(np.abs(term)):.2f}",
                    "share_of_the_term_in_the_difference": f"{solution[1]:.2f}",
                    "share_standard_error": f"{spread:.2f}",
                }
            )
    return lines


def invariance_rows(found):
    """Multiply every length by one factor and compare the place of Mars from the Earth."""
    rows = found[SAMPLES[1]]
    theory = lm.Theory(lm.items(), lm.sun())
    lines = []
    for name, factor in SCALES.items():
        longitude, latitude, ratio = [], [], []
        orbit_longitude = []
        for row in rows:
            place = theory.place(lm.table_days(float(row["jd_ut"])))
            turned, seen = lm.seen(
                place["sun"],
                factor * place["semidiameter"],
                place["eccentric"],
                factor * place["distance"],
            )
            lifted = theory.latitude(
                factor * place["distance"], place["eccentric"] - place["node"], seen
            )
            longitude.append(mm.wrapped(turned - place["from_mean_equinox"]) * 3600)
            latitude.append((lifted - place["latitude"]) * 3600)
            ratio.append(seen / place["seen_distance"] / factor - 1)
            days = float(row["jd_ut"]) - 2451545.0
            sight = mm.heliocentric_orbit(days, mm.MARS_ELEMENTS) - mm.heliocentric_orbit(
                days, mm.EARTH_ELEMENTS
            )
            scaled = factor * mm.heliocentric_orbit(
                days, mm.MARS_ELEMENTS
            ) - factor * mm.heliocentric_orbit(days, mm.EARTH_ELEMENTS)
            orbit_longitude.append(
                mm.wrapped(
                    np.rad2deg(np.arctan2(scaled[1], scaled[0]) - np.arctan2(sight[1], sight[0]))
                )
                * 3600
            )
        lines.append(
            {
                "scale": name,
                "factor": f"{factor:.1f}",
                "instants": len(rows),
                "greatest_change_in_longitude_arcsec": f"{np.max(np.abs(longitude)):.1e}",
                "greatest_change_in_latitude_arcsec": f"{np.max(np.abs(latitude)):.1e}",
                "greatest_relative_change_in_distance": f"{np.max(np.abs(ratio)):.1e}",
                "keplerian_greatest_change_in_longitude_arcsec": f"{np.max(np.abs(orbit_longitude)):.1e}",
                "greatest_parallax_in_longitude_arcsec": f"{max(abs(horizontal(row['proportion'], factor) * row['longitude_factor']) for row in rows):.1f}",
                "greatest_horizontal_parallax_arcsec": f"{max(horizontal(row['proportion'], factor) for row in rows):.1f}",
            }
        )
    return lines


def proportion_rows():
    """Radius of Mars's orb in parts of the Sun's, and both in semidiameters of the Earth."""
    with (HERE / "distance-scale-inputs.csv").open(encoding="utf-8", newline="") as handle:
        printed = {
            row["name"]: float(Fraction(row["value_exact"]))
            for row in csv.DictReader(handle)
            if row["group"] == "figure"
        }
    with (HERE / "mars-parallax-worksheet-inputs.csv").open(encoding="utf-8", newline="") as handle:
        sheet = {
            (row["case"], row["field"]): float(Fraction(row["value_exact"]))
            for row in csv.DictReader(handle)
        }
    cases = (
        (
            "Copernicus, as the log uses him",
            10000 / sheet["common", "sun_parts"],
            sheet["common", "sun_radii"],
            "Opera Omnia X, p. 203",
        ),
        (
            "Tycho",
            printed["tycho Mars"] / printed["tycho adopted mean"],
            printed["tycho adopted mean"],
            "Progymnasmata, p. 476",
        ),
        (
            "Longomontanus",
            1 / orb(),
            printed["longomontanus adopted mean"],
            "Astronomia Danica, annual orb of Mars",
        ),
        (
            "modern",
            mm.MARS_ELEMENTS[0][0] / mm.EARTH_ELEMENTS[0][0],
            AU_IN_EARTH_RADII,
            "JPL approximate elements",
        ),
    )
    return [
        {
            "author": name,
            "mars_orb_over_suns": f"{proportion:.4f}",
            "sun_in_earth_radii": f"{sun:.0f}",
            "mars_orb_in_earth_radii": f"{proportion * sun:.0f}",
            "source": source,
        }
        for name, proportion, sun, source in cases
    ]


def correction_rows():
    """The parallaxes that the log applies to Mars, and the same corrections on other scales."""
    inputs = load_inputs()
    modern = {
        "1582": log.modern_parallax("1582-83"),
        "1587": log.modern_parallax("1587"),
    }
    night = early.Sky().planet(mm.jd_ut(date(1582, 12, 26), 20.5))[1]
    modern["1582"] = float(np.arcsin(1 / night) * ARCSECONDS)
    lines = []
    for year, parts in (
        ("1582", ("parallax", "longitude_parallax", "latitude_parallax")),
        ("1587", ("parallax", "latitude_parallax")),
    ):
        whole = float(
            inputs[f"mars_{year}_parallax"] / np.cos(np.deg2rad(inputs[f"mars_{year}_altitude"]))
        )
        for part in parts:
            printed = float(inputs[f"mars_{year}_{part}"])
            lines.append(
                {
                    "opposition": year,
                    "correction": {
                        "parallax": "in altitude",
                        "longitude_parallax": "in longitude",
                        "latitude_parallax": "in latitude",
                    }[part],
                    "printed_arcsec": f"{printed:.0f}",
                    "horizontal_in_the_log_arcsec": f"{whole:.0f}",
                    "at_longomontanus_scale_arcsec": f"{printed * SCALES['Copernicus, as the log uses him'] / SCALES['Longomontanus']:.0f}",
                    "at_the_bound_from_the_readings_arcsec": f"{printed * SESSION_BOUND / whole:.0f}",
                    "at_de441_arcsec": f"{printed * modern[year] / whole:.1f}",
                }
            )
    return lines


def row_lines(found):
    lines = []
    for name, rows in found.items():
        fit = Fit(rows)
        gaps = fit.differences(np.zeros(2), np.array([row["observed"] for row in rows]))
        for row, gap in zip(rows, gaps, strict=True):
            line = {
                "sample": name,
                "longitude_id": row["longitude_id"],
                "julian_date": row["julian_date"],
                "opposition": row["opposition"],
                "altitude_degrees": f"{row['altitude']:.1f}",
                "mars_distance_in_suns": f"{row['proportion']:.4f}",
                "longitude_factor": f"{row['longitude_factor']:.3f}",
                "theory_minus_log_arcmin": f"{gap:.2f}",
            }
            for scale in ("Tycho", "Longomontanus", "modern"):
                line[f"parallax_in_longitude_{scale.lower()}_arcsec"] = (
                    f"{horizontal(row['proportion'], SCALES[scale]) * row['longitude_factor']:.1f}"
                )
            lines.append(line)
    return lines


def study():
    found = samples()
    return {
        "invariance": invariance_rows(found),
        "proportions": proportion_rows(),
        "corrections": correction_rows(),
        "fits": fit_rows(found),
        "withheld": withheld_rows(found[SAMPLES[0]]),
        "split": split_rows(found),
        "rows": row_lines(found),
    }


def write_tables(output):
    tables = study()
    output.mkdir(parents=True, exist_ok=True)
    for name, lines in tables.items():
        with (output / f"mars-scale-geometry-{name}.csv").open(
            "w", encoding="utf-8", newline=""
        ) as handle:
            writer = csv.DictWriter(handle, fieldnames=list(lines[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(lines)
    return tables


def plot(plt, output, tables):
    """The proportion of Mars's orb to the Sun's beside the size of the Sun's orb, by author."""
    ink, blue = "#263445", "#00699a"
    lines = tables["proportions"]
    places = range(len(lines), 0, -1)
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.1), sharey=True, layout="constrained")
    panels = (
        (
            "mars_orb_over_suns",
            "Radius of Mars\u2019s orb (the Sun\u2019s orb = 1)",
            "{:.4f}",
            False,
        ),
        (
            "sun_in_earth_radii",
            "Radius of the Sun\u2019s orb (Earth radii, logarithmic scale)",
            "{:,.0f}",
            True,
        ),
    )
    for axis, (field, label, form, logarithmic) in zip(axes, panels, strict=True):
        for place, line in zip(places, lines, strict=True):
            value = float(line[field])
            own = line["author"] != "modern"
            axis.plot(
                value,
                place,
                "o" if own else "s",
                ms=8,
                mfc=blue if own else "white",
                mec="white" if own else ink,
                mew=0.8 if own else 1.5,
                zorder=3,
            )
            axis.annotate(
                form.format(value),
                (value, place),
                xytext=(0, 9),
                textcoords="offset points",
                ha="center",
                fontsize=8.5,
                color=ink,
            )
        if logarithmic:
            axis.set_xscale("log")
            axis.set_xlim(700, 40000)
            axis.set_xticks([1000, 2000, 5000, 10000, 20000])
            axis.set_xticklabels(["1,000", "2,000", "5,000", "10,000", "20,000"])
            axis.minorticks_off()
        else:
            axis.set_xlim(1.45, 1.6)
        axis.set_xlabel(label, fontsize=9.5)
        axis.set_ylim(0.5, len(lines) + 0.8)
        axis.spines[["top", "right", "left"]].set_visible(False)
        axis.tick_params(colors=ink, labelsize=9)
        axis.tick_params(axis="y", length=0)
        axis.grid(color="#e3e6ea", lw=0.6, axis="x")
    axes[0].set_yticks(list(places))
    axes[0].set_yticklabels([line["author"] for line in lines])
    fig.savefig(output / "mars-scale-geometry.png", dpi=180)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, default=FIGURES)
    parser.add_argument("--figure", action="store_true", help="also draw the figure")
    parser.add_argument("--quiet", action="store_true", help="print nothing")
    arguments = parser.parse_args()
    tables = write_tables(arguments.output)
    if arguments.figure:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        plot(plt, arguments.output, tables)
    for name in (
        ()
        if arguments.quiet
        else ("invariance", "proportions", "corrections", "fits", "withheld", "split")
    ):
        print(f"\n{name}")
        for line in tables[name]:
            print("  " + " | ".join(str(value) for value in line.values()))


if __name__ == "__main__":
    main()
