"""Reconstruct the refraction observations of June 11–12, 1589, Old Style.

python examples/refraction_solstice.py --output docs/figures
python examples/refraction_solstice.py --catalog downloads/tychonides.sqlite --output docs/figures
"""

import argparse
import csv
import sqlite3
from collections import defaultdict
from contextlib import closing
from fractions import Fraction
from pathlib import Path

import numpy as np

from refraction_logs import (
    TYCHO_SOLAR_PARALLAX,
    altitude_from_azimuth,
    azimuth_from_declination,
    declination_on,
)
from refraction_tables import altitude_parallax, load, write_csv

HERE = Path(__file__).parent
POLE = 55 + 54 / 60 + 45 / 3600  # Tycho's pole altitude at Uraniborg, degrees.


def read_inputs(catalog=None):
    series = defaultdict(dict)
    with (HERE / "refraction-solstice-input.csv").open(encoding="utf-8", newline="") as f:
        for cell in csv.DictReader(f):
            if catalog is not None:
                source = (
                    "tycho-oo-11"
                    if cell["series"].startswith("Log")
                    else "riccioli-astronomia-reformata"
                )
                record = catalog.execute(
                    "SELECT printed_page, expression, value_exact, unit FROM catalogue WHERE id=? AND source_id=?",
                    (cell["quantity_id"], source),
                ).fetchone()
                if record is None or (
                    str(record[0]),
                    record[1].replace("\xa0", " "),
                    record[2] or "",
                    record[3],
                ) != (
                    cell["printed_page"],
                    cell["expression"],
                    cell["arcseconds_exact"],
                    "arcsecond",
                ):
                    raise ValueError(f"Catalog mismatch for {cell['quantity_id']}")
            row = series[cell["series"]].setdefault(int(cell["row"]), {})
            if cell["field"] in row:
                raise ValueError(
                    f"Repeated field {cell['field']} in {cell['series']} row {cell['row']}"
                )
            row[cell["field"]] = cell
    return series


def seconds(row, field):
    return float(Fraction(row[field]["arcseconds_exact"]))


def degrees(row, field):
    return seconds(row, field) / 3600


def interpolate_solar(altitude, solar):
    """Linear interpolation between the neighboring printed degrees."""
    if not solar[0]["altitude"] <= altitude <= solar[-1]["altitude"]:
        raise ValueError("Altitude outside Tycho's printed table")
    return np.interp(altitude, [r["altitude"] for r in solar], [r["refraction"] for r in solar])


def log_estimates(series, solar):
    lines = []
    pole = np.deg2rad(POLE)
    for name in ("Log June 11 afternoon", "Log June 12 morning", "Log June 12 afternoon"):
        noon = series[name.rsplit(" ", 1)[0] + " noon"][1]
        meridian = degrees(noon, "altitude")
        true_declination = (
            meridian + POLE - 90 + altitude_parallax(meridian, TYCHO_SOLAR_PARALLAX) / 3600
        )
        for number, row in series[name].items():
            if "altitude" not in row:
                continue  # June 11 ends with a description of the horizon.
            altitude = degrees(row, "altitude")
            printed = interpolate_solar(altitude, solar)
            parallax = altitude_parallax(altitude, TYCHO_SOLAR_PARALLAX)
            for field in ("azimuth", "first_declination", "second_declination"):
                if field not in row:
                    continue
                reading = degrees(row, field)
                azimuth = (
                    reading
                    if field == "azimuth"
                    else azimuth_from_declination(altitude, reading, pole=pole)
                )
                geometric = altitude_from_azimuth(azimuth, true_declination, pole=pole)
                simple = (altitude - geometric) * 3600
                lines.append(
                    {
                        "series": name,
                        "row": number,
                        "method": field,
                        "altitude_id": row["altitude"]["quantity_id"],
                        "reading_id": row[field]["quantity_id"],
                        "noon_id": noon["altitude"]["quantity_id"],
                        "altitude_degrees": f"{altitude:.7f}",
                        "noon_derived_declination_degrees": f"{true_declination:.7f}",
                        "simple_lift_arcseconds": f"{simple:.2f}",
                        "parallax_arcseconds": f"{parallax:.2f}",
                        "reconstructed_refraction_arcseconds": f"{simple + parallax:.2f}",
                        "tycho_interpolated_arcseconds": f"{printed:.2f}",
                        "reconstructed_minus_table_arcseconds": f"{simple + parallax - printed:.2f}",
                    }
                )
    return lines


def riccioli_estimates(series):
    params = series["Riccioli parameters"][1]
    pole = np.deg2rad(degrees(params, "geographical_latitude"))
    declination = degrees(params, "declination")
    morning = {
        seconds(r, "azimuth"): r for r in series["Log June 12 morning"].values() if "azimuth" in r
    }
    lines = []
    for number, row in series["Riccioli reduction"].items():
        south = 180 * 3600 - seconds(row, "north_azimuth")
        log = morning[south]
        true_z = (90 - altitude_from_azimuth(south / 3600, declination, pole=pole)) * 3600
        seen = seconds(row, "seen_zenith_distance")
        printed = seconds(row, "true_zenith_distance")
        log_seen = 90 * 3600 - seconds(log, "altitude")
        lines.append(
            {
                "row": number,
                "north_azimuth_id": row["north_azimuth"]["quantity_id"],
                "south_azimuth_degrees": f"{south / 3600:.7f}",
                "printed_true_z_id": row["true_zenith_distance"]["quantity_id"],
                "calculated_minus_printed_true_z_arcseconds": f"{true_z - printed:.2f}",
                "printed_simple_refraction_arcseconds": row.get("refraction", {}).get(
                    "arcseconds_exact", ""
                ),
                "printed_true_minus_seen_arcseconds": f"{printed - seen:.2f}",
                "calculated_simple_lift_arcseconds": f"{true_z - seen:.2f}",
                "log_altitude_id": log["altitude"]["quantity_id"],
                "log_minus_printed_altitude_arcseconds": f"{seen - log_seen:.2f}",
                "simple_lift_with_log_altitude_arcseconds": f"{true_z - log_seen:.2f}",
            }
        )
    return lines


def cassini_estimates(series, solar):
    """Invert Cassini's corrections using the observations available in Riccioli's copy."""
    pole = np.deg2rad(degrees(series["Riccioli parameters"][1], "geographical_latitude"))
    observations = {
        seconds(r, "altitude"): r for r in series["Riccioli June 11 afternoon"].values()
    }
    noon = series["Log June 11 noon"][1]
    reference = degrees(noon, "second_declination")
    lines = []
    for number, row in series["Cassini reduction"].items():
        altitude = degrees(row, "altitude")
        observation = observations.get(seconds(row, "altitude"), {})
        for direction in ("first", "second"):
            correction = direction + "_refraction"
            if correction not in row:
                continue
            refraction = seconds(row, correction)
            dec = observation.get(direction + "_declination", {})
            implied = conditional = ""
            if dec.get("arcseconds_exact"):
                bearing = azimuth_from_declination(
                    altitude, float(Fraction(dec["arcseconds_exact"])) / 3600, pole=pole
                )
                implied = (
                    f"{3600 * declination_on(bearing, altitude - refraction / 3600, pole=pole):.2f}"
                )
                conditional = f"{3600 * (altitude - altitude_from_azimuth(bearing, reference, pole=pole)):.2f}"
            lines.append(
                {
                    "row": number,
                    "pinnule": direction,
                    "altitude_degrees": f"{altitude:.7f}",
                    "cassini_id": row[correction]["quantity_id"],
                    "declination_id": dec.get("quantity_id", ""),
                    "cassini_arcseconds": f"{refraction:.0f}",
                    "cassini_minus_tycho_table_arcseconds": f"{refraction - interpolate_solar(altitude, solar):.2f}",
                    "implied_true_declination_arcseconds": implied,
                    "noon_reference_id": noon["second_declination"]["quantity_id"],
                    "simple_lift_with_noon_reference_arcseconds": conditional,
                }
            )
    return lines


def write_tables(output, catalog=None):
    series = read_inputs(catalog)
    solar = load()[("Tycho", "Sun", "")]
    write_csv(output / "refraction-solstice-log.csv", log_estimates(series, solar))
    write_csv(output / "refraction-solstice-riccioli.csv", riccioli_estimates(series))
    write_csv(output / "refraction-solstice-cassini.csv", cassini_estimates(series, solar))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument(
        "--catalog", type=Path, help="verify the source cells in a released SQLite catalog"
    )
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.catalog:
        with closing(sqlite3.connect(f"{args.catalog.resolve().as_uri()}?mode=ro", uri=True)) as db:
            write_tables(args.output, db)
    else:
        write_tables(args.output)


if __name__ == "__main__":
    main()
