"""Test printed sizes of the Sun and of the Earth's shadow against geometry.

The printed values come from semidiameters-inputs.csv beside this script, which
semidiameters_select.py builds from the catalog, and Tycho's solar eccentricity
and parallax from solar-theory-inputs.csv. Tycho's tables come first. The
tables of Longomontanus and Riccioli are held to the same tests.

    python examples/semidiameters.py --output docs/figures

The script does five things.

1. It sets the printed table of semidiameters out by anomaly, with the ratio of
   the shadow to the full Moon.
2. It compares the swing of the Sun's printed size through the year with the
   swing an eccentric circle of Tycho's eccentricity gives, with the appendix
   of the same book, and with the modern Sun.
3. It compares the printed shadow with the cone the Earth casts. Seen from the
   Earth, the radius of the shadow at the Moon is the Moon's parallax plus the
   Sun's parallax less the Sun's semidiameter. The same relation turns a
   shadow, a lunar parallax, and a solar semidiameter into a solar parallax.
4. It sets the shadow that Longomontanus computes from the cone beside the
   shadow of his table, and the shadow he gives for five authorities beside
   the modern one.
5. It compares the columns of Longomontanus's table with Tycho's, row by row.

No observation or ephemeris enters. The tables need NumPy.
"""

import argparse
import csv
from fractions import Fraction
from pathlib import Path

import numpy as np
from refraction_tables import ARCSECONDS, MODERN_SOLAR_PARALLAX
from solar_theory import inputs, number

HERE = Path(__file__).parent
YEAR = 1590
SUN_SEMIDIAMETER = 959.63  # Arcseconds at the Sun's mean distance.
MOON_PARALLAX = 3422.6  # Mean equatorial horizontal parallax of the Moon, in arcseconds.
MOON_DISTANCE = 384400 / 6378.14  # Mean distance of the Moon in equatorial radii of the Earth.
ENLARGEMENT = 1 / 50  # Chauvenet's allowance for the Earth's atmosphere.
DISPOSITIONS = {"most remote": 0, "mean": 90, "nearest": 180}  # Anomaly of the Moon in degrees.
AUTHORITIES = ["Ptolemy", "the Alphonsines", "Copernicus", "Reinhold", "Tycho"]  # As printed.
COPERNICUS = {  # De revolutionibus (Nuremberg, 1543), Book IV, chapters 21 to 23, leaves 122v-123v.
    "moon most remote": 65 + 1 / 2,  # Radii of the Earth, at new and full Moon.
    "moon nearest": 55 + 8 / 60,
    "moon at 62 radii": 62,  # The distance of his demonstration in chapter 23.
    "sun": (31 * 60 + 48) / 2,  # Semidiameter at apogee, in arcseconds.
    "sun parallax": 2 * 60 + 55,  # At apogee.
    "shadow ratio": 403 / 150,  # Diameter of the shadow to the diameter of the Moon.
    "shadow most remote": (80 * 60 + 36) / 2,  # Semidiameters with the Sun at apogee.
    "shadow nearest": (95 * 60 + 44) / 2,
    "shadow at 62 radii": 42 * 60 + 32,
}
TABLE_FIELDS = [
    "anomaly_degrees",
    "sun_arcsec",
    "full_moon_arcsec",
    "shadow_arcsec",
    "shadow_variation_arcsec",
    "shadow_to_full_moon",
]
SUN_FIELDS = ["basis", "apogee_arcsec", "perigee_arcsec", "perigee_to_apogee", "eccentricity"]
MOON_FIELDS = ["model", "disposition", "distance_radii", "horizontal_parallax_arcsec"]
SHADOW_FIELDS = [
    "case",
    "moon_parallax_arcsec",
    "sun_semidiameter_arcsec",
    "sun_parallax_arcsec",
    "shadow_arcsec",
    "cone_arcsec",
    "shadow_minus_cone_arcsec",
    "implied_sun_parallax_arcsec",
]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def horizontal(distance):
    """Horizontal parallax in arcseconds at a distance in radii of the Earth."""
    return float(np.arcsin(1 / distance) * ARCSECONDS)


def cone(moon_parallax, sun_parallax, sun_semidiameter):
    """Radius of the Earth's shadow at the Moon as seen from the Earth, in arcseconds."""
    return moon_parallax + sun_parallax - sun_semidiameter


def implied_parallax(shadow, moon_parallax, sun_semidiameter):
    """The solar parallax for which the cone has a given radius at the Moon."""
    return shadow + sun_semidiameter - moon_parallax


def swell(eccentricity):
    """Ratio of the Sun's size at perigee to its size at apogee for an eccentricity of distance."""
    return (1 + eccentricity) / (1 - eccentricity)


def earth_eccentricity(year):
    """Eccentricity of the Earth's orbit (Meeus, Astronomical Algorithms, chapter 25)."""
    centuries = (year - 2000) / 100
    return 0.016708634 - 0.000042037 * centuries - 0.0000001267 * centuries**2


def load():
    """Printed values by group, row, and panel. A row of a table is its anomaly in degrees."""
    groups = {}
    for row in read("semidiameters-inputs.csv"):
        value = float(Fraction(row["value_exact"])) if row["value_exact"] else None
        key = int(row["row"]) if row["row"].isdigit() else row["row"]
        groups.setdefault(row["group"], {}).setdefault(key, {})[row["panel"]] = value
    return groups


def compare(first, second):
    """How many rows two columns share with a value, how many agree, and the largest gap."""
    gaps = [
        abs(first[row] - second[row])
        for row in first
        if first[row] is not None and second.get(row) is not None
    ]
    return {
        "compared": len(gaps),
        "equal": sum(gap == 0 for gap in gaps),
        "largest": max(gaps, default=0.0),
    }


def study():
    """Rows of the seven output tables."""
    groups = load()
    table = groups["table of semidiameters"]
    danish = groups["Longomontanus, table of semidiameters"]
    bolognese = groups["Riccioli, table of semidiameters"]
    distances = {
        (model, disposition): value
        for disposition, models in groups["distance of the Moon"].items()
        for model, value in models.items()
    }
    appendix = {item: panels["Sun"] for item, panels in groups["appendix"].items()}
    _, items = inputs()
    eccentricity = number(items["adopted eccentricity"]) / 100000
    tycho_parallax = number(items["horizontal parallax of the Sun"])

    printed = []
    for anomaly, row in sorted(table.items()):
        shadow = row["shadow"]
        printed.append(
            {
                "anomaly_degrees": anomaly,
                "sun_arcsec": f"{row['Sun']:.0f}",
                "full_moon_arcsec": f"{row['full Moon']:.0f}",
                "shadow_arcsec": "" if shadow is None else f"{shadow:.0f}",
                "shadow_variation_arcsec": f"{row['shadow variation']:.0f}",
                "shadow_to_full_moon": "" if shadow is None else f"{shadow / row['full Moon']:.4f}",
            }
        )

    apogee, perigee = table[0]["Sun"], table[180]["Sun"]
    stated = appendix["diameter of the Sun at perigee"] / 2
    least = stated - appendix["variation of the diameter of the Sun"] / 2
    modern = earth_eccentricity(YEAR)
    sun = [
        (
            "Tycho's table of semidiameters",
            apogee,
            perigee,
            (perigee - apogee) / (perigee + apogee),
        ),
        (
            "Eccentric circle with his eccentricity",
            apogee,
            apogee * swell(eccentricity),
            eccentricity,
        ),
        ("Appendix of the Progymnasmata", least, stated, (stated - least) / (stated + least)),
        *(
            (
                name,
                rows[0]["Sun"],
                rows[180]["Sun"],
                (rows[180]["Sun"] - rows[0]["Sun"]) / (rows[180]["Sun"] + rows[0]["Sun"]),
            )
            for name, rows in (
                ("Longomontanus's table of semidiameters", danish),
                ("Riccioli's table of semidiameters", bolognese),
            )
        ),
        (
            f"Modern Sun in {YEAR}",
            SUN_SEMIDIAMETER / (1 + modern),
            SUN_SEMIDIAMETER / (1 - modern),
            modern,
        ),
    ]
    sun = [
        {
            "basis": basis,
            "apogee_arcsec": f"{far:.1f}",
            "perigee_arcsec": f"{near:.1f}",
            "perigee_to_apogee": f"{near / far:.4f}",
            "eccentricity": f"{swing:.5f}",
        }
        for basis, far, near, swing in sun
    ]

    moon = [
        {
            "model": model,
            "disposition": disposition,
            "distance_radii": f"{distances[model, disposition]:.4f}",
            "horizontal_parallax_arcsec": f"{horizontal(distances[model, disposition]):.1f}",
        }
        for model in ("Tycho", "Copernicus")
        for disposition in DISPOSITIONS
    ]
    moon.append(
        {
            "model": "Modern",
            "disposition": "mean",
            "distance_radii": f"{MOON_DISTANCE:.4f}",
            "horizontal_parallax_arcsec": f"{MOON_PARALLAX:.1f}",
        }
    )

    cases = [
        (
            f"Tycho, Moon {disposition}",
            horizontal(distances["Tycho", disposition]),
            apogee,
            tycho_parallax,
            table[anomaly]["shadow"],
        )
        for disposition, anomaly in DISPOSITIONS.items()
    ]
    cases += [
        (
            f"Riccioli, Moon {disposition}",
            bolognese[anomaly]["Moon's parallax"],
            bolognese[0]["Sun"],
            bolognese[0]["Sun's parallax"],
            bolognese[anomaly]["shadow"],
        )
        for disposition, anomaly in DISPOSITIONS.items()
    ]
    cases += [
        (
            f"Copernicus, Moon {disposition}",
            horizontal(COPERNICUS[f"moon {disposition}"]),
            COPERNICUS["sun"],
            COPERNICUS["sun parallax"],
            COPERNICUS[f"shadow {disposition}"],
        )
        for disposition in ("most remote", "at 62 radii", "nearest")
    ]
    seen = cone(MOON_PARALLAX, MODERN_SOLAR_PARALLAX, SUN_SEMIDIAMETER) * (1 + ENLARGEMENT)
    cases.append(
        (
            "Modern mean Moon, shadow with atmosphere",
            MOON_PARALLAX,
            SUN_SEMIDIAMETER,
            MODERN_SOLAR_PARALLAX,
            seen,
        )
    )
    cases.append(
        (
            "Tycho's mean shadow, modern Moon and Sun",
            MOON_PARALLAX,
            SUN_SEMIDIAMETER,
            tycho_parallax,
            table[90]["shadow"],
        )
    )
    shadow = []
    for case, moon_parallax, semidiameter, sun_parallax, radius in cases:
        expected = cone(moon_parallax, sun_parallax, semidiameter)
        shadow.append(
            {
                "case": case,
                "moon_parallax_arcsec": f"{moon_parallax:.1f}",
                "sun_semidiameter_arcsec": f"{semidiameter:.1f}",
                "sun_parallax_arcsec": f"{sun_parallax:.1f}",
                "shadow_arcsec": f"{radius:.1f}",
                "cone_arcsec": f"{expected:.1f}",
                "shadow_minus_cone_arcsec": f"{radius - expected:.1f}",
                "implied_sun_parallax_arcsec": (
                    f"{implied_parallax(radius, moon_parallax, semidiameter):.1f}"
                ),
            }
        )

    computed = groups["Longomontanus, shadow by the cone"]
    longomontanus = [
        {
            "moon": disposition,
            "computed_shadow_arcsec": f"{computed[disposition]['shadow']:.0f}",
            "table_shadow_arcsec": f"{danish[anomaly]['shadow']:.0f}",
            "table_minus_computed_arcsec": (
                f"{danish[anomaly]['shadow'] - computed[disposition]['shadow']:.0f}"
            ),
        }
        for disposition, anomaly in DISPOSITIONS.items()
    ]

    bare = cone(MOON_PARALLAX, MODERN_SOLAR_PARALLAX, SUN_SEMIDIAMETER)
    listed = groups["shadow at the mean distances"]
    authorities = [
        {
            "authority": name,
            "shadow_arcsec": f"{listed[name]['shadow']:.0f}",
            "minus_modern_cone_arcsec": f"{listed[name]['shadow'] - bare:.0f}",
            "minus_modern_shadow_arcsec": f"{listed[name]['shadow'] - seen:.0f}",
        }
        for name in AUTHORITIES
    ]

    columns = []
    for name, first, second in (("Sun", "Sun", "Sun"), ("Shadow", "shadow", "shadow")):
        found = compare(
            {row: panels[first] for row, panels in table.items()},
            {row: panels[second] for row, panels in danish.items()},
        )
        columns.append(
            {
                "column": name,
                "rows_compared": found["compared"],
                "rows_equal": found["equal"],
                "largest_difference_arcsec": f"{found['largest']:.0f}",
            }
        )
    return printed, sun, moon, shadow, longomontanus, authorities, columns


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_tables(output):
    """Write every numerical output. Needs NumPy only."""
    printed, sun, moon, shadow, longomontanus, authorities, columns = study()
    write_csv(output / "semidiameters-table.csv", TABLE_FIELDS, printed)
    write_csv(output / "semidiameters-sun.csv", SUN_FIELDS, sun)
    write_csv(output / "semidiameters-moon.csv", MOON_FIELDS, moon)
    write_csv(output / "semidiameters-shadow.csv", SHADOW_FIELDS, shadow)
    write_csv(output / "semidiameters-longomontanus.csv", list(longomontanus[0]), longomontanus)
    write_csv(output / "semidiameters-authorities.csv", list(authorities[0]), authorities)
    write_csv(output / "semidiameters-columns.csv", list(columns[0]), columns)
    return printed, shadow


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    printed, shadow = write_tables(args.output)
    implied = ", ".join(row["implied_sun_parallax_arcsec"] + "″" for row in shadow)
    print(f"{len(printed)} rows of the table; the cone implies a solar parallax of {implied}")


if __name__ == "__main__":
    main()
