"""Reconstruct the six reductions in Opera Omnia X, pp. 196–203 and 283–288."""

import argparse
import csv
import math
import sqlite3
from collections import defaultdict
from contextlib import closing
from fractions import Fraction
from pathlib import Path

from printed_predictions import write_csv

HERE = Path(__file__).resolve().parent
ARC = math.degrees(1) * 3600


def inputs(db=None):
    cases = defaultdict(dict)
    with (HERE / "mars-parallax-worksheet-inputs.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if db is not None:
                match = db.execute(
                    "SELECT printed_page,expression,quantity,unit,value_exact FROM catalogue "
                    "WHERE volume=10 AND id=?",
                    (row["id"],),
                ).fetchone()
                keys = ("printed_page", "expression", "quantity", "unit", "value_exact")
                if match is None or tuple(map(str, match)) != tuple(row[k] for k in keys):
                    raise ValueError(f"Catalog mismatch for {row['id']}")
            value = float(Fraction(row["value_exact"]))
            cases[row["case"]][row["field"]] = value / ARC if row["unit"] == "arcsecond" else value
    return cases


def side(a, b, included):
    return math.acos(math.cos(a) * math.cos(b) + math.sin(a) * math.sin(b) * math.cos(included))


def angle(a, b, opposite):
    return math.acos((math.cos(opposite) - math.cos(a) * math.cos(b)) / (math.sin(a) * math.sin(b)))


def december_position(common, row, evening):
    # A = Aldebaran or Regulus, B = Castor, P = ecliptic pole. Values within
    # Gemini, Cancer and Leo are expanded to longitudes from Aries.
    anchor = math.radians(60 if evening else 120) + row["anchor_lon"]
    castor = math.pi / 2 + common["castor_lon"]
    polar_a = math.pi / 2 + (row["anchor_lat"] if evening else -row["anchor_lat"])
    polar_b = math.pi / 2 - common["castor_lat"]
    ab = side(polar_a, polar_b, castor - anchor)
    pba = angle(ab, polar_b, polar_a)
    abc = angle(ab, row["castor_dist"], row["anchor_dist"])
    pbc = 2 * math.pi - pba - abc if evening else pba + abc
    polar_mars = side(polar_b, row["castor_dist"], pbc)
    separation = angle(polar_a, polar_mars, row["anchor_dist"])
    return anchor + (separation if evening else -separation), math.pi / 2 - polar_mars


def december_vertical(common, row, evening):
    # Continue from the coordinates actually carried to pp. 199–201.
    lam, beta = math.pi / 2 + row["longitude"], row["latitude"]
    tilt, colat = common["tilt"], common["colat"]
    dec = math.asin(
        math.sin(beta) * math.cos(tilt) + math.cos(beta) * math.sin(tilt) * math.sin(lam)
    )
    ra = math.atan2(math.sin(lam) * math.cos(tilt) - math.tan(beta) * math.sin(tilt), math.cos(lam))
    z, polar = math.pi / 2 - row["altitude"], math.pi / 2 - dec
    hour = angle(colat, polar, z)
    meridian = ra + (-hour if evening else hour)
    zenith_to_ecliptic_pole = side(colat, tilt, meridian - 1.5 * math.pi)
    return angle(z, math.pi / 2 - beta, zenith_to_ecliptic_pole)


def study(cases):
    out = []

    def result(case, step, value, printed=None, unit="arcsecond"):
        scale = ARC if unit == "arcsecond" else 1
        out.append(
            dict(
                case=case,
                step=step,
                unit=unit,
                computed=f"{value * scale:.4f}",
                printed="" if printed is None else f"{printed * scale:.4f}",
                computed_minus_printed=""
                if printed is None
                else f"{(value - printed) * scale:.4f}",
            )
        )

    c = cases["common"]
    for name in ("dec_orbit", "jan_orbit"):
        orbit = cases[name]
        length = math.hypot(orbit["adjacent"], orbit["opposite"])
        result(name, "triangle side", length, orbit["hypotenuse"], "orbital_part")
        result(
            name,
            "distance on solar scale",
            length * c["sun_radii"] / c["sun_parts"],
            orbit["radii"],
            "earth_radius",
        )
    for name in ("dec26", "dec27"):
        r = cases[name]
        evening = name == "dec26"
        lon, lat = december_position(c, r, evening)
        result(name, "longitude within Cancer", lon - math.pi / 2, r["longitude"])
        result(name, "north latitude", lat, r["latitude"])
        if evening:
            # Right-triangle alternative on p. 196, with its own rounded operands.
            pole = r["revised_polar_dist"]
            dl = r["revised_lon_diff"]
            foot = math.atan(math.tan(pole) * math.cos(dl))
            perp = math.asin(math.sin(pole) * math.sin(dl))
            tail = math.acos(math.cos(r["revised_distance"]) / math.cos(perp))
            result(
                name, "alternative north latitude", math.pi / 2 - foot - tail, r["revised_latitude"]
            )
        a = december_vertical(c, r, evening)
        vertical = math.asin(math.cos(r["altitude"]) / cases["dec_orbit"]["radii"])
        result(name, "angle from ecliptic polar circle", a, r["vertical_angle"])
        result(name, "altitude parallax", vertical, r["alt_par"])
        result(name, "along ecliptic parallel", vertical * math.sin(a), r["along_par"])
        result(name, "across ecliptic parallel", vertical * math.cos(a), r["across_par"])

    # The January arc runs from the equator through Regulus to the foot.
    heart_polar, foot_polar = (math.pi / 2 - c[k] for k in ("heart_dec", "foot_dec"))
    at_heart = angle(c["star_arc"], heart_polar, foot_polar)
    heart_node = math.atan(math.tan(c["heart_dec"]) / math.cos(at_heart))
    jan = cases["jan_orbit"]
    result("jan_orbit", "equator to Regulus", heart_node, jan["heart_node"])
    result("jan_orbit", "equator to foot", heart_node + c["star_arc"], jan["foot_node"])
    for name in ("jan_foot_pm", "jan_heart_pm", "jan_foot_am", "jan_heart_am"):
        r = cases[name]
        node_arc = (
            jan["foot_node"] - r["distance"]
            if "foot" in name
            else jan["heart_node"] + r["distance"]
        )
        result(name, "equator to Mars", node_arc, r["node_arc"])
        q = angle(math.pi / 2 - r["altitude"], math.pi / 2 - c["mars_dec"], c["colat"])
        to_equator = math.acos(math.tan(c["mars_dec"]) / math.tan(node_arc))
        a = to_equator - q if name.endswith("pm") else math.pi - to_equator - q
        vertical = math.asin(math.cos(r["altitude"]) / jan["radii"])
        result(name, "angle to star circle", a, r["vertical_angle"])
        result(name, "altitude parallax", vertical, r["alt_par"])
        result(name, "along star circle", vertical * math.cos(a), r["along_par"])
        result(name, "across star circle", vertical * math.sin(a), r["across_par"])

    # Motion checks use printed places and components so intermediate rounding
    # is not silently changed. A positive change is westward in all three cases.
    pm, am, orbit = cases["dec26"], cases["dec27"], cases["dec_orbit"]
    elapsed = 12 * 3600 + am["clock"] - pm["clock"]
    apparent = pm["longitude"] - am["longitude"]
    # The worksheet calls its side a longitude. Also report the coordinate
    # difference obtained if the sides are small arcs along the parallels.
    result("dec_night", "apparent westward motion", apparent)
    result(
        "dec_night",
        "westward motion with printed corrections",
        apparent - pm["along_par"] - am["along_par"],
    )
    result(
        "dec_night",
        "westward motion with parallel to longitude conversion",
        apparent - sum(r["along_par"] / math.cos(r["latitude"]) for r in (pm, am)),
    )
    for key in ("four_day_arc", "worksheet_arc"):
        result("dec_night", "motion from " + key, orbit[key] * elapsed / orbit["four_day_interval"])
    for star, days in (("foot", 3), ("heart", 2)):
        pm, am, rate = (cases[k] for k in (f"jan_{star}_pm", f"jan_{star}_am", f"rate_{star}"))
        name = f"jan_{star}_night"
        dt = days * 86400 + rate["end_clock"] - rate["start_clock"]
        elapsed = 12 * 3600 + am["clock"] - pm["clock"]
        change = rate["end_distance"] - rate["start_distance"]
        if star == "foot":
            change = -change  # Westward motion shortens the foot distance.
        apparent = am["node_arc"] - pm["node_arc"]
        result(name, "apparent westward motion", apparent)
        result(
            name,
            "westward motion with printed corrections",
            apparent - pm["along_par"] - am["along_par"],
        )
        result(name, "motion from bracketing log days", change * elapsed / dt)
    other = cases["jan_other"]
    result(
        "jan_other",
        "change in shoulder distance",
        other["armpit_morning"] - other["shoulder_evening"],
    )
    result(
        "jan_other",
        "log minus worksheet evening Regulus clock",
        other["log_heart_clock"] - cases["jan_heart_pm"]["clock"],
        unit="second_of_time",
    )
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path)
    parser.add_argument("--output", type=Path, default=HERE.parent / "docs/figures")
    args = parser.parse_args()
    if args.catalog:
        with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            data = inputs(db)
    else:
        data = inputs()
    rows = study(data)
    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(args.output / "mars-parallax-worksheets.csv", list(rows[0]), rows)


if __name__ == "__main__":
    main()
