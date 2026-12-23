"""Ask Tycho's logs for the parallax of Mars without a modern ephemeris.

mars_parallax_1583.py and mars_parallax_1587.py take the motion of Mars
between two sessions of a night from JPL DE441. Here the readings give it:

    python examples/mars_parallax_log.py --output docs/figures

The rules were fixed before any result was read.

Readings. The selected readings of the two studies, the further stars of
1582 and 1583 that the extension marks for parallax, and the neighboring
readings that mars_parallax_log_select.py selects.

Blocks. The nights of one star form a block while no more than three days
pass between one night and the next. A block of one night gives no motion and
is left out.

Motion. In a block the distance of Mars from the star, freed of parallax and
refraction, follows a straight line in time when the block has two nights and
a parabola when it has three or more. Each block has its own line. All blocks
share one horizontal parallax, which multiplies the parallax factor of each
reading. The fit is by least squares.

Sky. The parallax factor and the refraction need the directions of Mars, the
star, and the zenith within about half a degree. The star comes from Tycho's
printed catalog, moved from the end of 1600 at his 51 arcseconds a year. Mars
and the Sun come from the Tychonic theory that Longomontanus printed, which
longomontanus_mars.py runs from its own epochs. The Sun turns the printed
apparent time into the hour angle. In the first estimate Mars is held at one
place for the whole block, so that the theory supplies no motion. The second
lets Mars follow the theory's path and fits the same lines to what is left.
The third keeps that path and gives each star one constant on each night, the
estimator of the two published studies with the theory in place of DE441.

Refraction. Tycho's table for the fixed stars, which ends at 20 degrees. No
refraction and the modern formula are two further cases.

Uncertainty. Each session of a night is left out in turn and the fit repeated.

Trial. Before the readings are used, the three estimates are run on distances
computed for the same clocks and stars from a Keplerian orbit of the Earth
and Mars with a known parallax put in. The orbit is a stand-in for the real
motion and is used nowhere else.

The tables need NumPy. The figure needs Matplotlib. The script runs offline.
"""

import argparse
import csv
import functools
from collections import defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path

import longomontanus_mars as lm
import longomontanus_sun as ls
import mars_model as mm
import mars_parallax_1587 as base
import numpy as np
from planetary_parallax import LATITUDE, load_inputs
from refraction_tables import STANDARD
from solar_theory import J2000

HERE = Path(__file__).parent
GAP_DAYS = 3
OBLIQUITY = np.deg2rad(23 + 31.5 / 60)  # Tycho's obliquity of the ecliptic.
PRECESSION = 51 / 3600  # Degrees a year, his rate for the fixed stars.
CATALOG_YEAR = 1601.0  # His catalog is for the end of the year 1600.
MODERN_PRECESSION = 50.29 / 3600  # Degrees a year, used for the trial orbit alone.
READING_SD, SESSION_SD = 60.0, 30.0  # Arcseconds, the errors of the recovery study.
INJECTED = (0, 12, 60, 120, 240, 300)
ESTIMATES = (
    "readings alone",
    "theory's path, a line for each block",
    "theory's path, a constant for each night and star",
)
CAMPAIGNS = {"1582-83": "mars_1582", "1587": "mars_1587"}
SUMMARY_FIELDS = [
    "campaign",
    "estimate",
    "case",
    "readings",
    "blocks",
    "implied_parallax_arcsec",
    "standard_error_arcsec",
    "session_error_arcsec",
    "sessions_required",
    "scatter_arcsec",
]
BLOCK_FIELDS = [
    "campaign",
    "star",
    "first_night",
    "nights",
    "sessions",
    "readings",
    "trend",
    "parallax_factor_range",
    "implied_parallax_arcsec",
    "standard_error_arcsec",
]
TRIAL_FIELDS = [
    "campaign",
    "estimate",
    "case",
    "injected_arcsec",
    "recovered_arcsec",
    "difference_arcsec",
    "sampling_sd_arcsec",
    "detected_at_80_percent_arcsec",
]
READING_FIELDS = [
    "campaign",
    "id",
    "night",
    "session",
    "star",
    "clock_expression",
    "local_apparent_jd",
    "observed_arcmin",
    "refraction_arcsec",
    "parallax_factor",
    "block",
    "left_after_fit_arcsec",
]


def whole(value):
    """A whole number of arcseconds. A zero carries no sign, whatever the rounding left."""
    text = f"{value:.0f}"
    return "0" if text == "-0" else text


def local(row):
    """Julian date in apparent time at Uraniborg: a whole number at apparent noon."""
    hours = (0 if row["clock_origin"] == "noon" else 12) + float(
        Fraction(row["clock_seconds"])
    ) / 3600
    return mm.julian_day_number(date.fromisoformat(row["night"])) + hours / 24


def ecliptic(longitude, latitude):
    """Direction on the equator of date from an ecliptic place in degrees."""
    x, y, z = base.unit(np.deg2rad(longitude), np.deg2rad(latitude))
    return np.array(
        [
            x,
            y * np.cos(OBLIQUITY) - z * np.sin(OBLIQUITY),
            y * np.sin(OBLIQUITY) + z * np.cos(OBLIQUITY),
        ]
    )


@functools.cache
def tycho_places():
    """Longitude and latitude of each identified star in Tycho's catalog, in degrees."""
    stars = {
        row["brahe_context"]: row["hip"]
        for row in base.read("stellar-catalog-identifications.csv")
        if row["hip"]
    }
    return {
        stars[row["context"]]: (float(Fraction(row["lon"])), float(Fraction(row["lat"])))
        for row in base.read("stellar-catalog-places.csv")
        if row["author"] == "brahe" and row["context"] in stars and row["lon"] and row["lat"]
    }


@functools.cache
def theory_place(moment):
    return lm.theories()["as directed"].place(moment - ls.EPOCH)


def kepler_place(moment):
    """Longitude and latitude of Mars from the Earth by a Keplerian orbit, for the trial."""
    days = moment - mm.SITE_EAST_LONGITUDE / 360 - J2000
    sight = mm.heliocentric_orbit(days, mm.MARS_ELEMENTS) - mm.heliocentric_orbit(
        days, mm.EARTH_ELEMENTS
    )
    longitude = np.rad2deg(np.arctan2(sight[1], sight[0])) + MODERN_PRECESSION * days / 365.25
    return float(longitude % 360), float(np.rad2deg(np.arcsin(sight[2] / np.linalg.norm(sight))))


class LogSky(base.Sky):
    """Distances of Mars from Tycho's stars, with nothing from a modern ephemeris.

    `held` maps a reading's moment to the moment at which Mars's place is taken.
    `path` replaces the theory's place of Mars, and `moved` adds degrees to its
    longitude.
    """

    def __init__(self, campaign, held=None, path=None, moved=0.0):
        inputs = load_inputs()
        key = CAMPAIGNS[campaign]
        self.tycho_parallax = float(
            inputs[key + "_parallax"] / np.cos(np.deg2rad(inputs[key + "_altitude"]))
        )
        self.held, self.path, self.moved = held, path, moved

    def planet(self, moment):
        if self.held:
            moment = self.held(moment)
        if self.path:
            longitude, latitude = self.path(moment)
        else:
            place = theory_place(round(moment, 6))
            longitude, latitude = place["longitude"], place["latitude"]
        return ecliptic(longitude + self.moved, latitude), None

    def star(self, hip, moment):
        longitude, latitude = tycho_places()[hip]
        year = 2000 + (moment - J2000) / 365.25
        return ecliptic(longitude - PRECESSION * (CATALOG_YEAR - year), latitude)

    def up(self, moment):
        """The zenith of Uraniborg, from the theory's Sun and the apparent hour."""
        place = theory_place(round(moment, 6))
        sun = ecliptic(place["sun"] + place["equinox"], 0.0)
        turn = np.arctan2(sun[1], sun[0]) + 2 * np.pi * (moment % 1)
        return base.unit(turn, LATITUDE)

    def distance(self, moment, hip, parallax=0.0, air=None):
        planet, star, up = self.planet(moment)[0], self.star(hip, moment), self.up(moment)
        if parallax:
            planet = planet / np.sin(parallax / base.ARCSECONDS) - up
            planet /= np.linalg.norm(planet)
        if air:
            planet, star = base.raised(planet, up, air), base.raised(star, up, air)
        return base.angle(planet, star)

    def modern_parallax(self, moment):
        return 0.0

    def altitudes(self, moment, hip, air=None):
        up = self.up(moment)
        seen = [self.planet(moment)[0], self.star(hip, moment)]
        if air:
            seen = [base.raised(direction, up, air) for direction in seen]
        return tuple(float(np.rad2deg(np.arcsin(direction @ up))) for direction in seen)


def readings(campaign):
    """Every reading of a campaign in one form, with the neighbors marked."""
    if campaign == "1582-83":
        import mars_parallax_1583 as early

        rows = [
            {**row, "star": early.STARS[row["hip"]]}
            for row in base.read("mars-parallax-1583-readings.csv")
        ]
        rows += [
            row for row in base.read("mars-parallax-1583-extension.csv") if row["use"] == "parallax"
        ]
    else:
        rows = [
            {**row, "night": row["julian_date"], "session": base.session(row)}
            for row in base.read("mars-parallax-readings.csv")
        ]
    rows = [{**row, "neighbor": ""} for row in rows]
    rows += [
        {**row, "neighbor": "yes"}
        for row in base.read("mars-parallax-log-neighbors.csv")
        if row["campaign"] == campaign
    ]
    return [row for row in rows if row["hip"] in tycho_places()]


def blocks(rows):
    """The block of each night and star, and the nights of each block."""
    nights = defaultdict(set)
    for row in rows:
        nights[row["hip"]].add(row["night"])
    of, members = {}, {}
    for hip, found in nights.items():
        run = []
        for night in sorted(found):
            if run and (date.fromisoformat(night) - date.fromisoformat(run[-1])).days > GAP_DAYS:
                run = []
            run.append(night)
            of[night, hip] = (hip, run[0])
            members[hip, run[0]] = run
    return of, members


def holder(rows):
    """Function that sends a moment to the middle of the run of nights it belongs to."""
    days = sorted({mm.julian_day_number(date.fromisoformat(row["night"])) for row in rows})
    runs = []
    for day in days:
        if runs and day - runs[-1][-1] <= GAP_DAYS:
            runs[-1].append(day)
        else:
            runs.append([day])
    middles = [(run[0] + run[-1]) / 2 + 0.5 for run in runs]
    return lambda moment: min(middles, key=lambda middle: abs(middle - moment))


def evaluate(sky, rows, air, shift=None):
    return base.evaluate(
        sky, rows, shift, air, when=local, phase=lambda row: row["session"], night="night"
    )


def design(records, lines=True):
    """Columns of the fit, the readings that enter it, and the block of each."""
    of, members = blocks([record["row"] for record in records])
    columns, used, labels = [], [], []
    for index, record in enumerate(records):
        block = of[record["group"]]
        if lines and len(members[block]) < 2:
            continue
        used.append(index)
        labels.append(block if lines else record["group"])
    factor = np.array([records[index]["factor"] for index in used])
    for label in dict.fromkeys(labels):
        inside = np.array([name == label for name in labels])
        degree = (1 if len(members[label]) == 2 else 2) if lines else 0
        time = np.array([records[index]["jd"] for index in used])
        time = np.where(inside, time - time[inside].mean(), 0.0)
        columns += [np.where(inside, time**power, 0.0) for power in range(degree + 1)]
    return np.column_stack([*columns, factor]), used, labels


def fit(records, lines=True, left=None):
    """Horizontal parallax, its standard error, the weights of the readings, and the design."""
    matrix, used, labels = design(records, lines)
    if not used or np.linalg.matrix_rank(matrix) == np.linalg.matrix_rank(matrix[:, :-1]):
        return {"parallax": float("nan"), "used": used, "labels": labels, "blocks": 0}
    left = np.array([records[index]["left"] for index in used]) if left is None else left[used]
    weights = np.linalg.pinv(matrix)[-1]
    solution = np.linalg.lstsq(matrix, left, rcond=None)[0]
    remains = left - matrix @ solution
    freedom = len(left) - np.linalg.matrix_rank(matrix)
    scatter = float(np.sqrt(remains @ remains / freedom)) if freedom > 0 else float("nan")
    return {
        "parallax": float(solution[-1]),
        "error": scatter * float(np.linalg.norm(weights)),
        "scatter": scatter,
        "weights": weights,
        "used": used,
        "labels": labels,
        "remains": remains,
        "blocks": len(set(labels)),
    }


def session_error(records, lines=True):
    """Jackknife standard error from leaving out each session of a night in turn.

    Also counts the sessions without which the readings no longer fix a parallax.
    Those are left out of the standard error.
    """
    sessions = sorted({record["key"] for record in records})
    found = np.array(
        [
            fit([record for record in records if record["key"] != session], lines)["parallax"]
            for session in sessions
        ]
    )
    required = int(np.sum(np.isnan(found)))
    found = found[np.isfinite(found)]
    if len(found) < 2:
        return float("nan"), required
    spread = np.sqrt((len(found) - 1) / len(found) * np.sum((found - found.mean()) ** 2))
    return float(spread), required


def skies(campaign, rows):
    """The sky of each estimate: Mars held in place, then following the theory twice."""
    return (
        (ESTIMATES[0], LogSky(campaign, held=holder(rows)), True),
        (ESTIMATES[1], LogSky(campaign), True),
        (ESTIMATES[2], LogSky(campaign), False),
    )


def summary_line(campaign, estimate, case, records, lines, sessions=True):
    found = fit(records, lines)
    line = dict.fromkeys(SUMMARY_FIELDS, "")
    line.update(campaign=campaign, estimate=estimate, case=case, readings=len(found["used"]))
    if np.isnan(found["parallax"]):
        return line
    line.update(
        blocks=found["blocks"],
        implied_parallax_arcsec=f"{found['parallax']:.0f}",
        standard_error_arcsec=f"{found['error']:.0f}",
        scatter_arcsec=f"{found['scatter']:.0f}",
    )
    if sessions:
        spread, required = session_error(records, lines)
        line.update(
            session_error_arcsec="" if np.isnan(spread) else f"{spread:.0f}",
            sessions_required=required,
        )
    return line


def block_lines(campaign, records):
    """The first estimate block by block."""
    found = fit(records)
    lines = []
    for label in dict.fromkeys(found["labels"]):
        members = [
            records[index]
            for index, name in zip(found["used"], found["labels"], strict=True)
            if name == label
        ]
        nights = sorted({member["key"][0] for member in members})
        factor = [member["factor"] for member in members]
        line = {
            "campaign": campaign,
            "star": members[0]["row"]["star"],
            "first_night": nights[0],
            "nights": len(nights),
            "sessions": len({member["key"] for member in members}),
            "readings": len(members),
            "trend": "line" if len(nights) == 2 else "parabola",
            "parallax_factor_range": f"{max(factor) - min(factor):.2f}",
            "implied_parallax_arcsec": "",
            "standard_error_arcsec": "",
        }
        alone = fit(members)
        if np.isfinite(alone["parallax"]):
            line["implied_parallax_arcsec"] = f"{alone['parallax']:.0f}"
            if np.isfinite(alone["error"]):
                line["standard_error_arcsec"] = f"{alone['error']:.0f}"
        lines.append(line)
    return lines


def trial(campaign, rows, air):
    """Put a known parallax into distances from a Keplerian orbit and recover it."""
    truth = LogSky(campaign, path=kepler_place)
    every, lines = rows, []
    for estimate, sky, trend in skies(campaign, every):
        rows = every if trend else [row for row in every if not row["neighbor"]]
        moments = [local(row) for row in rows]
        records = evaluate(sky, rows, air)
        computed = np.array([record["observed"] - record["left"] for record in records])
        found = fit(records, trend)
        weights = np.zeros(len(records))
        weights[found["used"]] = found["weights"]
        sessions = defaultdict(float)
        for record, weight in zip(records, weights, strict=True):
            sessions[(*record["key"], record["row"]["hip"])] += weight
        spread = float(
            np.hypot(
                READING_SD * np.linalg.norm(weights),
                SESSION_SD * np.linalg.norm(list(sessions.values())),
            )
        )
        cases = [("same refraction", air, parallax) for parallax in INJECTED]
        cases.append(("modern refraction in the trial sky", STANDARD, 0))
        for case, trial_air, parallax in cases:
            seen = np.array(
                [
                    truth.distance(moment, row["hip"], parallax, trial_air)
                    for moment, row in zip(moments, rows, strict=True)
                ]
            )
            recovered = float(weights @ (seen - computed))
            lines.append(
                {
                    "campaign": campaign,
                    "estimate": estimate,
                    "case": case,
                    "injected_arcsec": parallax,
                    "recovered_arcsec": f"{recovered:.1f}",
                    "difference_arcsec": f"{recovered - parallax:+.1f}",
                    "sampling_sd_arcsec": f"{spread:.1f}",
                    "detected_at_80_percent_arcsec": f"{(1.959964 + 0.841621) * spread:.0f}",
                }
            )
    return lines


def campaign_study(campaign):
    rows = readings(campaign)
    table = base.tycho_table()
    summary, kept = [], None
    for estimate, sky, trend in skies(campaign, rows):
        own = rows if trend else [row for row in rows if not row["neighbor"]]
        records = evaluate(sky, own, table)
        summary.append(
            summary_line(campaign, estimate, "refractions from the log's table", records, trend)
        )
        if estimate == ESTIMATES[0]:
            kept = records
            for case, air in (("no refraction", None), ("modern refraction", STANDARD)):
                summary.append(
                    summary_line(campaign, estimate, case, evaluate(sky, rows, air), trend, False)
                )
            for minutes in (-base.STEP_MINUTES, base.STEP_MINUTES):
                shifted = evaluate(sky, rows, table, lambda _row, _key, minutes=minutes: minutes)
                summary.append(
                    summary_line(
                        campaign,
                        estimate,
                        f"every clock {minutes:+d} minutes",
                        shifted,
                        trend,
                        False,
                    )
                )
            aside = LogSky(campaign, held=holder(rows), moved=0.5)
            summary.append(
                summary_line(
                    campaign,
                    estimate,
                    "Mars placed half a degree farther east",
                    evaluate(aside, rows, table),
                    trend,
                    False,
                )
            )
            chosen = [row for row in rows if not row["neighbor"]]
            summary.append(
                summary_line(
                    campaign,
                    estimate,
                    "without the neighboring readings",
                    evaluate(sky, chosen, table),
                    trend,
                    False,
                )
            )
    found = fit(kept)
    remains = dict(zip(found["used"], found["remains"], strict=True))
    block = dict(zip(found["used"], found["labels"], strict=True))
    lines = [
        {
            "campaign": campaign,
            "id": record["row"]["id"],
            "night": record["key"][0],
            "session": record["key"][1],
            "star": record["row"]["star"],
            "clock_expression": record["row"]["clock_expression"],
            "local_apparent_jd": f"{record['jd']:.5f}",
            "observed_arcmin": f"{record['observed'] / 60:.2f}",
            "refraction_arcsec": whole(record["refraction"]),
            "parallax_factor": f"{record['factor']:.3f}",
            "block": block[index][1] if index in block else "",
            "left_after_fit_arcsec": whole(remains[index]) if index in remains else "",
        }
        for index, record in enumerate(kept)
    ]
    return summary, block_lines(campaign, kept), trial(campaign, rows, table), lines


def study():
    tables = {
        "summary": (SUMMARY_FIELDS, []),
        "blocks": (BLOCK_FIELDS, []),
        "trial": (TRIAL_FIELDS, []),
        "readings": (READING_FIELDS, []),
    }
    for campaign in CAMPAIGNS:
        for name, lines in zip(tables, campaign_study(campaign), strict=True):
            tables[name][1].extend(lines)
    return tables


def write_tables(output):
    tables = study()
    output.mkdir(parents=True, exist_ok=True)
    for name, (fields, lines) in tables.items():
        with (output / f"mars-parallax-log-{name}.csv").open(
            "w", encoding="utf-8", newline=""
        ) as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(lines)
    return tables


def modern_parallax(campaign):
    """Mean horizontal parallax of Mars over a campaign's cached DE441 distances."""
    from planetary_parallax import AU_IN_EARTH_RADII

    name = (
        "mars-parallax-1583-ephemeris.csv"
        if campaign == "1582-83"
        else "mars-parallax-ephemeris.csv"
    )
    distances = np.array([float(row["distance_au"]) for row in base.read(name)])
    return float(np.mean(np.arcsin(1 / (distances * AU_IN_EARTH_RADII))) * base.ARCSECONDS)


def plot(plt, output, tables):
    """Each estimate of the horizontal parallax with its session error, by campaign."""
    ink, quiet, blue = "#263445", "#89939f", "#00699a"
    low, high = -420.0, 520.0
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.9), sharex=True, layout="constrained")
    for axis, campaign in zip(axes, CAMPAIGNS, strict=True):
        lines = [
            line
            for line in tables["summary"][1]
            if line["campaign"] == campaign and line["case"] == "refractions from the log's table"
        ]
        published = "1583" if campaign == "1582-83" else "1587"
        with (output / f"mars-parallax-{published}-summary.csv").open(encoding="utf-8") as handle:
            modern_fit = next(csv.DictReader(handle))
        rows = [
            (
                line["estimate"],
                float(line["implied_parallax_arcsec"]),
                float(line["session_error_arcsec"]),
                True,
            )
            for line in lines
        ]
        rows.append(
            (
                "motion from DE441, a constant for each night and star",
                float(modern_fit["implied_parallax_arcsec"]),
                float(modern_fit["standard_error_arcsec"]),
                False,
            )
        )
        for place, (_name, value, error, own) in zip(range(len(rows), 0, -1), rows, strict=True):
            span = (max(value - error, low), min(value + error, high))
            axis.plot(span, (place, place), color=quiet, lw=3, solid_capstyle="butt", zorder=1)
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
                f"{value:+.0f}″ ± {error:,.0f}″".replace("-", "−"),
                (value, place),
                xytext=(0, 9),
                textcoords="offset points",
                ha="center",
                fontsize=8.5,
                color=ink,
            )
        sky = LogSky(campaign)
        for value, style, label in (
            (sky.tycho_parallax, "--", f"in the log, {sky.tycho_parallax:.0f}″"),
            (modern_parallax(campaign), "-", f"DE441, {modern_parallax(campaign):.0f}″"),
        ):
            axis.axvline(value, color=ink, lw=1.1, ls=style, zorder=0)
            axis.text(
                value, len(rows) + 0.72, label, ha="center", va="bottom", fontsize=8.5, color=ink
            )
        axis.set_title(f"{campaign}\n", loc="left", fontsize=10.5, color=ink, fontweight="bold")
        axis.set_xlim(low, high)
        axis.set_ylim(0.4, len(rows) + 0.7)
        axis.set_yticks(range(len(rows), 0, -1))
        axis.set_yticklabels(
            [
                "readings alone",
                "theory\u2019s path,\na line for each block",
                "theory\u2019s path, a constant\nfor each night and star",
                "motion from DE441, a constant\nfor each night and star",
            ]
        )
        axis.set_xlabel("Horizontal parallax of Mars (arcseconds)")
        axis.spines[["top", "right", "left"]].set_visible(False)
        axis.tick_params(colors=ink, labelsize=9)
        axis.tick_params(axis="y", length=0)
        axis.grid(color="#e3e6ea", lw=0.6, axis="x")
    axes[1].tick_params(axis="y", labelleft=False)
    fig.savefig(output / "mars-parallax-log.png", dpi=180)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, default=Path("docs/figures"))
    parser.add_argument("--trial-only", action="store_true", help="print the trial and stop")
    parser.add_argument("--figure", action="store_true", help="also draw the figure")
    arguments = parser.parse_args()
    if arguments.trial_only:
        for campaign in CAMPAIGNS:
            for line in trial(campaign, readings(campaign), base.tycho_table()):
                print(" | ".join(str(value) for value in line.values()))
        return
    tables = write_tables(arguments.output)
    if arguments.figure:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        plot(plt, arguments.output, tables)
    for name in ("summary", "blocks"):
        print(f"\n{name}")
        for line in tables[name][1]:
            print("  " + " | ".join(str(value) for value in line.values()))


if __name__ == "__main__":
    main()
