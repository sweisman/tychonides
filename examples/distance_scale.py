"""Recompute the solar and planetary distances of Tycho and Longomontanus.

    python examples/distance_scale.py --output docs/figures

Tycho takes the Sun's distance from Copernicus, tabulates it through the year,
and later adopts 1,150 semidiameters of the Earth. Longomontanus derives 1,288
from the Moon. Each then sets a planet's distance by multiplying the Sun's
distance by a proportion taken from the planet's theory. This script repeats
each step from the printed figures and sets the recomputed value beside the
printed one.

The figures come from distance-scale-inputs.csv, which
distance_scale_select.py builds from the catalog. The Mars worksheets, the
Jupiter and Saturn reductions, Riccioli's rows, and Longomontanus's Mars
theory come from the files of their own studies. The tables need NumPy. The
figure needs Matplotlib. The script runs offline.
"""

import argparse
import csv
from datetime import date
from fractions import Fraction
from pathlib import Path

import longomontanus_mars as lm
import mars_model as mm
import mars_parallax_1583 as early
import numpy as np
from planetary_parallax import AU_IN_EARTH_RADII
from sky_measurements import parallax as true_altitude_parallax

HERE = Path(__file__).parent
ARCSECONDS = 206264.80624709636
PAGE_ALTITUDES = {"279": range(0, 31), "280": range(30, 61), "281": range(60, 91)}
CHECK_FIELDS = ["author", "printed_page", "check", "printed", "recomputed", "difference", "unit"]
TABLE_FIELDS = [
    "degrees_from_apogee",
    "printed_parts",
    "recomputed_parts",
    "parts_difference",
    "printed_radii",
    "radii_from_printed_parts",
    "radii_difference_sixtieths",
]
PARALLAX_FIELDS = [
    "author",
    "column",
    "cells",
    "distance_radii",
    "greatest_difference_arcsec",
    "rms_difference_arcsec",
    "fitted_distance_radii",
]
PLANET_FIELDS = [
    "case",
    "author",
    "printed_page",
    "proportion",
    "solar_distance_used",
    "printed_radii",
    "recomputed_radii",
    "at_1142_radii",
    "at_1150_radii",
    "at_1288_radii",
    "parallax_at_printed_arcsec",
    "de441_proportion",
]
SOLAR_FIELDS = [
    "label",
    "reported_by",
    "printed_page",
    "least",
    "mean",
    "greatest",
    "parallax_arcsec",
]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def inputs():
    rows = read("distance-scale-inputs.csv")
    figures = {row["name"]: row for row in rows if row["group"] == "figure"}
    return rows, figures


def number(row):
    return float(Fraction(row["value_exact"]))


def horizontal(radii):
    """Horizontal parallax in arcseconds at a distance in semidiameters of the Earth."""
    return float(np.arcsin(1 / radii) * ARCSECONDS)


def at_altitude(degrees, radii):
    """Parallax in the circle of altitude, in arcseconds."""
    return float(np.arcsin(np.cos(np.deg2rad(degrees)) / radii) * ARCSECONDS)


def check(author, page, name, printed, recomputed, unit):
    return {
        "author": author,
        "printed_page": page,
        "check": name,
        "printed": f"{printed:.4f}".rstrip("0").rstrip("."),
        "recomputed": f"{recomputed:.4f}".rstrip("0").rstrip("."),
        "difference": f"{recomputed - printed:+.4f}".rstrip("0").rstrip("."),
        "unit": unit,
    }


def sun_table(rows, radius):
    """Tycho's table of the Sun's distance at every fifth degree from the apogee."""
    parts = [number(r) for r in rows if r["group"] == "tycho distance, parts"]
    radii = [number(r) for r in rows if r["group"] == "tycho distance, radii"]
    eccentricity = (parts[0] - 1e5) / 1e5
    lines = []
    for order, (part, printed) in enumerate(zip(parts, radii, strict=True)):
        turn = np.deg2rad(5 * order)
        computed = 1e5 * np.sqrt(1 + eccentricity**2 + 2 * eccentricity * np.cos(turn))
        scaled = part * radius / 1e5
        lines.append(
            {
                "degrees_from_apogee": 5 * order,
                "printed_parts": f"{part:.0f}",
                "recomputed_parts": f"{computed:.1f}",
                "parts_difference": f"{computed - part:+.1f}",
                "printed_radii": f"{printed:.4f}",
                "radii_from_printed_parts": f"{scaled:.4f}",
                "radii_difference_sixtieths": f"{60 * (scaled - printed):+.1f}",
            }
        )
    return lines, eccentricity, radii


def fitted(altitudes, printed, *, true_altitude):
    """Fit inverse distance by the small-angle rule, then refine for true altitude."""
    angles = np.deg2rad(altitudes)
    cosines = np.cos(angles)
    distance = float(ARCSECONDS * (cosines @ cosines) / (np.array(printed) @ cosines))
    if not true_altitude:
        return distance
    # Danica p. 276 gives the angle at Earth's center. Use the derivative
    # of atan2(cos h, d - sin h) with respect to d for each least-squares step.
    for _ in range(8):
        gaps = np.array(printed) - [true_altitude_parallax(h, distance) for h in altitudes]
        slope = -ARCSECONDS * cosines / (distance**2 - 2 * distance * np.sin(angles) + 1)
        step = (gaps @ slope) / (slope @ slope)
        distance += step
        if abs(step) < 1e-8:
            return distance
    raise ValueError("Danica solar distance fit did not converge")


def column_line(author, column, altitudes, printed, radii):
    true_altitude = author == "Longomontanus"
    model = true_altitude_parallax if true_altitude else at_altitude
    gaps = np.array(printed) - [model(h, radii) for h in altitudes]
    return {
        "author": author,
        "column": column,
        "cells": len(printed),
        "distance_radii": f"{radii:.2f}",
        "greatest_difference_arcsec": f"{np.max(np.abs(gaps)):.2f}",
        "rms_difference_arcsec": f"{np.sqrt(np.mean(gaps**2)):.2f}",
        "fitted_distance_radii": f"{fitted(altitudes, printed, true_altitude=true_altitude):.1f}",
    }


def parallax_tables(rows, radii, radius, mean):
    """Both authors' solar parallaxes beside the parallaxes of their stated distances."""
    lines, tycho = [], {}
    distances = {"maximum": radii[0], "mean": radius, "minimum": radii[-1]}
    for case, distance in distances.items():
        cells = [r for r in rows if r["group"] == "tycho parallax" and r["name"] == case]
        altitudes = [float(r["argument"]) for r in cells]
        tycho[case] = (altitudes, [number(r) for r in cells])
        lines.append(column_line("Tycho", f"p. 80, {case} distance", *tycho[case], distance))
    for page, span in PAGE_ALTITUDES.items():
        selected = [r for r in rows if r["name"] == page]
        printed = [r for r in selected if r["group"] == "longomontanus parallax"]
        heights = [int(r["argument"]) for r in printed]
        if heights != list(span):
            raise ValueError(f"Missing or duplicate solar altitude on p. {page}")
        cells = [number(r) for r in printed]
        lines.append(column_line("Longomontanus", f"p. {page}", heights, cells, mean))
        for row in selected:
            if row["group"] == "solar editorial variant":
                altitude = int(row["argument"])
                alternative = cells.copy()
                alternative[heights.index(altitude)] = number(row)
                label = f"p. {page} with editorial alternative at {altitude}°"
                lines.append(column_line("Longomontanus", label, heights, alternative, mean))
    return lines, tycho


def planet(case, author, page, proportion, used, printed, recomputed, modern=""):
    line = {
        "case": case,
        "author": author,
        "printed_page": page,
        "proportion": f"{proportion:.5f}",
        "solar_distance_used": f"{used:g}",
        "printed_radii": f"{printed:g}",
        "recomputed_radii": f"{recomputed:.2f}",
        "parallax_at_printed_arcsec": f"{horizontal(printed):.1f}",
        "de441_proportion": f"{modern:.5f}" if modern else "",
    }
    for scale in (1142, 1150, 1288):
        line[f"at_{scale}_radii"] = f"{proportion * scale:.1f}"
    return line


def worksheets(sky):
    """The two orbital triangles of the Mars worksheets of 1582 and 1583."""
    cells = {
        (r["case"], r["field"]): float(Fraction(r["value_exact"]))
        for r in read("mars-parallax-worksheet-inputs.csv")
    }
    sun, parts = cells["common", "sun_radii"], cells["common", "sun_parts"]
    lines = []
    for case, label, page, day, hours in (
        ("dec_orbit", "Mars, December 26, 1582", "X 203", date(1582, 12, 26), 20.5),
        ("jan_orbit", "Mars, January 17, 1583", "X 285-286", date(1583, 1, 17), 17.5),
    ):
        side = np.hypot(cells[case, "adjacent"], cells[case, "opposite"])
        modern = sky.planet(mm.jd_ut(day, hours))[1] / AU_IN_EARTH_RADII
        lines.append(
            planet(
                label,
                "Tycho's log",
                page,
                side / parts,
                sun,
                cells[case, "radii"],
                side / parts * sun,
                modern,
            )
        )
    return lines


def riccioli():
    """Riccioli's rows for Mars under Tycho's and Longomontanus's names."""
    found = {}
    for row in read("planet-size-comparison-cells.csv"):
        if row["body"] != "Mars" or not row["group"].startswith("Almagestum distance"):
            continue
        if "Tycho, by me" in row["author"] or row["author"].startswith("Longomontanus"):
            name = "Tycho" if "Tycho" in row["author"] else "Longomontanus"
            key = (name, row["group"].rsplit(" ", 1)[-1], row["configuration"], row["condition"])
            found[key] = float(Fraction(row["study_value"]))
    return found


def planets(figures, sky, mean_tycho, mean_danica):
    lines = worksheets(sky)
    for name in ("Mars", "Jupiter", "Saturn"):
        printed = number(figures[f"tycho {name}"])
        lines.append(
            planet(
                f"{name}, mean", "Tycho", 476, printed / mean_tycho, mean_tycho, printed, printed
            )
        )
    reduced = {row["key"]: float(Fraction(row["value"])) for row in read("parallax-inputs.csv")}
    june = reduced["jupiter_1593_mean_distance"] - reduced["jupiter_1593_distance_reduction"]
    for label, page, printed, recomputed in (
        ("Jupiter, June 29, 1593", "XII 280", reduced["jupiter_1593_distance"], june),
        ("Jupiter, September 1593", "XII 433", reduced["jupiter_1593_september_distance"], None),
        ("Saturn, March 1599", "XIII 169", reduced["saturn_1599_distance"], None),
    ):
        lines.append(
            planet(
                label,
                "Tycho's log",
                page,
                printed / mean_tycho,
                mean_tycho,
                printed,
                recomputed or printed,
            )
        )
    annual = number(figures["tycho annual orb after Copernicus"])
    apogee = number(figures["tycho Saturn apogee in solar radii"])
    lines.append(
        planet(
            "Saturn's apogee from the Sun",
            "Tycho, after Copernicus",
            424,
            apogee,
            annual,
            number(figures["tycho Saturn from the Sun"]),
            apogee * annual,
        )
    )
    lines.append(
        planet(
            "Saturn's apogee from the Earth",
            "Tycho, after Copernicus",
            424,
            apogee + 1,
            annual,
            number(figures["tycho Saturn from the Earth"]),
            (apogee + 1) * annual,
        )
    )
    theory = lm.theories()["as directed"]
    orb = lm.value("mean semidiameter of the annual orb") / 1e6
    rows = riccioli()
    for label, proportion, key in (
        ("Mars, mean", 1 / orb, ("Longomontanus", "Earth", "mean", "at the ☉'s greatest distance")),
        (
            "Mars, greatest from the Sun",
            theory.first(0.0)[1] / orb,
            ("Longomontanus", "Sun", "greatest", ""),
        ),
        (
            "Mars, least from the Sun",
            theory.first(180.0)[1] / orb,
            ("Longomontanus", "Sun", "least", ""),
        ),
    ):
        lines.append(
            planet(
                label,
                "Longomontanus, in Riccioli",
                "AN 686-687",
                proportion,
                mean_danica,
                rows[key],
                proportion * mean_danica,
            )
        )
    venus = number(figures["longomontanus Venus"])
    apart = float(Fraction(read("venus-1610-distances.csv")[0]["distance_arcmin"])) / 60
    least = number(figures["longomontanus least"])
    lines.append(
        planet(
            "Venus, December 12, 1610, if at greatest elongation",
            "Longomontanus",
            185,
            np.cos(np.deg2rad(apart)),
            least,
            venus,
            np.cos(np.deg2rad(apart)) * least,
        )
    )
    return lines, rows


def sums(rows, figures):
    """Riccioli's distances of Mars from the Earth as sums of his other rows."""
    lines = []
    for name, far, near in (
        ("Tycho", "tycho greatest", "tycho least"),
        ("Longomontanus", "longomontanus greatest", "longomontanus least"),
    ):
        outer, inner = rows[name, "Sun", "greatest", ""], rows[name, "Sun", "least", ""]
        for label, solar in (
            ("at the ☉'s greatest distance", number(figures[far])),
            ("At the ☉'s least distance from the Earth", number(figures[near])),
        ):
            for state, value in (("greatest", outer + solar), ("least", inner - solar)):
                lines.append(
                    check(
                        f"{name}, in Riccioli",
                        "AN 686",
                        f"Mars from the Earth, {state}, Sun at {solar:g}",
                        rows[name, "Earth", state, label],
                        value,
                        "Earth radii",
                    )
                )
    return lines


def checks(figures, eccentricity, radii, tycho):
    def value(name):
        return number(figures[name])

    def page(name):
        return figures[name]["printed_page"]

    radius, adopted = value("tycho eccentric radius after Copernicus"), value("tycho adopted mean")
    lines = [
        check(
            "Tycho",
            98,
            "apogee less perigee in the table",
            value("tycho apogee less perigee"),
            radii[0] - radii[-1],
            "Earth radii",
        ),
        check(
            "Tycho",
            98,
            "center of the eccentric from the Earth",
            value("tycho center of the eccentric"),
            eccentricity * radius,
            "Earth radii",
        ),
        check(
            "Tycho",
            414,
            "horizontal parallax at 1,142",
            value("tycho solar parallax"),
            horizontal(radius),
            "arcseconds",
        ),
        check(
            "Tycho",
            414,
            "horizontal parallax at 1,150",
            value("tycho solar parallax"),
            horizontal(adopted),
            "arcseconds",
        ),
        check(
            "Tycho",
            414,
            "Saturn's parallax at 10,550",
            value("tycho Saturn parallax"),
            horizontal(value("tycho Saturn")),
            "arcseconds",
        ),
        check(
            "Tycho",
            423,
            "greatest distance against the table",
            value("tycho greatest distance, chapter 1"),
            radii[0],
            "Earth radii",
        ),
        check(
            "Tycho",
            472,
            "Offusius's 576 diameters doubled",
            value("tycho doubles Offusius"),
            2 * value("tycho reports Offusius, diameters"),
            "Earth radii",
        ),
        check(
            "Tycho",
            472,
            "midway between his Ptolemy and his Copernicus",
            adopted,
            (value("tycho reports Ptolemy") + value("tycho reports Copernicus")) / 2,
            "Earth radii",
        ),
        check(
            "Tycho",
            474,
            "greatest distance from 1,150",
            value("tycho greatest"),
            adopted * (1 + eccentricity),
            "Earth radii",
        ),
        check(
            "Tycho",
            474,
            "least distance from 1,150",
            value("tycho least"),
            adopted * (1 - eccentricity),
            "Earth radii",
        ),
    ]
    moon, turn = (
        value("longomontanus Moon"),
        np.deg2rad(value("longomontanus greatest digression") / 3600),
    )
    mean, root = value("longomontanus adopted mean"), value("longomontanus root")
    step = value("longomontanus mean to extreme")
    semi = np.deg2rad(value("longomontanus shadow, solar semidiameter") / 3600)
    body = mean * np.tan(semi)
    apex = mean * body / (body - 1)
    cone = apex - mean
    edge = (cone - moon) / cone
    seen = np.rad2deg(np.arctan2(edge, moon)) * 3600
    high = value("longomontanus reduction, altitude") / 3600
    printed = value("longomontanus reduction, parallax")
    low = value("longomontanus Venus altitude") / 3600
    lines += [
        check(
            "Longomontanus",
            241,
            "Moon's distance over the tangent of 2° 30′",
            value("longomontanus first result"),
            moon / np.tan(turn),
            "Earth radii",
        ),
        check(
            "Longomontanus",
            241,
            "root of his square",
            root,
            np.sqrt(value("longomontanus square")),
            "Earth radii",
        ),
        check(
            "Longomontanus",
            241,
            "seven circumferences of the Moon's distance as diameter",
            root,
            7 * np.pi * moon,
            "Earth radii",
        ),
        check(
            "Longomontanus",
            241,
            "root and the Moon's distance together",
            mean,
            root + moon,
            "Earth radii",
        ),
        check(
            "Longomontanus",
            297,
            "greatest distance",
            value("longomontanus greatest"),
            mean + step,
            "Earth radii",
        ),
        check(
            "Longomontanus",
            297,
            "least distance",
            value("longomontanus least"),
            mean - step,
            "Earth radii",
        ),
        check(
            "Longomontanus",
            276,
            "parallax at the least distance less the mean",
            6,
            horizontal(mean - step) - horizontal(mean),
            "arcseconds",
        ),
        check(
            "Longomontanus",
            295,
            "true semidiameter of the Sun",
            value("longomontanus shadow, solar radius"),
            body,
            "Earth radii",
        ),
        check(
            "Longomontanus",
            295,
            "Sun to the apex of the shadow",
            value("longomontanus shadow, Sun to apex"),
            apex,
            "Earth radii",
        ),
        check(
            "Longomontanus",
            295,
            "length of the shadow",
            value("longomontanus shadow, cone"),
            cone,
            "Earth radii",
        ),
        check(
            "Longomontanus",
            295,
            "radius of the shadow at the Moon",
            value("longomontanus shadow, radius at the Moon"),
            edge * 3600,
            "sixtieths of a sixtieth of an Earth radius",
        ),
        check(
            "Longomontanus",
            295,
            "shadow as seen from the Earth",
            value("longomontanus shadow, computed"),
            seen,
            "arcseconds",
        ),
        check(
            "Longomontanus",
            295,
            "computed shadow less the observed",
            264,
            value("longomontanus shadow, computed") - value("longomontanus shadow, observed"),
            "arcseconds",
        ),
        check(
            "Longomontanus",
            159,
            "Sun's distance in the argument on the fixed stars",
            value("longomontanus uses Tycho's mean"),
            adopted,
            "Earth radii",
        ),
        check(
            "Longomontanus",
            183,
            "parallax at 35° 22½′ and his own 1,288",
            printed,
            at_altitude(high, mean),
            "arcseconds",
        ),
        check(
            "Longomontanus",
            183,
            "parallax at 35° 22½′ and Tycho's 1,150",
            printed,
            at_altitude(high, adopted),
            "arcseconds",
        ),
        check(
            "Longomontanus",
            183,
            "parallax at 35° 22½′ and Tycho's 1,142",
            printed,
            at_altitude(high, radius),
            "arcseconds",
        ),
    ]
    for case, (altitudes, cells) in tycho.items():
        lines.append(
            check(
                "Longomontanus",
                183,
                f"parallax at 35° 22½′ in Tycho's table, {case} distance",
                printed,
                float(np.interp(high, altitudes, cells)),
                "arcseconds",
            )
        )
    lines.append(
        check(
            "Longomontanus",
            page("longomontanus Venus parallax"),
            "Venus's parallax at 15½° and 850",
            value("longomontanus Venus parallax"),
            at_altitude(low, value("longomontanus Venus")),
            "arcseconds",
        )
    )
    return lines


def solar(figures, radii, radius):
    def value(name):
        return number(figures[name])

    def row(label, reporter, page, least, mean, greatest):
        return {
            "label": label,
            "reported_by": reporter,
            "printed_page": page,
            "least": f"{least:.1f}" if least else "",
            "mean": f"{mean:.1f}",
            "greatest": f"{greatest:.1f}" if greatest else "",
            "parallax_arcsec": f"{horizontal(mean):.1f}",
        }

    return [
        row("Ptolemy", "Tycho", 472, None, value("tycho reports Ptolemy"), None),
        row("Copernicus", "Tycho", 472, None, value("tycho reports Copernicus"), None),
        row("Offusius", "Tycho", 472, None, value("tycho doubles Offusius"), None),
        row("Tycho, table of chapter 1", "Tycho", 98, radii[-1], radius, radii[0]),
        row(
            "Tycho, adopted",
            "Tycho",
            474,
            value("tycho least"),
            value("tycho adopted mean"),
            value("tycho greatest"),
        ),
        row(
            "Longomontanus, from the Moon",
            "Longomontanus",
            241,
            None,
            value("longomontanus first result"),
            None,
        ),
        row(
            "Longomontanus, adopted",
            "Longomontanus",
            297,
            value("longomontanus least"),
            value("longomontanus adopted mean"),
            value("longomontanus greatest"),
        ),
    ]


def study():
    rows, figures = inputs()
    radius = number(figures["tycho eccentric radius after Copernicus"])
    mean_tycho = number(figures["tycho adopted mean"])
    mean_danica = number(figures["longomontanus adopted mean"])
    table, eccentricity, radii = sun_table(rows, radius)
    columns, tycho = parallax_tables(rows, radii, radius, mean_danica)
    bodies, reported = planets(figures, early.Sky(), mean_tycho, mean_danica)
    return {
        "checks": (
            CHECK_FIELDS,
            checks(figures, eccentricity, radii, tycho) + sums(reported, figures),
        ),
        "sun-table": (TABLE_FIELDS, table),
        "parallax-tables": (PARALLAX_FIELDS, columns),
        "planets": (PLANET_FIELDS, bodies),
        "solar": (SOLAR_FIELDS, solar(figures, radii, radius)),
    }


def write_tables(output):
    tables = study()
    output.mkdir(parents=True, exist_ok=True)
    for name, (fields, lines) in tables.items():
        with (output / f"distance-scale-{name}.csv").open(
            "w", encoding="utf-8", newline=""
        ) as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(lines)
    return tables


def plot(plt, output, tables):
    """The Sun's distance by author, with its least and greatest where the author gives them."""
    ink, quiet, blue = "#263445", "#89939f", "#00699a"
    lines = tables["solar"][1]
    places = range(len(lines), 0, -1)
    fig, axis = plt.subplots(figsize=(8.6, 3.9), layout="constrained")
    for place, line in zip(places, lines, strict=True):
        if line["least"]:
            span = (float(line["least"]), float(line["greatest"]))
            axis.plot(span, (place, place), color=quiet, lw=3, solid_capstyle="butt", zorder=1)
        own = line["label"].startswith(line["reported_by"])
        axis.plot(
            float(line["mean"]),
            place,
            "o",
            ms=8,
            mfc=blue if own else "white",
            mec="white" if own else ink,
            mew=0.8 if own else 1.5,
            zorder=3,
        )
        axis.annotate(
            f"{float(line['mean']):,.0f}",
            (float(line["mean"]), place),
            xytext=(0, 9),
            textcoords="offset points",
            ha="center",
            fontsize=8.5,
            color=ink,
        )
    axis.set_yticks(list(places))
    axis.set_yticklabels(
        [
            line["label"]
            if line["label"].startswith(line["reported_by"])
            else f"{line['label']}, as {line['reported_by']} reports"
            for line in lines
        ]
    )
    axis.set_ylim(0.4, len(lines) + 0.8)
    axis.set_xlabel("Distance of the Sun (semidiameters of the Earth)")
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.tick_params(colors=ink, labelsize=9)
    axis.tick_params(axis="y", length=0)
    axis.grid(color="#e3e6ea", lw=0.6, axis="x")
    fig.savefig(output / "distance-scale.png", dpi=180)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, default=Path("docs/figures"))
    parser.add_argument("--figure", action="store_true", help="also draw the figure")
    arguments = parser.parse_args()
    tables = write_tables(arguments.output)
    if arguments.figure:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        plot(plt, arguments.output, tables)
    for name in ("checks", "parallax-tables", "planets"):
        fields, lines = tables[name]
        print(f"\n{name}")
        for line in lines:
            print("  " + " | ".join(str(line[field]) for field in fields))
    worst = max(tables["sun-table"][1], key=lambda line: abs(float(line["parts_difference"])))
    print(
        f"\nsun-table: greatest difference {worst['parts_difference']} parts at {worst['degrees_from_apogee']}°"
    )


if __name__ == "__main__":
    main()
