"""Ask what separates the stars of January 16 to 19, 1583, in the parallax of Mars.

mars_parallax_log.py gives each star's run of nights its own parallax. In the
run that begins on January 16, 1583, the heart of Leo and the two heads of
Gemini stand some 200 arcseconds apart. This script changes one thing at a
time and fits each star again:

    python examples/mars_parallax_log_january.py --output docs/figures

The rules were fixed before any result was read.

Readings. The distances of Mars from five stars on the nights of January 16
to 19, as mars_parallax_log.py uses them, with Mars held at one place. Each
star is fitted alone: a parabola in time and one horizontal parallax. The star
in the armpit of the lower twin has two nights and takes a line.

Clock. The log gives the error of the greater clock at three noons. A reading
takes the error stated at the end of its night's entry: 5 minutes slower for
the night of January 17, 2 minutes 20 seconds faster for January 18, and 3
minutes 45 seconds slower for January 19, which the log found on the 21st. It
states none for the night of January 16. One case leaves that night as
printed and another gives it the 5 minutes of the next. A slower clock makes
the true hour later.

Instrument. The log names the instrument for four of these distances: the
sextant for the first, and the radius for three from the lower head of Gemini
on the morning of January 19. One case leaves out the three with the radius.
No other distance can be assigned.

Height. Tycho's table of refraction for the stars ends at 20 degrees. One case
leaves out every distance taken while Mars or the star stood below 20 degrees
in the sky of the fit. Two more keep them, with no refraction and with the
modern formula.

Sessions. For each star, each session of a night is left out in turn.

Agreement. For each case the four stars that begin on January 16 are compared:
their mean weighted by the session errors, the sum of the squared differences
from it in units of those errors, and the heart of Leo less the mean of the
two heads. Where leaving out a session cannot give an error, the error of the
fit stands in.

Transits. The two heads of Gemini crossed the meridian by the same clock on
January 16 and 18. The hour of each crossing is computed from Tycho's place of
the star and the Sun of the theory that Longomontanus printed, and set beside
the printed one.

The tables need NumPy. The figure needs Matplotlib. The script runs offline.
"""

import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import mars_model as mm
import mars_parallax_1587 as base
import mars_parallax_log as log
import numpy as np
from refraction_tables import STANDARD

HERE = Path(__file__).parent
CAMPAIGN = "1582-83"
NIGHTS = ("1583-01-16", "1583-01-17", "1583-01-18", "1583-01-19")
LEO, LOWER, UPPER = "heart of Leo", "lower head of Gemini", "upper head of Gemini"
FOUR = ("bright foot of Erichthonius", LOWER, UPPER, LEO)
DAWN = ("1583-01-18", "fourth")  # The session before sunrise on January 19.
FLOOR = 20.0  # Degrees, where Tycho's table of refraction for the stars ends.
SIDEREAL = 1.0027379  # Turns of the sky in one day.
CASE_FIELDS = [
    "case",
    "star",
    "readings",
    "sessions",
    "parallax_factor_range",
    "implied_parallax_arcsec",
    "fit_error_arcsec",
    "session_error_arcsec",
]
AGREEMENT_FIELDS = [
    "case",
    "weighted_mean_arcsec",
    "mean_error_arcsec",
    "squared_differences",
    "leo_less_heads_arcsec",
    "difference_error_arcsec",
]
SESSION_FIELDS = [
    "star",
    "night",
    "session",
    "first_clock",
    "last_clock",
    "readings",
    "instrument_named",
    "mars_altitude_deg",
    "star_altitude_deg",
    "parallax_factor",
    "refraction_table_arcsec",
    "refraction_modern_arcsec",
    "left_after_fit_arcsec",
    "parallax_without_session_arcsec",
]
CLOCK_FIELDS = [
    "kind",
    "night",
    "subject",
    "expression",
    "stated",
    "minutes_added",
    "computed_hour",
    "clock_ahead_seconds",
]


def inputs():
    return base.read("mars-parallax-log-january-inputs.csv")


def stated_minutes(first=0.0):
    """Minutes added to the clock of each night, from the errors the log states at noon."""
    minutes = {NIGHTS[0]: first}
    for row in inputs():
        if row["kind"] == "clock at noon":
            sense = 1 if row["stated"] == "slower" else -1
            minutes[row["night"]] = sense * float(row["seconds"]) / 60
    return minutes


def named():
    """Instrument the log names, by reading."""
    return {row["id"]: row["stated"] for row in inputs() if row["kind"] == "instrument"}


def campaign_rows():
    every = log.readings(CAMPAIGN)
    return every, [row for row in every if row["night"] in NIGHTS]


def names(rows):
    """The name each star carries most often, by its number in the Hipparcos catalog."""
    found = defaultdict(Counter)
    for row in rows:
        found[row["hip"]][row["star"]] += 1
    return {hip: count.most_common(1)[0][0] for hip, count in found.items()}


def by_star(records, name):
    stars = defaultdict(list)
    for record in records:
        stars[name[record["row"]["hip"]]].append(record)
    return stars


def star_line(case, star, members):
    found = log.fit(members)
    line = dict.fromkeys(CASE_FIELDS, "")
    factor = [member["factor"] for member in members]
    line.update(
        case=case,
        star=star,
        readings=len(members),
        sessions=len({member["key"] for member in members}),
        parallax_factor_range=f"{max(factor) - min(factor):.2f}" if factor else "",
    )
    if not np.isfinite(found["parallax"]):
        return line, None
    spread, _required = log.session_error(members)
    line.update(
        implied_parallax_arcsec=log.whole(found["parallax"]),
        fit_error_arcsec=log.whole(found["error"]) if np.isfinite(found["error"]) else "",
        session_error_arcsec=log.whole(spread) if np.isfinite(spread) else "",
    )
    error = spread if np.isfinite(spread) else found["error"]
    return line, (found["parallax"], error)


def agreement(case, values):
    """How far the four stars of January 16 stand from one another."""
    line = dict.fromkeys(AGREEMENT_FIELDS, "")
    line["case"] = case
    if any(values.get(star) is None for star in FOUR):
        return line
    value = np.array([values[star][0] for star in FOUR])
    error = np.array([values[star][1] for star in FOUR])
    weight = 1 / error**2
    mean = float(weight @ value / weight.sum())
    leo, low, high = (values[star] for star in (LEO, LOWER, UPPER))
    line.update(
        weighted_mean_arcsec=log.whole(mean),
        mean_error_arcsec=log.whole(1 / np.sqrt(weight.sum())),
        squared_differences=f"{float(weight @ (value - mean) ** 2):.1f}",
        leo_less_heads_arcsec=log.whole(leo[0] - (low[0] + high[0]) / 2),
        difference_error_arcsec=log.whole(np.sqrt(leo[1] ** 2 + (low[1] ** 2 + high[1] ** 2) / 4)),
    )
    return line


def cases(sky, rows, published):
    """Each case as a name and the records that enter it."""
    table = base.tycho_table()
    radius = {key for key, instrument in named().items() if instrument == "radius"}
    high = {
        record["row"]["id"]
        for record in published
        if min(record["mars_altitude"], record["star_altitude"]) >= FLOOR
    }
    first, second = stated_minutes(), stated_minutes(first=stated_minutes()[NIGHTS[1]])
    return [
        ("as published", published),
        (
            "clock errors stated at noon",
            log.evaluate(sky, rows, table, lambda _row, key: first[key[0]]),
        ),
        (
            "clock errors stated at noon, the first night as the second",
            log.evaluate(sky, rows, table, lambda _row, key: second[key[0]]),
        ),
        (
            "without the three distances with the radius",
            [record for record in published if record["row"]["id"] not in radius],
        ),
        (
            "Mars and the star both above 20 degrees",
            [record for record in published if record["row"]["id"] in high],
        ),
        ("no refraction", log.evaluate(sky, rows, None)),
        ("modern refraction", log.evaluate(sky, rows, STANDARD)),
    ]


def session_lines(star, members, modern):
    """One line for each session of a star, with the star's parallax without it."""
    found = log.fit(members)
    remains = dict(zip(found["used"], found["remains"], strict=True))
    instrument = named()
    lines = []
    for key in sorted(
        {member["key"] for member in members},
        key=lambda key: min(member["jd"] for member in members if member["key"] == key),
    ):
        inside = [index for index, member in enumerate(members) if member["key"] == key]
        own = sorted((members[index] for index in inside), key=lambda member: member["jd"])
        without = log.fit([member for member in members if member["key"] != key])["parallax"]
        mean = {
            name: float(np.mean([member[name] for member in own]))
            for name in ("mars_altitude", "star_altitude", "factor", "refraction")
        }
        lines.append(
            {
                "star": star,
                "night": key[0],
                "session": key[1],
                "first_clock": own[0]["row"]["clock_expression"],
                "last_clock": own[-1]["row"]["clock_expression"],
                "readings": len(own),
                "instrument_named": " ".join(
                    sorted(
                        {instrument[m["row"]["id"]] for m in own if m["row"]["id"] in instrument}
                    )
                ),
                "mars_altitude_deg": f"{mean['mars_altitude']:.1f}",
                "star_altitude_deg": f"{mean['star_altitude']:.1f}",
                "parallax_factor": f"{mean['factor']:.3f}",
                "refraction_table_arcsec": log.whole(mean["refraction"]),
                "refraction_modern_arcsec": log.whole(
                    float(np.mean([modern[member["row"]["id"]] for member in own]))
                ),
                "left_after_fit_arcsec": log.whole(
                    float(np.mean([remains[index] for index in inside if index in remains]))
                ),
                "parallax_without_session_arcsec": (
                    log.whole(without) if np.isfinite(without) else ""
                ),
            }
        )
    return lines


def crossing(sky, hip, moment):
    """Apparent time at which a star crosses the meridian, near a given moment."""
    for _ in range(4):
        star, up = sky.star(hip, moment), sky.up(moment)
        turn = np.arctan2(star[1], star[0]) - np.arctan2(up[1], up[0])
        moment += (turn + np.pi) % (2 * np.pi) / (2 * np.pi * SIDEREAL) - 0.5 / SIDEREAL
    return moment


def clock_lines(name):
    """The clock errors stated at noon and the printed hours of the transits."""
    sky = log.LogSky(CAMPAIGN)
    hips = {star: hip for hip, star in name.items()}
    minutes = stated_minutes()
    lines = []
    for row in inputs():
        if row["kind"] == "instrument":
            continue
        line = dict.fromkeys(CLOCK_FIELDS, "")
        line.update({field: row[field] for field in ("kind", "night", "subject", "expression")})
        line["stated"] = row["stated"]
        if row["kind"] == "clock at noon":
            line["minutes_added"] = f"{minutes[row['night']]:+.2f}"
        else:
            noon = mm.julian_day_number(date.fromisoformat(row["night"]))
            printed = noon + float(row["seconds"]) / 86400
            computed = crossing(sky, hips[row["subject"]], printed)
            hours = (computed - noon) * 24
            whole = int(hours)
            line["computed_hour"] = f"{whole} {int((hours - whole) * 60):02d} " + (
                f"{(hours * 3600) % 60:02.0f}"
            )
            line["clock_ahead_seconds"] = log.whole((printed - computed) * 86400)
        lines.append(line)
    return lines


def study():
    every, rows = campaign_rows()
    name = names(rows)
    sky = log.LogSky(CAMPAIGN, held=log.holder(every))
    published = log.evaluate(sky, rows, base.tycho_table())
    modern = {
        record["row"]["id"]: record["refraction"] for record in log.evaluate(sky, rows, STANDARD)
    }
    case_lines, agreement_lines = [], []
    for case, records in cases(sky, rows, published):
        values = {}
        for star, members in by_star(records, name).items():
            line, values[star] = star_line(case, star, members)
            case_lines.append(line)
        agreement_lines.append(agreement(case, values))
    sessions = []
    for star, members in by_star(published, name).items():
        sessions += session_lines(star, members, modern)
    return {
        "cases": (CASE_FIELDS, case_lines),
        "agreement": (AGREEMENT_FIELDS, agreement_lines),
        "sessions": (SESSION_FIELDS, sessions),
        "clock": (CLOCK_FIELDS, clock_lines(name)),
    }


def write_tables(output):
    tables = study()
    output.mkdir(parents=True, exist_ok=True)
    for label, (fields, lines) in tables.items():
        with (output / f"mars-parallax-log-january-{label}.csv").open(
            "w", encoding="utf-8", newline=""
        ) as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(lines)
    return tables


def plot(plt, output):
    """What is left of each star's distances once its trend is taken out, by parallax factor.

    The label on the morning of January 19 was added after the tables were read.
    """
    ink, quiet, blue = "#263445", "#89939f", "#00699a"
    every, rows = campaign_rows()
    name = names(rows)
    sky = log.LogSky(CAMPAIGN, held=log.holder(every))
    stars = by_star(log.evaluate(sky, rows, base.tycho_table()), name)
    radius = {key for key, instrument in named().items() if instrument == "radius"}
    fig, axes = plt.subplots(1, 4, figsize=(12.5, 3.7), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.065, right=0.99, top=0.84, bottom=0.19, wspace=0.08)
    for axis, star in zip(axes, FOUR, strict=True):
        members = stars[star]
        matrix, used, _labels = log.design(members)
        trend, factor = matrix[:, :-1], matrix[:, -1]
        left = np.array([members[index]["left"] for index in used])
        clear = np.eye(len(used)) - trend @ np.linalg.pinv(trend)
        across, along = clear @ factor, clear @ left
        found = log.fit(members)
        low = np.array(
            [
                min(members[index]["mars_altitude"], members[index]["star_altitude"]) < FLOOR
                for index in used
            ]
        )
        rod = np.array([members[index]["row"]["id"] in radius for index in used])
        span = np.array([-0.62, 0.62])
        axis.axhline(0, color="#e3e6ea", lw=0.8, zorder=0)
        axis.plot(span, span * sky.tycho_parallax, color=ink, lw=1.1, ls="--", zorder=1)
        axis.plot(span, span * found["parallax"], color=blue, lw=2, zorder=2)
        for chosen, style in (
            (~low & ~rod, {"marker": "o", "mfc": blue, "mec": "white", "mew": 0.8}),
            (low & ~rod, {"marker": "o", "mfc": "white", "mec": blue, "mew": 1.5}),
            (rod, {"marker": "s", "mfc": "white", "mec": ink, "mew": 1.5}),
        ):
            axis.plot(across[chosen], along[chosen], ls="", ms=7, zorder=3, **style)
        dawn = np.array([members[index]["key"] == DAWN for index in used]) & ~rod
        if star in (LOWER, UPPER):
            axis.annotate(
                "morning of\nJanuary 19",
                (across[dawn].mean(), along[dawn].mean()),
                xytext=(-12, 0),
                textcoords="offset points",
                ha="right",
                va="center",
                fontsize=8.5,
                color=ink,
            )
        value = f"{found['parallax']:+.0f}″".replace("-", "−")
        axis.set_title(f"{star}\n{value}", loc="left", fontsize=10, color=ink, fontweight="bold")
        axis.set_xlim(*span)
        axis.set_ylim(-260, 260)
        axis.spines[["top", "right"]].set_visible(False)
        axis.tick_params(colors=ink, labelsize=9)
        axis.grid(color="#e3e6ea", lw=0.6)
    axes[0].set_ylabel("Left after the trend (arcseconds)", color=ink)
    fig.supxlabel(
        "Parallax factor, with each star\u2019s own trend taken out", fontsize=10, color=ink
    )
    axes[0].text(
        0.6,
        0.6 * sky.tycho_parallax + 14,
        f"the log\u2019s {sky.tycho_parallax:.0f}″",
        ha="right",
        va="bottom",
        fontsize=8.5,
        color=ink,
    )
    handles = [
        plt.Line2D([], [], ls="", marker="o", ms=7, mfc=blue, mec="white", label="both above 20°"),
        plt.Line2D(
            [],
            [],
            ls="",
            marker="o",
            ms=7,
            mfc="white",
            mec=blue,
            mew=1.5,
            label="Mars or the star below 20°",
        ),
        plt.Line2D(
            [], [], ls="", marker="s", ms=7, mfc="white", mec=ink, mew=1.5, label="with the radius"
        ),
        plt.Line2D([], [], color=blue, lw=2, label="the star\u2019s own fit"),
    ]
    axes[3].legend(handles=handles, loc="lower right", fontsize=8, frameon=False, labelcolor=quiet)
    fig.savefig(output / "mars-parallax-log-january.png", dpi=180)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, default=Path("docs/figures"))
    parser.add_argument("--figure", action="store_true", help="also draw the figure")
    parser.add_argument("--quiet", action="store_true", help="write the tables without printing")
    arguments = parser.parse_args()
    tables = write_tables(arguments.output)
    for fields, lines in () if arguments.quiet else tables.values():
        for line in lines:
            print(" | ".join(str(line[field]) for field in fields))
    if arguments.figure:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        plot(plt, arguments.output)


if __name__ == "__main__":
    main()
