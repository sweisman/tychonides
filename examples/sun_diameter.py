"""Test the Sun's apparent diameter in Riccioli's record against the Sun's distance.

The printed values come from sun-diameter-inputs.csv beside this script, which
sun_diameter_select.py builds from the catalog.

    python examples/sun_diameter.py --output docs/figures

The script does three things.

1. For every author in Riccioli's two tables it turns the Sun's diameters at
   apogee and at perigee into the eccentricity of the Sun's distance that
   they imply, and sets it beside the modern eccentricity.
2. It recomputes the three diameters that Riccioli and Grimaldi measured in
   1654 and 1656 from the widths and distances they recorded, and sets the
   printed and the recomputed diameters beside the modern Sun of each day.
3. It compares how much larger the Sun was in winter than in summer, as
   measured, with the modern Sun on the same days and with an eccentric
   circle that has the whole eccentricity of the Sun's motion or half of it.

The modern Sun's distance follows Meeus, Astronomical Algorithms, chapter 25.
The dates are read in the Gregorian calendar, which Bologna used.
"""

import argparse
import csv
import math
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path

from refraction_tables import ARCSECONDS
from semidiameters import SUN_SEMIDIAMETER, earth_eccentricity, write_csv

HERE = Path(__file__).parent
YEAR = 1655  # Year for the modern eccentricity set beside the tables.
BOLOGNA_EAST_LONGITUDE = 11.35  # Degrees.
SUMMER = "1654-06-21"
SET_APART = (  # Rows that Riccioli prints under the head "grossly false".
    "Io. Baptista Cyssatus",
    "Scheinerus in Rosa Vrsina",
    "P. Michael Staudacher S. I.",
)
NAMES = {  # Printed row and the name the study gives it. The two rows that open with a dash
    # continue the row of Reinhold and Magini, which they follow in the printed table.
    "Aristarchus, Archimedes Sosigenes": "Aristarchus, Archimedes, Sosigenes",
    "Ptolemæus, & Alfraganus": "Ptolemy and al-Farghānī",
    "Albatenius, & Maurolycus": "al-Battānī and Maurolico",
    "Alphonsini, ac ferè Tebith": "The Alphonsines, and Thābit nearly",
    "Purbachius, Regiomontanus, & Clauius": "Peurbach, Regiomontanus, Clavius",
    "Copernicus": "Copernicus",
    "Reinholdus olimq; Maginus, in Excentricitate — minima": "Reinhold, least eccentricity",
    "— media": "Reinhold, mean eccentricity",
    "— maxima": "Reinhold, greatest eccentricity",
    "Michaël Mæstlinus": "Mästlin",
    "Daniel Santbechius": "Santbech",
    "Tycho, Mulerius, Blancanus": "Tycho, Mulerius, Biancani",
    "Longomontanus": "Longomontanus",
    "Keplerus, & Herigonius": "Kepler and Hérigone",
    "Magin. in suppl. Ephem.": "Magini, supplement to the Ephemerides",
    "Lansbergius": "Lansbergen",
    "Athanasius Kircherus": "Kircher",
    "Bullialdus": "Boulliau",
    "Gassendus, & P. Furnerius S. I.": "Gassendi and Furnerius",
    "D. Vincentius Mutus": "Mut",
    "Gottefridus Vuendelinus": "Wendelin",
    "Michael Florentius Langrenus": "Van Langren",
    "Nos alias": "Riccioli, earlier",
    "Nunc certissimè": "Riccioli, now",
    "Io. Dominicus Cassinus": "Cassini",
    "Io. Baptista Cyssatus": "Cysat",
    "Scheinerus in Rosa Vrsina": "Scheiner, Rosa Ursina",
    "P. Michael Staudacher S. I.": "Staudacher",
    "D. Io. Dom. Cassino": "Cassini, on the gnomon",
    "Nobis": "Riccioli, on the gnomon",
}
AUTHOR_FIELDS = [
    "name",
    "printed_row",
    "table",
    "set_apart",
    "apogee_arcsec",
    "mean_arcsec",
    "perigee_arcsec",
    "perigee_to_apogee",
    "eccentricity",
    "mean_minus_modern_arcsec",
]
MEASURED_FIELDS = [
    "date",
    "aperture",
    "bright_base",
    "distance",
    "printed_arcsec",
    "recomputed_arcsec",
    "printed_minus_recomputed_arcsec",
    "sun_distance_au",
    "modern_arcsec",
    "printed_minus_modern_arcsec",
    "recomputed_minus_modern_arcsec",
    "julian_calendar_shift_arcsec",
]
SWING_FIELDS = ["basis", "winter_date", "summer_date", "eccentricity", "winter_to_summer"]


def read():
    with (HERE / "sun-diameter-inputs.csv").open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def load():
    """Printed values by group, row, and panel."""
    groups = {}
    for row in read():
        value = float(Fraction(row["value_exact"]))
        groups.setdefault(row["group"], {}).setdefault(row["row"], {})[row["panel"]] = value
    return groups


def eccentricity(apogee, perigee):
    """Eccentricity of the distance that two apparent sizes at the apsides imply."""
    return (perigee - apogee) / (perigee + apogee)


def pinhole(aperture, base, distance):
    """Diameter in arcseconds of a disc whose image through an aperture has the given width."""
    return 2 * math.atan((base - aperture) / 2 / distance) * ARCSECONDS


def circle_distance(offset, anomaly):
    """Distance of a point of a unit circle from an eye set off its centre.

    The anomaly is the angle at the eye from the nearest point of the circle, in degrees.
    """
    angle = math.radians(anomaly)
    return math.sqrt(1 - (offset * math.sin(angle)) ** 2) - offset * math.cos(angle)


def julian_date(day, east_longitude):
    """Julian date of local mean noon on a Gregorian date."""
    return day.toordinal() + 1721425 - east_longitude / 360


def sun_distance(julian):
    """Distance of the Sun in astronomical units, and its true anomaly in degrees."""
    centuries = (julian - 2451545.0) / 36525
    mean = math.radians(357.52911 + 35999.05029 * centuries - 0.0001537 * centuries**2)
    eccentric = earth_eccentricity(2000 + 100 * centuries)
    centre = (
        (1.914602 - 0.004817 * centuries - 0.000014 * centuries**2) * math.sin(mean)
        + (0.019993 - 0.000101 * centuries) * math.sin(2 * mean)
        + 0.000289 * math.sin(3 * mean)
    )
    true = mean + math.radians(centre)
    distance = 1.000001018 * (1 - eccentric**2) / (1 + eccentric * math.cos(true))
    return distance, math.degrees(true) % 360


def modern_diameter(day):
    """The modern Sun's diameter in arcseconds, its distance, and its anomaly at noon in Bologna."""
    distance, anomaly = sun_distance(julian_date(day, BOLOGNA_EAST_LONGITUDE))
    return 2 * SUN_SEMIDIAMETER / distance, distance, anomaly


def authors(groups):
    """One row for each printed row of the two tables, by increasing eccentricity."""
    rows = []
    for table in ("authorities", "gnomon"):
        for printed, sizes in groups[table].items():
            apogee, mean, perigee = (sizes.get(key) for key in ("apogee", "mean", "perigee"))
            both = apogee is not None and perigee is not None
            rows.append(
                {
                    "name": NAMES[printed],
                    "printed_row": printed,
                    "table": table,
                    "set_apart": "grossly false" if printed in SET_APART else "",
                    "apogee_arcsec": "" if apogee is None else f"{apogee:.0f}",
                    "mean_arcsec": "" if mean is None else f"{mean:.0f}",
                    "perigee_arcsec": "" if perigee is None else f"{perigee:.0f}",
                    "perigee_to_apogee": f"{perigee / apogee:.4f}" if both else "",
                    "eccentricity": f"{eccentricity(apogee, perigee):.4f}" if both else "",
                    "mean_minus_modern_arcsec": (
                        "" if mean is None else f"{mean - 2 * SUN_SEMIDIAMETER:.0f}"
                    ),
                }
            )
    rows.sort(key=lambda row: (row["eccentricity"] == "", row["eccentricity"], row["name"]))
    return rows


def study():
    """Rows of the three output tables."""
    groups = load()
    measured, printed, recomputed, modern, anomalies = [], {}, {}, {}, {}
    for when, parts in sorted(groups["pinhole"].items()):
        day = date.fromisoformat(when)
        printed[when] = parts["diameter"]
        recomputed[when] = pinhole(parts["aperture"], parts["bright base"], parts["distance"])
        modern[when], distance, anomalies[when] = modern_diameter(day)
        shifted, *_ = modern_diameter(day + timedelta(days=10))
        measured.append(
            {
                "date": when,
                "aperture": f"{parts['aperture']:.0f}",
                "bright_base": f"{parts['bright base']:.0f}",
                "distance": f"{parts['distance']:.0f}",
                "printed_arcsec": f"{printed[when]:.0f}",
                "recomputed_arcsec": f"{recomputed[when]:.1f}",
                "printed_minus_recomputed_arcsec": f"{printed[when] - recomputed[when]:.1f}",
                "sun_distance_au": f"{distance:.5f}",
                "modern_arcsec": f"{modern[when]:.1f}",
                "printed_minus_modern_arcsec": f"{printed[when] - modern[when]:.1f}",
                "recomputed_minus_modern_arcsec": f"{recomputed[when] - modern[when]:.1f}",
                "julian_calendar_shift_arcsec": f"{shifted - modern[when]:.1f}",
            }
        )

    whole = groups["eccentricity"]["whole"]["parts of 100,000"] / 100000
    half = groups["eccentricity"]["half"]["parts of 100,000"] / 100000
    swing = []
    for winter in sorted(set(printed) - {SUMMER}):
        cases = [
            ("Measured, as printed", "", printed[winter] / printed[SUMMER]),
            ("Measured, recomputed", "", recomputed[winter] / recomputed[SUMMER]),
            ("Modern Sun on the same days", "", modern[winter] / modern[SUMMER]),
        ]
        cases += [
            (
                name,
                f"{offset:.4f}",
                circle_distance(offset, anomalies[SUMMER])
                / circle_distance(offset, anomalies[winter]),
            )
            for name, offset in (
                ("Eccentric circle, Riccioli's whole eccentricity", whole),
                ("Eccentric circle, half of it", half),
            )
        ]
        swing += [
            {
                "basis": basis,
                "winter_date": winter,
                "summer_date": SUMMER,
                "eccentricity": offset,
                "winter_to_summer": f"{ratio:.4f}",
            }
            for basis, offset, ratio in cases
        ]
    return authors(groups), measured, swing


def write_tables(output):
    """Write every numerical output."""
    rows, measured, swing = study()
    write_csv(output / "sun-diameter-authors.csv", AUTHOR_FIELDS, rows)
    write_csv(output / "sun-diameter-measured.csv", MEASURED_FIELDS, measured)
    write_csv(output / "sun-diameter-swing.csv", SWING_FIELDS, swing)
    return rows, measured, swing


def plot(plt, output):
    """The eccentricity that each author's printed sizes imply, beside the modern one."""
    rows = [row for row in authors(load()) if row["eccentricity"] and not row["set_apart"]]
    modern = earth_eccentricity(YEAR)
    fig, ax = plt.subplots(figsize=(8.6, 7.6), layout="constrained")
    ax.axvline(modern, color="#00699a", lw=2, zorder=1)
    ax.axvline(2 * modern, color="#7c8794", lw=1.2, ls=(0, (5, 3)), zorder=1)
    for position, row in enumerate(rows):
        gnomon = row["table"] == "gnomon"
        ax.plot(
            float(row["eccentricity"]),
            position,
            "o",
            ms=7,
            color="#c8553d",
            markerfacecolor="white" if gnomon else "#c8553d",
            markeredgewidth=1.4,
            zorder=3,
        )
    ax.set_yticks(range(len(rows)), [row["name"] for row in rows], fontsize=9.5, color="#263445")
    ax.set_ylim(-0.8, len(rows) + 0.9)
    ax.set_xlim(-0.002, 0.05)
    top = len(rows) + 0.2
    ax.text(modern - 0.0006, top, "Modern", color="#00699a", ha="right", va="center", fontsize=10)
    ax.text(
        2 * modern + 0.0006,
        top,
        "Twice the modern",
        color="#263445",
        ha="left",
        va="center",
        fontsize=10,
    )
    ax.plot([], [], "o", ms=7, color="#c8553d", label="Table of authors")
    ax.plot(
        [],
        [],
        "o",
        ms=7,
        color="#c8553d",
        markerfacecolor="white",
        markeredgewidth=1.4,
        label="Gnomon of Bologna",
    )
    ax.legend(loc="lower right", frameon=False, fontsize=9.5)
    ax.set_xlabel("Eccentricity of the Sun's distance implied by its sizes at apogee and perigee")
    ax.set_title("The Sun's sizes by author in Riccioli's tables", loc="left")
    ax.grid(axis="y", color="#e3e7ec", lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    fig.savefig(output / "sun-diameter.png", dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tables-only", action="store_true", help="skip the figure")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    rows, measured, _swing = write_tables(args.output)
    gaps = ", ".join(f"{row['printed_minus_modern_arcsec']}″" for row in measured)
    print(f"{len(rows)} rows of the tables; measured less modern diameter: {gaps}")
    if args.tables_only:
        return
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 11, "axes.titleweight": "bold", "axes.labelcolor": "#263445"})
    plot(plt, args.output)


if __name__ == "__main__":
    main()
