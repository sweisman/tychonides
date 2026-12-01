"""Tycho's sizes and distances of the heavenly bodies beside his own inputs and modern values.

    python examples/body_sizes.py --output docs/figures

Reads body-sizes-bodies.csv, which body_sizes_select.py takes from the catalog,
and runs offline. The rules:

- A true diameter is the chord that an apparent diameter subtends at a
  distance, in diameters of the Earth. Each printed ratio of diameters is set
  beside the one that follows from the apparent diameter and distance printed
  with it, and each printed bulk beside the cube of that ratio.
- The modern apparent diameter of a body is that of its mean radius at the
  distance the book describes: the Sun and the Moon at their mean distances,
  Mercury and Venus as far off as the Sun, and Mars, Jupiter, and Saturn at
  the mean distances of their orbits from the Sun. Saturn's rings are not
  counted.
- A semidiameter of the Earth is its equatorial radius, 6378.137 km. The
  astronomical unit is 149,597,870.7 km. Mean radii are 695,700 km for the
  Sun, 1737.4 km for the Moon, and 2439.7, 6051.8, 3389.5, 69,911, and
  58,232 km for Mercury, Venus, Mars, Jupiter, and Saturn. The Moon's mean
  distance is 384,400 km, and the orbits of Mars, Jupiter, and Saturn have
  semimajor axes of 1.52371, 5.20289, and 9.53668 astronomical units.
"""

import argparse
import csv
import functools
import math
from fractions import Fraction
from pathlib import Path

from meridian_stars import shown
from solstice_altitudes import write_csv

HERE = Path(__file__).resolve().parent
EARTH, UNIT = 6378.137, 149597870.7  # Kilometers.
MODERN = {  # Mean radius and the distance of the configuration the book describes, in kilometers.
    "Sun": (695700.0, UNIT),
    "Moon": (1737.4, 384400.0),
    "Mercury": (2439.7, UNIT),
    "Venus": (6051.8, UNIT),
    "Mars": (3389.5, 1.52371034 * UNIT),
    "Jupiter": (69911.0, 5.20288700 * UNIT),
    "Saturn": (58232.0, 9.53667594 * UNIT),
}
SECOND = math.pi / 648000  # Radians.
ECCENTRICITY = 0.0169  # Of the Earth's orbit in Tycho's time.
BODY_FIELDS = [
    "body",
    "group",
    "printed_page",
    "diameter",
    "diameter_arcsec",
    "distance_semidiameters",
    "distance_in_distances_of_the_sun",
    "recomputed_diameter",
    "printed_ratio",
    "printed_diameter",
    "printed_less_recomputed_percent",
    "recomputed_bulk",
    "printed_bulk",
    "ancient_bulk",
    "modern_apparent_arcsec",
    "apparent_over_modern",
    "modern_distance_semidiameters",
    "distance_over_modern",
    "modern_diameter",
    "recomputed_over_modern",
    "printed_over_modern",
    "modern_bulk",
]
SUMMARY_FIELDS = ["quantity", "value", "unit", "basis"]


def read():
    with (HERE / "body-sizes-bodies.csv").open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def size(distance, arcseconds):
    """The diameter, in diameters of the Earth, that an apparent diameter subtends at a distance."""
    return float(distance) * math.sin(float(arcseconds) * SECOND / 2)


def distance_for(diameter, arcseconds):
    """The distance in semidiameters of the Earth at which a diameter subtends an apparent one."""
    return float(diameter) / math.sin(float(arcseconds) * SECOND / 2)


def apparent(radius, distance):
    """The apparent diameter in arcseconds of a radius at a distance."""
    return 2 * math.asin(radius / distance) / SECOND


def bulk(diameter):
    return float(diameter) ** 3


def minutes(arcseconds):
    """An apparent diameter as the minutes and seconds it holds."""
    whole, rest = divmod(Fraction(arcseconds), 60)
    parts = ([f"{whole}′"] if whole else []) + ([f"{shown(float(rest), 0)}″"] if rest else [])
    return " ".join(parts)


def digits(number):
    """A bulk or ratio to four figures."""
    return f"{number:.4g}"


def body_records(rows):
    lines = []
    for row in rows:
        angle = Fraction(row["diameter_arcseconds_exact"])
        distance = Fraction(row["distance_semidiameters_exact"])
        printed = Fraction(row["ratio_exact"])
        again = size(distance, angle)
        line = {
            "body": row["body"],
            "group": row["group"],
            "printed_page": row["printed_page"],
            "diameter": minutes(angle),
            "diameter_arcsec": shown(float(angle), 0),
            "distance_semidiameters": shown(float(distance), 0),
            "distance_in_distances_of_the_sun": shown(float(distance) / 1150, 3),
            "recomputed_diameter": shown(again, 5),
            "printed_ratio": row["ratio_exact"],
            "printed_diameter": shown(float(printed), 5),
            "printed_less_recomputed_percent": shown((float(printed) / again - 1) * 100, 1),
            "recomputed_bulk": digits(bulk(again)),
            "printed_bulk": digits(float(Fraction(row["bulk_exact"]))) if row["bulk_exact"] else "",
            "ancient_bulk": (
                digits(float(Fraction(row["ancient_bulk_exact"])))
                if row["ancient_bulk_exact"]
                else ""
            ),
        }
        if row["body"] in MODERN:
            radius, far = MODERN[row["body"]]
            seen = apparent(radius, far)
            line.update(
                modern_apparent_arcsec=shown(seen, 2),
                apparent_over_modern=shown(float(angle) / seen, 4),
                modern_distance_semidiameters=shown(far / EARTH, 2),
                distance_over_modern=shown(float(distance) / (far / EARTH), 5),
                modern_diameter=shown(radius / EARTH, 4),
                recomputed_over_modern=shown(again / (radius / EARTH), 4),
                printed_over_modern=shown(float(printed) / (radius / EARTH), 4),
                modern_bulk=digits(bulk(radius / EARTH)),
            )
        lines.append(line)
    return lines


def entry(quantity, value, unit, basis):
    return {"quantity": quantity, "value": value, "unit": unit, "basis": basis}


def summary_rows(rows, lines):
    by_body = {line["body"]: line for line in lines}
    chosen = {row["body"]: row for row in rows}
    others = [line for line in lines if line["body"] != "Jupiter"]
    worst = max(others, key=lambda line: abs(float(line["printed_less_recomputed_percent"])))
    jupiter, sun, moon = by_body["Jupiter"], by_body["Sun"], by_body["Moon"]
    agreed = distance_for(Fraction(chosen["Jupiter"]["ratio_exact"]), 165)
    planets = [by_body[name] for name in ("Mercury", "Venus", "Mars", "Jupiter", "Saturn")]
    held = Fraction(chosen["Sun"]["ratio_exact"]) / Fraction(chosen["Moon"]["ratio_exact"])
    rows_out = [
        entry(
            "bodies",
            len(lines),
            "count",
            "the Sun, the Moon, five planets, six orders of stars, the new star",
        ),
        entry(
            "largest printed less recomputed diameter apart from Jupiter",
            worst["printed_less_recomputed_percent"],
            "percent",
            worst["body"],
        ),
        entry(
            "Jupiter's printed less recomputed diameter",
            jupiter["printed_less_recomputed_percent"],
            "percent",
            "12 to 5 beside 2¾′ at 3,990 semidiameters",
        ),
        entry(
            "distance at which Jupiter's two diameters agree",
            shown(agreed, 0),
            "semidiameter of the Earth",
            "12 to 5 and 2¾′",
        ),
        entry(
            "that distance in distances of the Sun",
            shown(agreed / 1150, 3),
            "",
            "the Sun at 1,150 semidiameters",
        ),
        entry(
            "Jupiter's printed distance in distances of the Sun",
            jupiter["distance_in_distances_of_the_sun"],
            "",
            "3,990 over 1,150",
        ),
        entry(
            "modern mean distance of Jupiter in distances of the Sun",
            shown(MODERN["Jupiter"][1] / UNIT, 3),
            "",
            "",
        ),
        entry(
            "Mars in distances of the Sun",
            by_body["Mars"]["distance_in_distances_of_the_sun"],
            "",
            "",
        ),
        entry(
            "modern mean distance of Mars in distances of the Sun",
            shown(MODERN["Mars"][1] / UNIT, 3),
            "",
            "",
        ),
        entry(
            "Saturn in distances of the Sun",
            by_body["Saturn"]["distance_in_distances_of_the_sun"],
            "",
            "",
        ),
        entry(
            "modern mean distance of Saturn in distances of the Sun",
            shown(MODERN["Saturn"][1] / UNIT, 3),
            "",
            "",
        ),
        entry(
            "the Sun's distance",
            sun["distance_semidiameters"],
            "semidiameter of the Earth",
            "printed",
        ),
        entry(
            "modern distance of the Sun",
            sun["modern_distance_semidiameters"],
            "semidiameter of the Earth",
            "",
        ),
        entry(
            "modern over printed distance of the Sun",
            shown(1 / float(sun["distance_over_modern"]), 2),
            "",
            "",
        ),
        entry(
            "the Moon's distance",
            moon["distance_semidiameters"],
            "semidiameter of the Earth",
            "printed",
        ),
        entry(
            "modern mean distance of the Moon",
            moon["modern_distance_semidiameters"],
            "semidiameter of the Earth",
            "",
        ),
        entry(
            "the Moon's modern apparent diameter at 60 semidiameters",
            shown(apparent(MODERN["Moon"][0], 60 * EARTH), 1),
            "arcsecond",
            "",
        ),
        entry(
            "the Sun's diameter in diameters of the Moon",
            shown(float(held), 2),
            "",
            "from the two printed ratios",
        ),
        entry(
            "modern diameter of the Sun in diameters of the Moon",
            shown(MODERN["Sun"][0] / MODERN["Moon"][0], 1),
            "",
            "",
        ),
        entry(
            "least apparent diameter of a planet over the modern one",
            shown(min(float(line["apparent_over_modern"]) for line in planets), 2),
            "",
            "",
        ),
        entry(
            "greatest apparent diameter of a planet over the modern one",
            shown(max(float(line["apparent_over_modern"]) for line in planets), 2),
            "",
            "",
        ),
        entry(
            "least true diameter of a planet over the modern one",
            shown(min(float(line["printed_over_modern"]) for line in planets), 2),
            "",
            "printed ratios",
        ),
        entry(
            "greatest true diameter of a planet over the modern one",
            shown(max(float(line["printed_over_modern"]) for line in planets), 2),
            "",
            "printed ratios",
        ),
        entry(
            "the Sun's modern apparent diameter at its greatest distance",
            shown(apparent(MODERN["Sun"][0], UNIT * (1 + ECCENTRICITY)), 1),
            "arcsecond",
            "eccentricity 0.0169",
        ),
        entry(
            "the Sun's modern apparent diameter at its least distance",
            shown(apparent(MODERN["Sun"][0], UNIT * (1 - ECCENTRICITY)), 1),
            "arcsecond",
            "eccentricity 0.0169",
        ),
        entry(
            "the Sun's modern apparent diameter at its mean distance",
            shown(apparent(*MODERN["Sun"]), 1),
            "arcsecond",
            "",
        ),
    ]
    return rows_out


@functools.cache
def study():
    rows = read()
    lines = body_records(rows)
    return {"bodies": (BODY_FIELDS, lines), "summary": (SUMMARY_FIELDS, summary_rows(rows, lines))}


def write_tables(output):
    """Write every numerical output. Needs the standard library only."""
    tables = study()
    for name, (fields, rows) in tables.items():
        write_csv(output / f"body-sizes-{name}.csv", fields, rows)
    return tables


def plot(plt, output, tables):
    """Each body's apparent and true diameter, printed and modern."""
    ink, quiet, blue = "#263445", "#89939f", "#00699a"
    lines = [line for line in tables["bodies"][1] if line["body"] in MODERN]
    names = [line["body"] for line in lines]
    places = range(len(lines), 0, -1)
    fig, (left, right) = plt.subplots(1, 2, figsize=(12.8, 4.8), layout="constrained", sharey=True)
    panels = (
        (left, "diameter_arcsec", "modern_apparent_arcsec", "Apparent diameter (arcseconds)"),
        (right, "printed_diameter", "modern_diameter", "True diameter (diameters of the Earth)"),
    )
    for axis, his, modern, label in panels:
        for place, line in zip(places, lines, strict=True):
            pair = (float(line[his]), float(line[modern]))
            axis.plot(pair, (place, place), color=quiet, lw=1.2, zorder=1)
        axis.plot(
            [float(line[his]) for line in lines],
            places,
            "o",
            ms=8,
            mfc=blue,
            mec="white",
            mew=0.8,
            label="Tycho",
            zorder=3,
        )
        axis.plot(
            [float(line[modern]) for line in lines],
            places,
            "s",
            ms=7,
            mfc="white",
            mec=ink,
            mew=1.5,
            label="Modern",
            zorder=2,
        )
        axis.set_xscale("log")
        axis.set_xlabel(label)
        axis.spines[["top", "right"]].set_visible(False)
        axis.tick_params(colors=ink, labelsize=9)
        axis.grid(color="#e3e6ea", lw=0.6, axis="x", which="both")
    left.set_yticks(list(places))
    left.set_yticklabels(names)
    left.set_title("How large each body looks", loc="left", fontsize=11, color=ink)
    right.set_title("How large each body is", loc="left", fontsize=11, color=ink)
    left.legend(frameon=False, fontsize=9, loc="lower right")
    fig.savefig(output / "body-sizes.png", dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tables-only", action="store_true", help="skip the figure")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    tables = write_tables(args.output)
    summary = {row["quantity"]: row["value"] for row in tables["summary"][1]}
    others = summary["largest printed less recomputed diameter apart from Jupiter"]
    jupiter = summary["Jupiter's printed less recomputed diameter"]
    print(
        f"{summary['bodies']} bodies; printed diameters within {others}% of their inputs "
        f"apart from Jupiter ({jupiter}%)"
    )
    if args.tables_only:
        return
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plot(plt, args.output, tables)


if __name__ == "__main__":
    main()
