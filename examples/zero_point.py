"""Measure the zero point of Tycho's right ascensions against modern places.

    python examples/zero_point.py --output docs/figures

The study runs offline from files beside this script: the four inputs that
zero_point_select.py takes from the catalog, the Hipparcos places cached for
the study of star distances, and the DE441 positions of the Sun cached by
zero_point_ephemeris.py. It writes seven tables and one figure.

The rules, each fixed before any difference was looked at:

- Tycho reduces every result to the completed year 1585. A modern place is the
  mean place of that date: the Hipparcos place carried by its proper motion and
  precessed (IAU 1976) to noon of December 31, 1585, Julian.
- A printed difference of right ascension is recomputed from the declinations
  of the table of p. 204 and the distance the selection pairs with it. The
  modern difference is that of the two mean places. The same triangle is
  solved once more with the modern declinations and the modern distance less
  the least refraction of a distance, twice the refraction at 45 degrees times
  the tangent of half the distance.
- A clock is apparent time at Uraniborg on the date printed with it. Tycho's
  place of the Sun is compared with the apparent geocentric longitude of date
  of DE441 at that instant, and a place more than 10 minutes from it is set
  aside. Where the table of results reports another date for the same
  observation, the difference at that date is shown beside it and changes
  nothing else.
- The right ascension of the Sun that Tycho carries into a star is the one he
  prints, or, where he prints none, the one his place gives with his obliquity
  of 23 degrees 31 1/2 minutes. Its difference from DE441 is split into the
  part his place gives under the modern obliquity of date, the part his
  obliquity adds, and the rest.
- The star is seen at its apparent place, moved from its mean place by
  nutation and annual aberration. That movement is computed for each daytime
  observation.
- An investigation is accounted for only when every one of its daytime
  observations is kept. What is left of its difference from the modern place
  after the Sun's part and the movement of the star is its remainder.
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
from meridian_stars import error_of, kept_of, nutation, shown
from planetary_parallax import LATITUDE
from refraction_tables import bennett
from solar_theory import equation_of_time, mean_elements
from solstice_altitudes import write_csv
from star_distances import dms, least_refraction, separation
from zero_point_select import TYCHO_OBLIQUITY, ascension, hours

HERE = Path(__file__).resolve().parent
EPOCH = mm.jd_ut(date(1585, 12, 31), 12)  # The completed year 1585.
GATE_ARCSEC = 600.0  # A place of the Sun farther than 10 minutes from DE441 is set aside.
ARIES = "9884"  # The bright star of Aries in the Hipparcos catalog.
CIRCUITS = ("four", "six", "eight")
RESULT_FIELDS = [
    "investigation",
    "case",
    "primary_date",
    "reciprocal_date",
    "printed",
    "minus_adopted_arcsec",
    "minus_modern_arcsec",
]
STAR_FIELDS = [
    "hip",
    "designation",
    "name",
    "right_ascension",
    "tycho_right_ascension_degrees",
    "modern_right_ascension_degrees",
    "ascension_minus_modern_arcsec",
    "on_sky_arcsec",
    "declination",
    "tycho_declination_degrees",
    "modern_declination_degrees",
    "declination_minus_modern_arcsec",
    "meridian_altitude_degrees",
    "refraction_arcsec",
    "declination_less_refraction_arcsec",
]
CIRCUIT_FIELDS = [
    "circuit",
    "leg",
    "from",
    "to",
    "pair",
    "angle",
    "angle_degrees",
    "distance",
    "recomputed_degrees",
    "angle_minus_recomputed_arcsec",
    "other_distance",
    "angle_minus_other_arcsec",
    "modern_degrees",
    "angle_minus_modern_arcsec",
    "modern_distance_degrees",
    "distance_minus_modern_arcsec",
    "least_refraction_arcsec",
    "shortened_minus_modern_arcsec",
]
SUM_FIELDS = [
    "circuit",
    "legs",
    "printed_sum",
    "printed_sum_degrees",
    "printed_minus_circle_arcsec",
    "modern_sum_degrees",
    "shortened_sum_degrees",
    "shortened_minus_circle_arcsec",
    "rms_leg_arcsec",
]
SUN_FIELDS = [
    "investigation",
    "observation",
    "id",
    "printed_page",
    "julian_date",
    "clock",
    "jd_ut",
    "expression",
    "sign_from",
    "tycho_longitude_degrees",
    "de441_longitude_degrees",
    "longitude_minus_de441_arcsec",
    "status",
    "right_ascension_used",
    "used_from",
    "de441_right_ascension_degrees",
    "ascension_minus_de441_arcsec",
    "from_longitude_arcsec",
    "from_obliquity_arcsec",
    "from_rest_arcsec",
    "star_apparent_minus_mean_arcsec",
    "table_date",
    "at_table_date_arcsec",
]
INVESTIGATION_FIELDS = [
    "investigation",
    "case",
    "days",
    "printed",
    "minus_modern_arcsec",
    "sun_longitude_arcsec",
    "sun_share_arcsec",
    "apparent_minus_mean_arcsec",
    "remainder_arcsec",
    "status",
]
SUMMARY_FIELDS = ["quantity", "value", "unit", "basis"]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


@functools.cache
def stars():
    return {row["hip"]: row for row in read("star-distances-catalog.csv")}


def exact(text):
    """Degrees from an exact count of arcseconds."""
    return float(Fraction(text)) / 3600


def arc(degrees):
    """Arcseconds of a difference of two directions around the circle."""
    return float(mm.wrapped(degrees)) * 3600


def mean_place(star, jd):
    """Right ascension and declination in degrees on the mean equator and equinox of a date."""
    seen = base.precession(jd) @ base.star_direction(star, jd)
    return float(np.rad2deg(np.arctan2(seen[1], seen[0])) % 360), float(
        np.rad2deg(np.arcsin(seen[2]))
    )


def apparent_ascension(star, jd):
    """Right ascension in degrees as seen: with annual aberration, from the equinox of date."""
    seen = base.of_date(base.star_direction(star, jd), jd)
    east, north = np.arctan2(seen[1], seen[0]), np.arcsin(seen[2])
    longitude, obliquity = nutation(jd)
    tilt = np.deg2rad(mean_elements(jd)[2])
    shift = longitude * (
        np.cos(tilt) + np.sin(tilt) * np.sin(east) * np.tan(north)
    ) - obliquity * np.cos(east) * np.tan(north)
    return float(np.rad2deg(east) % 360 + shift / 3600)


def true_obliquity(jd):
    """Obliquity of the ecliptic of date in degrees, with nutation."""
    return float(mean_elements(jd)[2] + nutation(jd)[1] / 3600)


def polar_angle(first, second, distance):
    """Degrees at the pole between two stars of given declinations and distance apart."""
    one, two, apart = (np.deg2rad(value) for value in (first, second, distance))
    cosine = (np.cos(apart) - np.sin(one) * np.sin(two)) / (np.cos(one) * np.cos(two))
    return float(np.rad2deg(np.arccos(np.clip(cosine, -1.0, 1.0))))


def instant(day, clock):
    """UT Julian date of an hour of apparent time at Uraniborg on a Julian date."""
    mean = mm.jd_ut(date.fromisoformat(day), clock)
    return float(mean - equation_of_time(mean))


def instants():
    """Every UT Julian date the study needs from the ephemeris."""
    wanted = set()
    for row in read("zero-point-sun.csv"):
        clock = hours(row["daypart"], row["clock_seconds"])
        wanted |= {f"{instant(day, clock):.6f}" for day in (row["julian_date"], row["table_date"])}
    return sorted(wanted)


def load_ephemeris():
    return {
        row["jd_ut"]: (float(row["longitude_degrees"]), float(row["latitude_degrees"]))
        for row in read("zero-point-ephemeris.csv")
    }


def result_records(rows, adopted, modern):
    """Each printed result against the adopted value and the modern mean place, in arcseconds."""
    lines = []
    for row in rows:
        value = float(Fraction(row["right_ascension_arcseconds_exact"]))
        lines.append(
            {
                "investigation": row["investigation"],
                "case": row["case"],
                "primary_date": row["primary_date"],
                "reciprocal_date": row["reciprocal_date"],
                "printed": row["expression"],
                "minus_adopted_arcsec": shown(value - adopted),
                "minus_modern_arcsec": shown(value - modern),
            }
        )
    return lines


def star_records(rows):
    """The nine reference stars of p. 204 against their mean places at the end of 1585."""
    latitude, lines = float(np.rad2deg(LATITUDE)), []
    for row in rows:
        east, north = mean_place(stars()[row["hip"]], EPOCH)
        ascension_, declination = (
            exact(row["right_ascension_arcseconds_exact"]),
            exact(row["declination_arcseconds_exact"]),
        )
        gap, height = arc(ascension_ - east), 90 - latitude + north
        lifted, above = float(bennett(height)), (declination - north) * 3600
        lines.append(
            {
                "hip": row["hip"],
                "designation": row["designation"],
                "name": row["name"],
                "right_ascension": row["right_ascension"],
                "tycho_right_ascension_degrees": f"{ascension_:.6f}",
                "modern_right_ascension_degrees": f"{east:.6f}",
                "ascension_minus_modern_arcsec": shown(gap),
                "on_sky_arcsec": shown(gap * np.cos(np.deg2rad(north))),
                "declination": row["declination"],
                "tycho_declination_degrees": f"{declination:.6f}",
                "modern_declination_degrees": f"{north:.6f}",
                "declination_minus_modern_arcsec": shown(above),
                "meridian_altitude_degrees": shown(height, 2),
                "refraction_arcsec": shown(lifted),
                "declination_less_refraction_arcsec": shown(above - lifted),
            }
        )
    return lines


def circuit_records(rows, places):
    """Each printed difference of right ascension, recomputed and against the modern one."""
    lines, sums = [], {circuit: [] for circuit in CIRCUITS}
    for row in rows:
        ends = (row["from_hip"], row["to_hip"])
        tycho = [exact(places[hip]["declination_arcseconds_exact"]) for hip in ends]
        modern_places = [mean_place(stars()[hip], EPOCH) for hip in ends]
        angle = exact(row["angle_arcseconds_exact"])
        recomputed = polar_angle(*tycho, exact(row["distance_arcseconds_exact"]))
        other = row["other_distance_arcseconds_exact"]
        east = (modern_places[1][0] - modern_places[0][0]) % 360
        modern = east if east < 180 else 360 - east
        apart = separation(*ends, EPOCH, apparent=False)
        least = least_refraction(apart)
        shortened = polar_angle(modern_places[0][1], modern_places[1][1], apart - least / 3600)
        sums[row["circuit"]].append(
            (Fraction(row["angle_arcseconds_exact"]), modern, shortened, (angle - modern) * 3600)
        )
        lines.append(
            {
                "circuit": row["circuit"],
                "leg": row["leg"],
                "from": row["from"],
                "to": row["to"],
                "pair": ", ".join(places[hip]["designation"] for hip in ends),
                "angle": row["angle"],
                "angle_degrees": f"{angle:.6f}",
                "distance": row["distance"],
                "recomputed_degrees": f"{recomputed:.6f}",
                "angle_minus_recomputed_arcsec": shown((angle - recomputed) * 3600),
                "other_distance": row["other_distance"],
                "angle_minus_other_arcsec": (
                    shown((angle - polar_angle(*tycho, exact(other))) * 3600) if other else ""
                ),
                "modern_degrees": f"{modern:.6f}",
                "angle_minus_modern_arcsec": shown((angle - modern) * 3600),
                "modern_distance_degrees": f"{apart:.6f}",
                "distance_minus_modern_arcsec": shown(
                    (exact(row["distance_arcseconds_exact"]) - apart) * 3600
                ),
                "least_refraction_arcsec": shown(least),
                "shortened_minus_modern_arcsec": shown((shortened - modern) * 3600),
            }
        )
    return lines, sum_records(sums)


def sum_records(sums):
    """Each circuit summed: as printed, by modern places, and with every distance shortened."""
    lines = []
    for circuit, legs in sums.items():
        printed = sum(leg[0] for leg in legs)
        shortened = sum(leg[2] for leg in legs)
        lines.append(
            {
                "circuit": circuit,
                "legs": len(legs),
                "printed_sum": dms(printed),
                "printed_sum_degrees": f"{float(printed) / 3600:.7f}",
                "printed_minus_circle_arcsec": shown(float(printed) - 1296000),
                "modern_sum_degrees": f"{sum(leg[1] for leg in legs):.7f}",
                "shortened_sum_degrees": f"{shortened:.7f}",
                "shortened_minus_circle_arcsec": shown((shortened - 360) * 3600),
                "rms_leg_arcsec": shown(float(np.sqrt(np.mean([leg[3] ** 2 for leg in legs])))),
            }
        )
    return lines


def sun_records(rows, ephemeris):
    """Tycho's place of the Sun at each daytime observation against DE441 at that instant."""
    star, lines = stars()[ARIES], []
    for row in rows:
        clock = hours(row["daypart"], row["clock_seconds"])
        jd = instant(row["julian_date"], clock)
        place = float(row["tycho_longitude_degrees"])
        longitude, latitude = ephemeris[f"{jd:.6f}"]
        tilt = true_obliquity(jd)
        modern = ascension(longitude, latitude, tilt)
        computed = ascension(place, 0.0, TYCHO_OBLIQUITY)
        under_modern = ascension(place, 0.0, tilt)
        printed = row["printed_right_ascension_arcseconds_exact"]
        used = exact(printed) if printed else computed
        gap, there = arc(place - longitude), ""
        if row["table_date"] != row["julian_date"]:
            other = ephemeris[f"{instant(row['table_date'], clock):.6f}"][0]
            there = shown(arc(place - other))
        lines.append(
            {
                "investigation": row["investigation"],
                "observation": row["observation"],
                "id": row["id"],
                "printed_page": row["printed_page"],
                "julian_date": row["julian_date"],
                "clock": row["clock"],
                "jd_ut": f"{jd:.6f}",
                "expression": row["expression"],
                "sign_from": row["sign_from"],
                "tycho_longitude_degrees": row["tycho_longitude_degrees"],
                "de441_longitude_degrees": f"{longitude:.7f}",
                "longitude_minus_de441_arcsec": shown(gap),
                "status": "kept" if abs(gap) <= GATE_ARCSEC else "set aside",
                "right_ascension_used": dms(used * 3600),
                "used_from": "printed" if printed else "his place and obliquity",
                "de441_right_ascension_degrees": f"{modern:.7f}",
                "ascension_minus_de441_arcsec": shown(arc(used - modern)),
                "from_longitude_arcsec": shown(arc(under_modern - modern)),
                "from_obliquity_arcsec": shown(arc(computed - under_modern)),
                "from_rest_arcsec": shown(arc(used - computed)) if printed else "",
                "star_apparent_minus_mean_arcsec": shown(
                    (apparent_ascension(star, jd) - mean_place(star, jd)[0]) * 3600
                ),
                "table_date": row["table_date"],
                "at_table_date_arcsec": there,
            }
        )
    return lines


def by_investigation(lines, field="ascension_minus_de441_arcsec"):
    """The mean of a difference over the days of each investigation that has kept them all."""
    found = {}
    for line in lines:
        found.setdefault(str(line["investigation"]), []).append(line)
    return {
        key: float(np.mean([float(line[field]) for line in group]))
        for key, group in found.items()
        if all(line["status"] == "kept" for line in group)
    }


def investigation_records(results, lines):
    """Each result's difference from the modern place, less the Sun's part and the star's shift."""
    share = by_investigation(lines)
    place = by_investigation(lines, "longitude_minus_de441_arcsec")
    seen = by_investigation(lines, "star_apparent_minus_mean_arcsec")
    found = []
    for row in results:
        key, gap = str(row["investigation"]), float(row["minus_modern_arcsec"])
        days = [line["julian_date"] for line in lines if str(line["investigation"]) == key]
        averaged = key in share
        found.append(
            {
                "investigation": key,
                "case": row["case"],
                "days": "; ".join(days),
                "printed": row["printed"],
                "minus_modern_arcsec": row["minus_modern_arcsec"],
                "sun_longitude_arcsec": shown(place[key]) if averaged else "",
                "sun_share_arcsec": shown(share[key]) if averaged else "",
                "apparent_minus_mean_arcsec": shown(seen[key]) if averaged else "",
                "remainder_arcsec": shown(gap - share[key] - seen[key]) if averaged else "",
                "status": "accounted" if averaged else "a day set aside",
            }
        )
    return found


def spread(values):
    return float(np.std(values, ddof=1))


def summary_rows(results, places, sums, lines, investigations, adopted, modern):
    """The headline figures of the study, one to a row."""
    rows = []

    def add(quantity, value, unit, basis):
        rows.append({"quantity": quantity, "value": value, "unit": unit, "basis": basis})

    def numbers(found, field):
        return [float(line[field]) for line in found if line[field] != ""]

    gaps = numbers(results, "minus_modern_arcsec")
    add("adopted right ascension", dms(adopted), "", "p. 204")
    add("modern mean right ascension", dms(modern), "", "Hipparcos at the end of 1585")
    add("adopted minus modern", shown(adopted - modern), "arcsec", "")
    add("results", len(results), "", "p. 193")
    add("mean of the results minus modern", shown(float(np.mean(gaps))), "arcsec", "")
    add("standard error of that mean", shown(error_of(gaps)), "arcsec", "")
    add("scatter of the results", shown(spread(gaps)), "arcsec", "standard deviation")
    add("lowest result minus modern", shown(min(gaps)), "arcsec", "")
    add("highest result minus modern", shown(max(gaps)), "arcsec", "")
    east = numbers(places, "ascension_minus_modern_arcsec")
    north = numbers(places, "declination_minus_modern_arcsec")
    others = [
        float(line["ascension_minus_modern_arcsec"]) - (adopted - modern)
        for line in places
        if line["hip"] != ARIES
    ]
    add("reference stars", len(places), "", "p. 204")
    add("mean right ascension minus modern", shown(float(np.mean(east))), "arcsec", "nine stars")
    add("standard error of that mean", shown(error_of(east)), "arcsec", "nine stars")
    add("scatter in right ascension", shown(spread(east)), "arcsec", "nine stars")
    add(
        "mean of the other eight against the bright star of Aries",
        shown(float(np.mean(others))),
        "arcsec",
        "right ascension less that of the bright star of Aries",
    )
    add("scatter of the other eight", shown(spread(others)), "arcsec", "")
    add("mean declination minus modern", shown(float(np.mean(north))), "arcsec", "nine stars")
    add("scatter in declination", shown(spread(north)), "arcsec", "nine stars")
    below = numbers(places, "declination_less_refraction_arcsec")
    add(
        "mean declination less refraction minus modern",
        shown(float(np.mean(below))),
        "arcsec",
        "refraction at each star's altitude on the meridian",
    )
    add("scatter of the same", shown(spread(below)), "arcsec", "nine stars")
    for line in sums:
        name = f"{line['circuit']}-star circuit"
        add(
            f"{name}: printed sum less the circle",
            line["printed_minus_circle_arcsec"],
            "arcsec",
            "",
        )
        add(
            f"{name}: sum with each distance shortened less the circle",
            line["shortened_minus_circle_arcsec"],
            "arcsec",
            "modern places, each distance less its least refraction",
        )
    kept = kept_of(lines)
    place = numbers(kept, "longitude_minus_de441_arcsec")
    add("daytime observations", len(lines), "", "pp. 157 to 192")
    add("daytime observations kept", len(kept), "", "within 10 minutes of DE441")
    add("mean place of the Sun minus DE441", shown(float(np.mean(place))), "arcsec", "kept days")
    add("scatter of the place of the Sun", shown(spread(place)), "arcsec", "kept days")
    add("lowest place of the Sun minus DE441", shown(min(place)), "arcsec", "kept days")
    add("highest place of the Sun minus DE441", shown(max(place)), "arcsec", "kept days")
    carried = numbers(kept, "ascension_minus_de441_arcsec")
    add("lowest part from the Sun on one day", shown(min(carried)), "arcsec", "kept days")
    add("highest part from the Sun on one day", shown(max(carried)), "arcsec", "kept days")
    done = [line for line in investigations if line["status"] == "accounted"]
    for count, name in ((1, "one day"), (2, "two days")):
        group = [line for line in done if len(line["days"].split("; ")) == count]
        left = numbers(group, "remainder_arcsec")
        add(f"investigations of {name} accounted for", len(group), "", "")
        add(
            f"mean part from the Sun, {name}",
            shown(float(np.mean(numbers(group, "sun_share_arcsec")))),
            "arcsec",
            "",
        )
        add(f"mean remainder, {name}", shown(float(np.mean(left))), "arcsec", "")
        add(f"scatter of the remainders, {name}", shown(spread(left)), "arcsec", "")
    whole = numbers(done, "minus_modern_arcsec")
    left = numbers(done, "remainder_arcsec")
    add("investigations accounted for", len(done), "", "every daytime observation kept")
    add("their mean minus modern", shown(float(np.mean(whole))), "arcsec", "")
    add("their scatter", shown(spread(whole)), "arcsec", "standard deviation")
    add(
        "mean part from the Sun",
        shown(float(np.mean(numbers(done, "sun_share_arcsec")))),
        "arcsec",
        "right ascension of the Sun minus DE441",
    )
    add(
        "mean shift of the star",
        shown(float(np.mean(numbers(done, "apparent_minus_mean_arcsec")))),
        "arcsec",
        "apparent minus mean place on the days observed",
    )
    add("mean remainder", shown(float(np.mean(left))), "arcsec", "")
    add("standard error of the mean remainder", shown(error_of(left)), "arcsec", "")
    add("scatter of the remainders", shown(spread(left)), "arcsec", "standard deviation")
    return rows


@functools.cache
def study():
    places = read("zero-point-stars.csv")
    by_hip = {row["hip"]: row for row in places}
    adopted = float(Fraction(by_hip[ARIES]["right_ascension_arcseconds_exact"]))
    modern = mean_place(stars()[ARIES], EPOCH)[0] * 3600
    results = result_records(read("zero-point-results.csv"), adopted, modern)
    reference = star_records(places)
    legs, sums = circuit_records(read("zero-point-circuits.csv"), by_hip)
    lines = sun_records(read("zero-point-sun.csv"), load_ephemeris())
    investigations = investigation_records(results, lines)
    summary = summary_rows(results, reference, sums, lines, investigations, adopted, modern)
    return {
        "results": (RESULT_FIELDS, results),
        "stars": (STAR_FIELDS, reference),
        "circuits": (CIRCUIT_FIELDS, legs),
        "sums": (SUM_FIELDS, sums),
        "sun": (SUN_FIELDS, lines),
        "investigations": (INVESTIGATION_FIELDS, investigations),
        "summary": (SUMMARY_FIELDS, summary),
    }


def write_tables(output):
    """Write every numerical output. Needs NumPy only."""
    tables = study()
    for name, (fields, rows) in tables.items():
        write_csv(output / f"zero-point-{name}.csv", fields, rows)
    return tables


def plot(plt, output, tables):
    """The fifteen results with what is left of each, and the nine reference stars."""
    ink, quiet, blue, red, gold = "#263445", "#89939f", "#00699a", "#c8553d", "#b7791f"
    fig, (left, right) = plt.subplots(1, 2, figsize=(12.8, 5.6), layout="constrained")
    found = tables["investigations"][1]
    summary = {row["quantity"]: row["value"] for row in tables["summary"][1]}
    left.axhline(0, color=quiet, lw=0.8, ls="--")
    left.axhline(float(summary["adopted minus modern"]), color=gold, lw=1.2, label="Adopted value")
    left.plot(
        [int(line["investigation"]) for line in found],
        [float(line["minus_modern_arcsec"]) for line in found],
        "o",
        ms=6.5,
        mfc=blue,
        mec="white",
        mew=0.8,
        label="Result as printed",
    )
    done = [line for line in found if line["status"] == "accounted"]
    left.plot(
        [int(line["investigation"]) for line in done],
        [float(line["remainder_arcsec"]) for line in done],
        "s",
        ms=5.5,
        mfc="none",
        mec=red,
        mew=1.2,
        label="Less the Sun's part and the star's shift",
    )
    left.set_xticks(range(1, len(found) + 1))
    left.set_xlabel("Investigation")
    left.set_ylabel("Right ascension minus the modern mean place (arcseconds)")
    left.set_title("The bright star of Aries, fifteen times", loc="left", fontsize=11, color=ink)
    left.legend(frameon=False, fontsize=9, loc="best")

    places = tables["stars"][1]
    spots = range(len(places))
    right.axhline(0, color=quiet, lw=0.8, ls="--")
    right.plot(
        spots,
        [float(line["ascension_minus_modern_arcsec"]) for line in places],
        "o",
        ms=6.5,
        mfc=blue,
        mec="white",
        mew=0.8,
        label="Right ascension",
    )
    right.plot(
        spots,
        [float(line["declination_minus_modern_arcsec"]) for line in places],
        "s",
        ms=5.5,
        mfc="none",
        mec=red,
        mew=1.2,
        label="Declination",
    )
    right.set_xticks(list(spots))
    right.set_xticklabels([line["designation"] for line in places], rotation=30, ha="right")
    right.set_ylabel("Tycho's place minus the modern mean place (arcseconds)")
    right.set_title("The nine reference stars", loc="left", fontsize=11, color=ink)
    right.legend(frameon=False, fontsize=9, loc="best")
    for axis in (left, right):
        axis.spines[["top", "right"]].set_visible(False)
        axis.tick_params(colors=ink, labelsize=9)
        axis.grid(axis="y", color="#e3e6ea", lw=0.6)
    fig.savefig(output / "zero-point.png", dpi=160)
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
        f"adopted {summary['adopted right ascension']}, {summary['adopted minus modern']}″ from "
        f"the modern mean place; {summary['results']} results scatter "
        f"{summary['scatter of the results']}″; nine stars "
        f"{summary['mean right ascension minus modern']}″ in the mean"
    )
    if args.tables_only:
        return
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plot(plt, args.output, tables)


if __name__ == "__main__":
    main()
