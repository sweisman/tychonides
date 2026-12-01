"""The new star of 1572: Tycho's distances, the place they give, and the parallax they allow.

    python examples/new_star.py --output docs/figures

The study runs offline from the files written by new_star_select.py and
new_star_catalog.py. Its rules:

- The modern point is the geometrical center of the remnant of the new star in
  X-rays, 0h 25m 19.9s and +64° 08′ 18.2″ at J2000 (Ruiz-Lapuente and others
  2019, arXiv:1807.03593). Stars are carried from the Hipparcos new reduction
  by their proper motions.
- A modern distance is the angle between two apparent directions on its date:
  the close of 1572 for the book's figures and the day itself for the log's.
  No refraction is applied, since no altitude is recorded for a distance. The
  least refraction for each distance stands beside it.
- A place is set beside the remnant on the ecliptic of the close of 1572, the
  epoch of Tycho's table of the nine stars: east along the ecliptic (the
  difference of longitude times the cosine of the latitude) and north.
- The place that the nine distances give is found by least squares, once from
  the modern places of the nine stars and once from Tycho's own.
- A meridian altitude gives an altitude of the pole: the altitude less
  refraction (Bennett 1982, standard air), less the remnant's distance from the
  pole of that day above the pole and plus it below. A parallax lowers the star
  by its horizontal value times the cosine of the altitude, so the two sets of
  pole altitudes differ by the parallax times the difference of the cosines.
- Tycho's table of the distances a parallax would give is recomputed from his
  own inputs: the distance in radii of the Earth, his declination and lowest
  altitude of the new star, and his places of the stars. For the pole star the
  page prints a declination and a complement that differ by 11″, and the
  recomputation takes the complement.
"""

import argparse
import csv
import functools
from datetime import date
from fractions import Fraction
from pathlib import Path

import mars_model as mm
import mars_parallax_1587 as base
import numpy as np
from meridian_stars import declination, error_of, shown
from new_star_select import COLUMNS
from refraction_tables import bennett
from solar_theory import mean_elements
from solstice_altitudes import write_csv
from star_distances import dms, least_refraction
from zero_point_select import hours

HERE = Path(__file__).resolve().parent
EPOCH = mm.jd_ut(date(1572, 12, 31), 12)  # The close of 1572.
REMNANT = {  # The geometrical center of the remnant in X-rays, at J2000.
    "hip": "",
    "star": "remnant of the new star",
    "ra_degrees": str((25 + 19.9 / 60) / 60 * 15),
    "dec_degrees": str(64 + (8 + 18.2 / 60) / 60),
    "pm_ra_mas_per_year": "0",
    "pm_dec_mas_per_year": "0",
}
OWN = "Tycho, Progymnasmata"
SCENARIOS = dict(
    zip(
        COLUMNS,
        (
            ("the Moon's distance", 52, "below"),
            ("the Moon's distance", 52, "above"),
            ("the Sun's distance", 1182, "below"),
            ("the Sun's distance", 1182, "above"),
        ),
        strict=True,
    )
)
DISTANCE_FIELDS = [
    "series",
    "star",
    "designation",
    "name",
    "printed_page",
    "date",
    "distance",
    "distance_arcsec",
    "modern",
    "modern_arcsec",
    "least_refraction_arcsec",
    "minus_modern_arcsec",
    "minus_tycho_arcsec",
    "minus_fitted_arcsec",
]
SERIES_FIELDS = [
    "series",
    "distances",
    "mean_minus_modern_arcsec",
    "rms_minus_modern_arcsec",
    "largest_minus_modern_arcsec",
    "largest_star",
    "mean_minus_tycho_arcsec",
    "rms_minus_tycho_arcsec",
]
STAR_FIELDS = [
    "star",
    "designation",
    "name",
    "longitude",
    "latitude",
    "modern_longitude",
    "modern_latitude",
    "east_arcsec",
    "north_arcsec",
    "right_ascension",
    "declination",
    "ascension_minus_modern_arcsec",
    "declination_minus_modern_arcsec",
    "repeats",
]
PLACE_FIELDS = [
    "place",
    "printed_page",
    "longitude",
    "latitude",
    "east_arcsec",
    "north_arcsec",
    "apart_arcsec",
    "east_error_arcsec",
    "north_error_arcsec",
    "rms_of_distances_arcsec",
    "common_excess_arcsec",
    "common_excess_error_arcsec",
    "ascension_arcsec",
    "declination_arcsec",
]
ALTITUDE_FIELDS = [
    "kind",
    "date",
    "clock",
    "altitude",
    "altitude_degrees",
    "polar_distance_arcsec",
    "refraction_arcsec",
    "pole_altitude",
    "pole_altitude_arcsec",
]
TABLE_FIELDS = [
    "star",
    "designation",
    "distance",
    "radii",
    "position",
    "printed",
    "printed_arcsec",
    "recomputed_arcsec",
    "printed_minus_recomputed_arcsec",
]
SUMMARY_FIELDS = ["quantity", "value", "unit", "basis"]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


@functools.cache
def stars():
    return {row["hip"]: row for row in read("new-star-catalog.csv")}


def exact(text):
    """Degrees from an exact count of arcseconds."""
    return float(Fraction(text)) / 3600


def seen(star, jd):
    """The apparent direction of a star on the mean equator of a date."""
    return base.of_date(base.star_direction(star, jd), jd)


def separation(first, second, jd):
    """Degrees between two stars as seen on a date."""
    one, two = seen(first, jd), seen(second, jd)
    return float(np.rad2deg(np.arctan2(np.linalg.norm(np.cross(one, two)), one @ two)))


def tilted(direction, obliquity):
    """A direction on the equator turned to the ecliptic of an obliquity in degrees."""
    tilt = np.deg2rad(obliquity)
    return np.array(
        [
            direction[0],
            direction[1] * np.cos(tilt) + direction[2] * np.sin(tilt),
            -direction[1] * np.sin(tilt) + direction[2] * np.cos(tilt),
        ]
    )


def angles(direction):
    """Longitude and latitude in degrees of a direction."""
    return float(np.rad2deg(np.arctan2(direction[1], direction[0])) % 360), float(
        np.rad2deg(np.arcsin(np.clip(direction[2], -1.0, 1.0)))
    )


def ecliptic(star, jd):
    """Longitude and latitude in degrees on the mean ecliptic and equinox of a date."""
    mean = base.precession(jd) @ base.star_direction(star, jd)
    return angles(tilted(mean / np.linalg.norm(mean), mean_elements(jd)[2]))


def apart(place, origin):
    """Arcseconds east and north of an origin, both as longitude and latitude in degrees."""
    east = float(mm.wrapped(place[0] - origin[0])) * np.cos(np.deg2rad(origin[1]))
    return float(east * 3600), float((place[1] - origin[1]) * 3600)


def tangents(direction):
    """Unit vectors east and north on the sky at a direction."""
    east = np.cross([0.0, 0.0, 1.0], direction)
    east = east / np.linalg.norm(east)
    return east, np.cross(direction, east)


def slopes(direction, known):
    """How each distance changes as the direction moves east and north."""
    east, north = tangents(direction)
    sines = np.sqrt(1 - np.clip(known @ direction, -1.0, 1.0) ** 2)
    return np.column_stack([-(known @ east) / sines, -(known @ north) / sines])


def design_of(found, known, common):
    design = slopes(found, known)
    return np.column_stack([design, np.ones(len(known))]) if common else design


def fit(distances, known, start, common=False):
    """The direction whose distances in degrees from known directions fit best.

    With a common excess, one amount added to every distance is fitted as well.
    Returns the direction, what each distance leaves in arcseconds, and the
    excess in arcseconds.
    """
    known, wanted = np.asarray(known, dtype=float), np.deg2rad(distances)
    found, excess = np.asarray(start, dtype=float) / np.linalg.norm(start), 0.0
    for _ in range(50):
        gaps = wanted - excess - np.arccos(np.clip(known @ found, -1.0, 1.0))
        step = np.linalg.lstsq(design_of(found, known, common), gaps, rcond=None)[0]
        east, north = tangents(found)
        found = found + step[0] * east + step[1] * north
        found = found / np.linalg.norm(found)
        excess += step[2] if common else 0.0
        if np.linalg.norm(step) < 1e-14:
            break
    left = np.rad2deg(wanted - excess - np.arccos(np.clip(known @ found, -1.0, 1.0))) * 3600
    return found, [float(value) for value in left], float(np.rad2deg(excess) * 3600)


def errors_of(found, known, left, common=False):
    """Standard errors of a fit east, north, and in its excess, in the units of what is left."""
    design = design_of(found, np.asarray(known, dtype=float), common)
    spread = float(np.sum(np.square(left))) / (len(left) - design.shape[1])
    cover = spread * np.linalg.inv(design.T @ design)
    return [float(value) for value in np.sqrt(np.diag(cover))]


def parallax(radii, zenith_distance):
    """Degrees of parallax at a zenith distance for a body so many radii of the Earth away."""
    return float(np.rad2deg(np.arcsin(np.sin(np.deg2rad(zenith_distance)) / radii)))


def side(first, second, angle):
    """Degrees of the third side of a spherical triangle from two sides and their angle."""
    one, two, between = (np.deg2rad(value) for value in (first, second, angle))
    cosine = np.cos(one) * np.cos(two) + np.sin(one) * np.sin(two) * np.cos(between)
    return float(np.rad2deg(np.arccos(np.clip(cosine, -1.0, 1.0))))


def horizontal_parallax(pole_upper, pole_lower, upper, lower):
    """The parallax at the horizon that two altitudes of the pole differ by.

    The pole altitudes are those found above and below the pole, in any one
    unit; the altitudes of the two culminations are in degrees.
    """
    lever = np.cos(np.deg2rad(lower)) - np.cos(np.deg2rad(upper))
    return float((pole_upper - pole_lower) / lever)


def rms(values):
    return float(np.sqrt(np.mean(np.square(values))))


def spread(values):
    return float(np.std(values, ddof=1)) if len(values) > 1 else None


def distance_records(own, others):
    """Each distance beside the modern one of its date and beside Tycho's own."""
    places, tycho = (
        stars(),
        {row["star"]: float(Fraction(row["distance_arcseconds_exact"])) for row in own},
    )
    lines = []
    for row in [dict(row, series=OWN, date="") for row in own] + others:
        when = mm.jd_ut(date.fromisoformat(row["date"]), 21) if row["date"] else EPOCH
        modern = separation(REMNANT, places[row["hip"]], when) * 3600
        mine = float(Fraction(row["distance_arcseconds_exact"]))
        lines.append(
            {
                "series": row["series"],
                "star": row["star"],
                "designation": row["designation"],
                "name": row["name"],
                "printed_page": row["printed_page"],
                "date": row["date"],
                "distance": row["expression"],
                "distance_arcsec": shown(mine, 1),
                "modern": dms(modern),
                "modern_arcsec": shown(modern, 2),
                "least_refraction_arcsec": shown(least_refraction(modern / 3600), 1),
                "minus_modern_arcsec": shown(mine - modern, 1),
                "minus_tycho_arcsec": ""
                if row["series"] == OWN or row["star"] not in tycho
                else shown(mine - tycho[row["star"]], 1),
                "minus_fitted_arcsec": "",
            }
        )
    return lines


def series_records(lines):
    found = []
    for name in dict.fromkeys(line["series"] for line in lines):
        mine = [line for line in lines if line["series"] == name]
        gaps = [float(line["minus_modern_arcsec"]) for line in mine]
        beside = [float(line["minus_tycho_arcsec"]) for line in mine if line["minus_tycho_arcsec"]]
        worst = max(mine, key=lambda line: abs(float(line["minus_modern_arcsec"])))
        found.append(
            {
                "series": name,
                "distances": len(mine),
                "mean_minus_modern_arcsec": shown(float(np.mean(gaps)), 1),
                "rms_minus_modern_arcsec": shown(rms(gaps), 1),
                "largest_minus_modern_arcsec": worst["minus_modern_arcsec"],
                "largest_star": worst["designation"],
                "mean_minus_tycho_arcsec": shown(float(np.mean(beside)), 1) if beside else "",
                "rms_minus_tycho_arcsec": shown(rms(beside), 1) if beside else "",
            }
        )
    return found


def longitude_of(row):
    return int(row["sign"]) * 30 + exact(row["longitude_arcseconds_exact"])


def star_records(rows, own):
    """Tycho's places of the nine stars beside their modern mean places of the same epoch."""
    places, repeats = stars(), {row["star"]: row["repeats"] for row in own}
    lines = []
    for row in rows:
        star = places[row["hip"]]
        his = longitude_of(row), exact(row["latitude_arcseconds_exact"])
        modern = ecliptic(star, EPOCH)
        east, north = apart(his, modern)
        mean = base.precession(EPOCH) @ base.star_direction(star, EPOCH)
        ascension, height = angles(mean / np.linalg.norm(mean))
        line = {
            "star": row["star"],
            "designation": row["designation"],
            "name": row["name"],
            "longitude": dms(his[0] * 3600),
            "latitude": dms(his[1] * 3600),
            "modern_longitude": dms(modern[0] * 3600),
            "modern_latitude": dms(modern[1] * 3600),
            "east_arcsec": shown(east, 1),
            "north_arcsec": shown(north, 1),
            "right_ascension": row["right_ascension"],
            "declination": row["declination"],
            "ascension_minus_modern_arcsec": "",
            "declination_minus_modern_arcsec": shown(
                (exact(row["declination_arcseconds_exact"]) - height) * 3600, 1
            ),
            "repeats": repeats[row["star"]],
        }
        if row["right_ascension_arcseconds_exact"]:
            turn = float(mm.wrapped(exact(row["right_ascension_arcseconds_exact"]) - ascension))
            line["ascension_minus_modern_arcsec"] = shown(
                turn * 3600 * np.cos(np.deg2rad(height)), 1
            )
        lines.append(line)
    return lines


def place_line(name, page, place, origin, **more):
    east, north = apart(place, origin)
    return {
        "place": name,
        "printed_page": page,
        "longitude": dms(place[0] * 3600),
        "latitude": dms(place[1] * 3600),
        "east_arcsec": shown(east, 1),
        "north_arcsec": shown(north, 1),
        "apart_arcsec": shown(float(np.hypot(east, north)), 1),
        **more,
    }


def place_records(rows, reference, own):
    """Each place of the new star beside the remnant on the ecliptic of the close of 1572."""
    places = stars()
    origin = ecliptic(REMNANT, EPOCH)
    nine = [row for row in own if row["star"] != "pole star"]
    distances = [exact(row["distance_arcseconds_exact"]) for row in nine]
    lines = [place_line("center of the remnant", "", origin, origin)]
    determined = [row for row in rows if row["kind"] == "determination"]
    for row in determined:
        his = longitude_of(row), exact(row["latitude_arcseconds_exact"])
        lines.append(place_line(f"determination {row['number']}", row["printed_page"], his, origin))
    middle = tuple(
        float(np.mean(values))
        for values in zip(
            *[(longitude_of(row), exact(row["latitude_arcseconds_exact"])) for row in determined],
            strict=True,
        )
    )
    lines.append(place_line("mean of the six determinations", "", middle, origin))
    (adopted,) = [row for row in rows if row["kind"] == "adopted"]
    his = longitude_of(adopted), exact(adopted["latitude_arcseconds_exact"])
    lines.append(place_line("adopted place", adopted["printed_page"], his, origin))

    by_star = {row["star"]: row for row in reference}
    known = [
        base.unit(
            np.deg2rad(longitude_of(by_star[row["star"]])),
            np.deg2rad(exact(by_star[row["star"]]["latitude_arcseconds_exact"])),
        )
        for row in nine
    ]
    found, left, _excess = fit(distances, known, base.unit(np.deg2rad(his[0]), np.deg2rad(his[1])))
    errors = errors_of(found, known, left)
    lines.append(
        place_line(
            "from the nine distances and his star places",
            "",
            angles(found),
            origin,
            east_error_arcsec=shown(errors[0], 1),
            north_error_arcsec=shown(errors[1], 1),
            rms_of_distances_arcsec=shown(rms(left), 2),
        )
    )
    mean = base.precession(EPOCH) @ base.star_direction(REMNANT, EPOCH)
    printed = (
        exact(adopted["right_ascension_arcseconds_exact"]),
        exact(adopted["declination_arcseconds_exact"]),
    )
    modern = angles(mean / np.linalg.norm(mean))
    west, up = apart(printed, modern)
    lines[-2].update(ascension_arcsec=shown(west, 1), declination_arcsec=shown(up, 1))
    # His longitude and latitude carried to the equator with the modern obliquity instead of his.
    carried = apart(
        angles(tilted(base.unit(np.deg2rad(his[0]), np.deg2rad(his[1])), -mean_elements(EPOCH)[2])),
        modern,
    )
    extras = [
        entry(
            "remnant right ascension at the close of 1572", dms(modern[0] * 3600), "", "mean place"
        ),
        entry("remnant declination at the close of 1572", dms(modern[1] * 3600), "", "mean place"),
        entry("modern obliquity at the close of 1572", dms(mean_elements(EPOCH)[2] * 3600), "", ""),
        entry(
            "adopted longitude and latitude east on the equator",
            shown(carried[0], 1),
            "arcsecond",
            "carried to the equator with the modern obliquity",
        ),
        entry(
            "adopted longitude and latitude north on the equator",
            shown(carried[1], 1),
            "arcsecond",
            "carried to the equator with the modern obliquity",
        ),
    ]

    tilt = mean_elements(EPOCH)[2]
    target = seen(REMNANT, EPOCH)
    kept = {}
    for count, used in (("nine", nine), ("ten", own)):
        distances = [exact(row["distance_arcseconds_exact"]) for row in used]
        known = [tilted(seen(places[row["hip"]], EPOCH), tilt) for row in used]
        for common in (False, True):
            found, left, excess = fit(distances, known, tilted(target, tilt), common=common)
            errors = errors_of(found, known, left, common=common)
            west, up = apart(angles(tilted(found, -tilt)), angles(target))
            name = f"from the {count} distances and modern star places"
            more = {}
            if common:
                name += ", less a common excess"
                more = {
                    "common_excess_arcsec": shown(excess, 1),
                    "common_excess_error_arcsec": shown(errors[2], 1),
                }
            lines.append(
                place_line(
                    name,
                    "",
                    angles(found),
                    angles(tilted(target, tilt)),
                    east_error_arcsec=shown(errors[0], 1),
                    north_error_arcsec=shown(errors[1], 1),
                    rms_of_distances_arcsec=shown(rms(left), 2),
                    ascension_arcsec=shown(west, 1),
                    declination_arcsec=shown(up, 1),
                    **more,
                )
            )
            kept[name] = dict(zip([row["star"] for row in used], left, strict=True))
    return lines, kept["from the nine distances and modern star places"], extras


def altitude_records(rows):
    """Each meridian altitude with the altitude of the pole it gives."""
    lines = []
    for row in rows:
        height = exact(row["altitude_arcseconds_exact"])
        line = {
            "kind": row["kind"],
            "date": row["date"],
            "clock": row["clock"],
            "altitude": row["expression"],
            "altitude_degrees": shown(height, 5),
        }
        if row["kind"] != "pole":
            when = EPOCH
            if row["date"]:
                clock = hours(row["daypart"], float(Fraction(row["clock_seconds_exact"])))
                when = mm.jd_ut(date.fromisoformat(row["date"]), clock)
            polar = (90 - declination(REMNANT, when)) * 3600
            bent = float(bennett(height))
            pole = height * 3600 - bent + (-polar if "upper" in row["kind"] else polar)
            line.update(
                polar_distance_arcsec=shown(polar, 1),
                refraction_arcsec=shown(bent, 1),
                pole_altitude=dms(pole),
                pole_altitude_arcsec=shown(pole, 1),
            )
        lines.append(line)
    return lines


def table_records(rows, inputs):
    """Tycho's table of the distances a parallax would give, beside its recomputation."""
    polar = 90 - exact(inputs["declination_arcseconds_exact"])
    lowest = exact(inputs["lowest_altitude_arcseconds_exact"])
    zenith = {"below": 90 - lowest, "above": 90 - (lowest + 2 * polar)}
    ascension = exact(inputs["right_ascension_arcseconds_exact"])
    pole = next(row for row in rows if row["star"] == "celestial pole")
    lines = []
    for row in rows:
        for column, (distance, radii, position) in SCENARIOS.items():
            printed = float(Fraction(row[f"{column}_arcseconds_exact"]))
            if row["star"] == "celestial pole":
                shift = parallax(radii, zenith[position])
                again = polar + shift if position == "below" else polar - shift
            else:
                # The page prints a complement for the pole star that its declination does not give.
                complement = (
                    exact(row["polar_distance_arcseconds_exact"])
                    if row["polar_distance_arcseconds_exact"]
                    else 90 - exact(row["declination_arcseconds_exact"])
                )
                again = side(
                    exact(pole[f"{column}_arcseconds_exact"]),
                    complement,
                    exact(row["right_ascension_arcseconds_exact"]) - ascension,
                )
            lines.append(
                {
                    "star": row["star"],
                    "designation": row["designation"],
                    "distance": distance,
                    "radii": radii,
                    "position": position,
                    "printed": dms(printed),
                    "printed_arcsec": shown(printed, 1),
                    "recomputed_arcsec": shown(again * 3600, 2),
                    "printed_minus_recomputed_arcsec": shown(printed - again * 3600, 1),
                }
            )
    return lines


def entry(quantity, value, unit, basis):
    return {"quantity": quantity, "value": value, "unit": unit, "basis": basis}


def summary_rows(own, lines, reference, places, extras, heights, table):
    mine = [line for line in lines if line["series"] == OWN]
    nine = [line for line in mine if line["star"] != "pole star"]
    gaps = [float(line["minus_modern_arcsec"]) for line in nine]
    worst = max(nine, key=lambda line: abs(float(line["minus_modern_arcsec"])))
    by_place = {line["place"]: line for line in places}
    fitted = by_place["from the nine distances and modern star places"]
    again = by_place["from the nine distances and his star places"]
    adopted = by_place["adopted place"]
    six = [line for line in places if line["place"].startswith("determination ")]
    rows = [
        entry("distances in the table", len(nine), "count", "p. 344"),
        entry(
            "quotations of the nine distances",
            sum(int(row["repeats"]) for row in own if row["star"] != "pole star"),
            "count",
            "later rows that quote the same figure for the same star",
        ),
        entry("mean of the nine less modern", shown(float(np.mean(gaps)), 1), "arcsecond", ""),
        entry("rms of the nine less modern", shown(rms(gaps), 1), "arcsecond", ""),
        entry(
            "largest of the nine less modern",
            worst["minus_modern_arcsec"],
            "arcsecond",
            worst["designation"],
        ),
        entry(
            "pole star distance less modern",
            next(line for line in mine if line["star"] == "pole star")["minus_modern_arcsec"],
            "arcsecond",
            "p. " + str(next(row["printed_page"] for row in own if row["star"] == "pole star")),
        ),
        entry(
            "rms of the nine about the fitted place",
            fitted["rms_of_distances_arcsec"],
            "arcsecond",
            "modern star places",
        ),
    ]
    for name, line in (("fitted", fitted), ("adopted", adopted), ("recomputed", again)):
        basis = {
            "fitted": "nine distances and modern star places",
            "adopted": "p. 388, beside the remnant on the mean ecliptic of the close of 1572",
            "recomputed": "nine distances and his star places",
        }[name]
        rows += [
            entry(f"{name} place east of the remnant", line["east_arcsec"], "arcsecond", basis),
            entry(f"{name} place north of the remnant", line["north_arcsec"], "arcsecond", basis),
            entry(f"{name} place from the remnant", line["apart_arcsec"], "arcsecond", basis),
        ]
    for name, line in (("fitted", fitted), ("adopted", adopted)):
        basis = (
            "the same fit, east and north on the equator of the close of 1572"
            if name == "fitted"
            else "his right ascension and declination beside the remnant's mean place"
        )
        rows += [
            entry(
                f"{name} place east on the equator", line["ascension_arcsec"], "arcsecond", basis
            ),
            entry(
                f"{name} place north on the equator", line["declination_arcsec"], "arcsecond", basis
            ),
            entry(
                f"{name} place from the remnant on the equator",
                shown(
                    float(
                        np.hypot(float(line["ascension_arcsec"]), float(line["declination_arcsec"]))
                    ),
                    1,
                ),
                "arcsecond",
                basis,
            ),
        ]
    for count in ("nine", "ten"):
        plain = by_place[f"from the {count} distances and modern star places"]
        freed = by_place[f"from the {count} distances and modern star places, less a common excess"]
        rows += [
            entry(
                f"place from the {count} distances, from the remnant",
                plain["apart_arcsec"],
                "arcsecond",
                "",
            ),
            entry(
                f"rms of the {count} distances about their place",
                plain["rms_of_distances_arcsec"],
                "arcsecond",
                "",
            ),
            entry(
                f"common excess of the {count} distances",
                freed["common_excess_arcsec"],
                "arcsecond",
                "fitted with the place",
            ),
            entry(
                f"error of the common excess of the {count} distances",
                freed["common_excess_error_arcsec"],
                "arcsecond",
                "",
            ),
            entry(
                f"place from the {count} distances less a common excess, from the remnant",
                freed["apart_arcsec"],
                "arcsecond",
                "",
            ),
        ]
    rows += extras
    rows += [
        entry("error of the fitted place east", fitted["east_error_arcsec"], "arcsecond", ""),
        entry("error of the fitted place north", fitted["north_error_arcsec"], "arcsecond", ""),
        entry(
            "recomputed place east of the adopted",
            shown(float(again["east_arcsec"]) - float(adopted["east_arcsec"]), 1),
            "arcsecond",
            "",
        ),
        entry(
            "recomputed place north of the adopted",
            shown(float(again["north_arcsec"]) - float(adopted["north_arcsec"]), 1),
            "arcsecond",
            "",
        ),
        entry(
            "scatter of the six determinations east",
            shown(spread([float(line["east_arcsec"]) for line in six]), 1),
            "arcsecond",
            "standard deviation",
        ),
        entry(
            "scatter of the six determinations north",
            shown(spread([float(line["north_arcsec"]) for line in six]), 1),
            "arcsecond",
            "standard deviation",
        ),
    ]
    for field, name in (("east_arcsec", "east"), ("north_arcsec", "north")):
        values = [float(line[field]) for line in reference]
        rows += [
            entry(
                f"his nine star places {name} of modern, mean",
                shown(float(np.mean(values)), 1),
                "arcsecond",
                "p. 369, mean ecliptic of the close of 1572",
            ),
            entry(
                f"his nine star places {name} of modern, scatter",
                shown(spread(values), 1),
                "arcsecond",
                "standard deviation",
            ),
        ]

    upper = [line for line in heights if line["kind"] == "upper"]
    lower = [line for line in heights if line["kind"] == "lower"]
    sets = {}
    for name, found in (("upper", upper), ("lower", lower)):
        seen_at = [float(line["altitude_degrees"]) for line in found]
        poles = [float(line["pole_altitude_arcsec"]) for line in found]
        sets[name] = (seen_at, poles)
        rows += [
            entry(f"{name} culminations", len(found), "count", "p. 360"),
            entry(f"mean {name} altitude", dms(float(np.mean(seen_at)) * 3600), "", ""),
            entry(
                f"scatter of the {name} altitudes",
                shown(spread(seen_at) * 3600, 1),
                "arcsecond",
                "standard deviation",
            ),
            entry(
                f"pole altitude from the {name} culminations", dms(float(np.mean(poles))), "", ""
            ),
        ]
    high, low = float(np.mean(sets["upper"][0])), float(np.mean(sets["lower"][0]))
    lever = float(
        np.mean(np.cos(np.deg2rad(sets["lower"][0])))
        - np.mean(np.cos(np.deg2rad(sets["upper"][0])))
    )
    gap = float(np.mean(sets["upper"][1]) - np.mean(sets["lower"][1]))
    found = gap / lever
    doubt = float(np.hypot(error_of(sets["upper"][1]), error_of(sets["lower"][1]))) / lever
    bent = [
        float(np.mean([float(line["refraction_arcsec"]) for line in group]))
        for group in (upper, lower)
    ]
    polar = float(np.mean([float(line["polar_distance_arcsec"]) for line in upper + lower]))
    rows += [
        entry(
            "half the difference of the two altitudes",
            dms((high - low) * 1800),
            "",
            "the distance from the pole as the altitudes give it",
        ),
        entry(
            "modern distance of the remnant from the pole", dms(polar), "", "mean of the nine days"
        ),
        entry("refraction at the upper culmination", shown(bent[0], 1), "arcsecond", "Bennett"),
        entry("refraction at the lower culmination", shown(bent[1], 1), "arcsecond", "Bennett"),
        entry(
            "horizontal parallax from the altitudes",
            shown(found, 1),
            "arcsecond",
            "pole altitude above less pole altitude below, over the difference of the cosines",
        ),
        entry(
            "error of that parallax",
            shown(doubt, 1),
            "arcsecond",
            "from the scatter of the altitudes",
        ),
        entry(
            "horizontal parallax with a tenth more refraction",
            shown(found + 0.1 * (bent[1] - bent[0]) / lever, 1),
            "arcsecond",
            "",
        ),
        entry(
            "pole altitude with that parallax",
            dms(float(np.mean(sets["upper"][1])) + found * np.cos(np.deg2rad(high))),
            "",
            "",
        ),
        entry(
            "pole altitude with no parallax",
            dms(float(np.mean(sets["upper"][1]) + np.mean(sets["lower"][1])) / 2),
            "",
            "midway between the two, the star's distance from the pole left free",
        ),
        entry(
            "star nearer the pole than the remnant with no parallax",
            shown(-gap / 2, 1),
            "arcsecond",
            "half the gap between the two pole altitudes",
        ),
        entry(
            "error of that distance",
            shown(float(np.hypot(error_of(sets["upper"][1]), error_of(sets["lower"][1]))) / 2, 1),
            "arcsecond",
            "from the scatter of the altitudes",
        ),
        entry(
            "pole altitude in the book",
            next(line for line in heights if line["kind"] == "pole")["altitude"],
            "",
            "p. 364, from circumpolar stars without refraction",
        ),
    ]

    misses = [float(line["printed_minus_recomputed_arcsec"]) for line in table]
    worst = max(table, key=lambda line: abs(float(line["printed_minus_recomputed_arcsec"])))
    rows += [
        entry("figures of the table recomputed", len(table), "count", "pp. 430 and 436"),
        entry("rms of printed less recomputed", shown(rms(misses), 1), "arcsecond", ""),
        entry(
            "largest printed less recomputed",
            worst["printed_minus_recomputed_arcsec"],
            "arcsecond",
            f"{worst['star']}, {worst['distance']}, {worst['position']}",
        ),
    ]
    for distance, radii in (("the Moon's distance", 52), ("the Sun's distance", 1182)):
        swings = []
        for star in dict.fromkeys(
            line["star"] for line in table if line["star"] != "celestial pole"
        ):
            pair = {
                line["position"]: float(line["printed_arcsec"])
                for line in table
                if line["star"] == star and line["distance"] == distance
            }
            swings.append(abs(pair["above"] - pair["below"]))
        level = float(np.rad2deg(np.arcsin(1 / radii))) * 3600
        rows += [
            entry(f"parallax at the horizon at {distance}", dms(level), "", f"{radii} radii"),
            entry(f"least change of a distance at {distance}", dms(min(swings)), "", "p. 436"),
            entry(f"greatest change of a distance at {distance}", dms(max(swings)), "", "p. 436"),
            entry(
                f"greatest change for each arcsecond of parallax at {distance}",
                shown(max(swings) / level, 3),
                "",
                "",
            ),
        ]
    return rows


@functools.cache
def study():
    own, others = read("new-star-distances.csv"), read("new-star-series.csv")
    reference = read("new-star-stars.csv")
    inputs = read("new-star-places.csv")
    lines = distance_records(own, others)
    places, left, extras = place_records(inputs, reference, own)
    for line in lines:
        if line["series"] == OWN and line["star"] in left:
            line["minus_fitted_arcsec"] = shown(left[line["star"]], 2)
    star_lines = star_records(reference, own)
    heights = altitude_records(read("new-star-altitudes.csv"))
    (start,) = [row for row in inputs if row["kind"] == "table input"]
    table = table_records(read("new-star-table.csv"), start)
    summary = summary_rows(own, lines, star_lines, places, extras, heights, table)
    return {
        "distances": (DISTANCE_FIELDS, lines),
        "series": (SERIES_FIELDS, series_records(lines)),
        "stars": (STAR_FIELDS, star_lines),
        "places": (PLACE_FIELDS, places),
        "altitudes": (ALTITUDE_FIELDS, heights),
        "table": (TABLE_FIELDS, table),
        "summary": (SUMMARY_FIELDS, summary),
    }


def write_tables(output):
    """Write every numerical output. Needs NumPy only."""
    tables = study()
    for name, (fields, rows) in tables.items():
        write_csv(output / f"new-star-{name}.csv", fields, rows)
    return tables


def plot(plt, output, tables):
    """Where the distances put the star, and each distance beside the modern one."""
    ink, quiet, blue, red, gold = "#263445", "#89939f", "#00699a", "#c8553d", "#b7791f"
    fig, (left, right) = plt.subplots(1, 2, figsize=(12.8, 5.6), layout="constrained")
    places = {line["place"]: line for line in tables["places"][1]}
    six = [line for name, line in places.items() if name.startswith("determination ")]
    left.axhline(0, color=quiet, lw=0.8, ls="--")
    left.axvline(0, color=quiet, lw=0.8, ls="--")
    left.plot(0, 0, "+", ms=13, mew=1.6, color=ink, label="Center of the remnant")
    left.plot(
        [float(line["east_arcsec"]) / 60 for line in six],
        [float(line["north_arcsec"]) / 60 for line in six],
        "o",
        ms=6.5,
        mfc=blue,
        mec="white",
        mew=0.8,
        label="Tycho's six determinations",
    )
    adopted = places["adopted place"]
    left.plot(
        float(adopted["east_arcsec"]) / 60,
        float(adopted["north_arcsec"]) / 60,
        "D",
        ms=7,
        mfc="none",
        mec=gold,
        mew=1.6,
        label="His adopted place",
    )
    fitted = places["from the nine distances and modern star places"]
    left.errorbar(
        float(fitted["east_arcsec"]) / 60,
        float(fitted["north_arcsec"]) / 60,
        xerr=float(fitted["east_error_arcsec"]) / 60,
        yerr=float(fitted["north_error_arcsec"]) / 60,
        fmt="s",
        ms=6.5,
        mfc=red,
        mec="white",
        mew=0.8,
        ecolor=red,
        elinewidth=1.2,
        capsize=3,
        label="His nine distances from modern star places",
    )
    left.set_aspect("equal", adjustable="datalim")
    left.set_xlabel("East along the ecliptic (arcminutes)")
    left.set_ylabel("North (arcminutes)")
    left.set_title(
        "The place of the new star about the remnant", loc="left", fontsize=11, color=ink
    )
    left.legend(frameon=False, fontsize=9, loc="best")

    lines = tables["distances"][1]
    order = [line["designation"] for line in lines if line["series"] == OWN]
    shown_series = (
        (OWN, "o", blue, blue, "Tycho, Progymnasmata"),
        ("Tycho, booklet of 1573", "D", "none", gold, "Tycho, booklet of 1573"),
        (
            "Tycho, log of May 10, 1573, smaller figure",
            "^",
            "none",
            gold,
            "Tycho, log of May 10, 1573, less the instrument's parallax",
        ),
        ("Hagecius, revised", "s", "none", red, "Hagecius, revised"),
        ("Digges", "x", quiet, quiet, "Digges"),
    )
    right.axhline(0, color=quiet, lw=0.8, ls="--")
    for name, marker, face, edge, label in shown_series:
        mine = [line for line in lines if line["series"] == name and line["designation"] in order]
        right.plot(
            [order.index(line["designation"]) for line in mine],
            [float(line["minus_modern_arcsec"]) / 60 for line in mine],
            marker,
            ms=7 if name == OWN else 6,
            mfc=face,
            mec="white" if name == OWN else edge,
            mew=0.8 if name == OWN else 1.3,
            ls="none",
            label=label,
            zorder=3 if name == OWN else 2,
        )
    right.set_xticks(range(len(order)))
    right.set_xticklabels(order, rotation=30, ha="right")
    right.set_ylabel("Distance from the new star minus the modern one (arcminutes)")
    right.set_title("Each distance beside the modern one", loc="left", fontsize=11, color=ink)
    right.legend(frameon=False, fontsize=9, loc="best")
    for axis in (left, right):
        axis.spines[["top", "right"]].set_visible(False)
        axis.tick_params(colors=ink, labelsize=9)
        axis.grid(color="#e3e6ea", lw=0.6)
    fig.savefig(output / "new-star.png", dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tables-only", action="store_true", help="skip the figure")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    tables = write_tables(args.output)
    summary = {row["quantity"]: row["value"] for row in tables["summary"][1]}
    print(
        f"nine distances rms {summary['rms of the nine less modern']}″ from modern; fitted place "
        f"{summary['fitted place from the remnant']}″ and adopted place "
        f"{summary['adopted place from the remnant']}″ from the remnant; parallax from the "
        f"altitudes {summary['horizontal parallax from the altitudes']}″ ± "
        f"{summary['error of that parallax']}″"
    )
    if args.tables_only:
        return
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plot(plt, args.output, tables)


if __name__ == "__main__":
    main()
