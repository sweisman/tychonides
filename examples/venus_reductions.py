"""Compare Tycho's nightly Venus readings and reconstruct his two printed triangles."""

import argparse
import math
from collections import defaultdict
from pathlib import Path

from later_comets import read, write
from planetary_parallax import load_inputs

HERE = Path(__file__).parent
FIGURES = HERE.parent / "docs/figures"


def seconds(expression):
    first, minutes, last = map(int, expression.split(":"))
    return 3600 * first + 60 * minutes + last


def sphere_declination(height, phase, colatitude):
    if phase == "meridian":
        return height - colatitude
    # At the prime vertical the azimuth term in the horizon transformation vanishes.
    sine = math.cos(math.radians(colatitude / 3600)) * math.sin(math.radians(height / 3600))
    return math.degrees(math.asin(sine)) * 3600


def nightly():
    recap = defaultdict(dict)
    for row in read(HERE / "parallax-venus-pairs.csv"):
        recap[row["day"]][row["measure"]] = row
    result = []
    for row in read(HERE / "venus-1590-nightly.csv"):
        day, phase = row["day"], row["phase"]
        sources = recap[day]
        values = {key: int(r["value_exact"]) for key, r in sources.items()}
        colatitude = values["meridian_altitude"] - values["meridian_declination_from_altitude"]
        prefix = phase + "_"
        height = values[prefix + "altitude"]
        clock = values[prefix + "clock"]
        ring = values[prefix + "declination_armillae"]
        derived = values[prefix + "declination_from_altitude"]
        heights = [seconds(v) for v in row["altitudes"].split("|")]
        rings = [seconds(v) for v in row["ring_declinations"].split("|") if v]
        corrected = row["corrected_clock"]
        calc = sphere_declination(height, phase, colatitude)
        result.append(
            dict(
                **row,
                recap_event_id=sources[prefix + "clock"]["event_id"],
                recap_clock_seconds=clock,
                recap_minus_raw_seconds=clock - seconds(row["raw_clock"]),
                recap_minus_corrected_seconds=clock - seconds(corrected) if corrected else "",
                recap_altitude_arcsec=height,
                altitude_spread_arcsec=max(heights) - min(heights),
                recap_altitude_minus_low_arcsec=height - min(heights),
                recap_altitude_minus_high_arcsec=height - max(heights),
                recap_ring_arcsec=ring,
                ring_spread_arcsec=max(rings) - min(rings) if rings else "",
                recap_ring_minus_low_arcsec=ring - min(rings) if rings else "",
                recap_ring_minus_high_arcsec=ring - max(rings) if rings else "",
                implied_colatitude_arcsec=colatitude,
                recap_declination_from_altitude_arcsec=derived,
                spherical_minus_recap_arcsec=round(calc - derived, 3),
                recap_ring_minus_altitude_declination_arcsec=ring - derived,
            )
        )
    return result


def triangle_parallax(distance, central_angle):
    a = math.radians(central_angle)
    return math.degrees(math.atan2(math.sin(a), distance - math.cos(a))) * 3600


def method_changes(audit):
    """Range from the actual repeat readings, allowing either instrument at each crossing."""
    events = defaultdict(dict)
    for row in audit:
        events[row["day"]][row["phase"]] = row
    result = []
    for day, phases in events.items():
        gaps = {}
        for phase, row in phases.items():
            rings = [seconds(v) for v in row["ring_declinations"].split("|") if v]
            heights = [seconds(v) for v in row["altitudes"].split("|")]
            if rings:
                declinations = [
                    sphere_declination(h, phase, row["implied_colatitude_arcsec"]) for h in heights
                ]
                gaps[phase] = min(rings) - max(declinations), max(rings) - min(declinations)
        meridian = phases["meridian"]["recap_ring_minus_altitude_declination_arcsec"]
        evening = phases["evening"]["recap_ring_minus_altitude_declination_arcsec"]
        complete = len(gaps) == 2
        result.append(
            dict(
                day=day,
                meridian_ring_minus_altitude_arcsec=meridian,
                evening_ring_minus_altitude_arcsec=evening,
                recap_difference_of_changes_arcsec=evening - meridian,
                nightly_difference_min_arcsec=round(gaps["evening"][0] - gaps["meridian"][1], 1)
                if complete
                else "",
                nightly_difference_max_arcsec=round(gaps["evening"][1] - gaps["meridian"][0], 1)
                if complete
                else "",
            )
        )
    return result


def triangles():
    inputs = load_inputs()
    ba, ca = inputs["venus_p463_side_a"], inputs["venus_p463_side_b"]
    at_a = math.radians(inputs["venus_p463_included_angle"])
    bc = math.sqrt(ba**2 + ca**2 - 2 * ba * ca * math.cos(at_a))
    distance = 34300000 / 100000  # The independent scale printed beside the lower diagram.
    printed_bc = inputs["venus_p463_distance"]
    printed_angle = inputs["venus_p463_parallax"]

    def record(page, calculation, unit, result, printed=None):
        return dict(
            page=page,
            calculation=calculation,
            unit=unit,
            calculated=round(result, 6),
            printed=printed if printed is not None else "",
            calculated_minus_printed=round(result - printed, 6) if printed is not None else "",
        )

    return [
        record(463, "BC from BA 1112 and CA 822 at 10 degrees", "Earth radii", bc, printed_bc),
        record(
            463,
            "angle BAC required for BC 343",
            "degree",
            math.degrees(math.acos((ba**2 + ca**2 - printed_bc**2) / (2 * ba * ca))),
        ),
        record(
            463,
            "angle CBA from the second diagram at CAB 78 degrees",
            "arcsecond",
            triangle_parallax(distance, 78),
            printed_angle,
        ),
        record(
            463,
            "angle CBA carrying forward the recomputed BC",
            "arcsecond",
            triangle_parallax(bc, 78),
        ),
        record(
            463,
            "parallax using 12 degrees as observed altitude",
            "arcsecond",
            math.degrees(
                math.asin(math.cos(math.radians(inputs["venus_p463_altitude"])) / distance)
            )
            * 3600,
            printed_angle,
        ),
        record(
            463,
            "parallax less refraction from printed terms",
            "arcsecond",
            printed_angle - inputs["venus_p463_refraction"],
            200,
        ),
        record(
            463,
            "magnitude of longitude and latitude components",
            "arcsecond",
            math.hypot(160, 120),
            200,
        ),
        record(
            468,
            "parallax at observed altitude 3 degrees and 348 Earth radii",
            "arcsecond",
            math.degrees(
                math.asin(
                    math.cos(math.radians(inputs["venus_p468_altitude"]))
                    / inputs["venus_p468_distance"]
                )
            )
            * 3600,
            inputs["venus_p468_parallax"],
        ),
        record(
            468,
            "refraction less parallax from printed terms",
            "arcsecond",
            750 - inputs["venus_p468_parallax"],
            158,
        ),
    ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=FIGURES)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    audit = nightly()
    write(args.output / "venus-1590-recap-audit.csv", audit)
    write(args.output / "venus-1590-method-changes.csv", method_changes(audit))
    write(args.output / "venus-1595-triangles.csv", triangles())
