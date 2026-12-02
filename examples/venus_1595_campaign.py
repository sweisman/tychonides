"""Recover Venus's morning places and test the 1595 station and elongation claims."""

import argparse
from datetime import date, timedelta
from itertools import product
from math import asin, cos, degrees, radians, sin
from pathlib import Path

from numpy.polynomial import Polynomial

from four_planets import place
from later_comets import jd, read, separation, unit, write
from longomontanus_mars import sun, table_days
from mars_opposition_reductions import ecliptic, ra_offset
from solar_theory import Model, inputs
from zero_point_select import TYCHO_OBLIQUITY, ascension

HERE = Path(__file__).parent
PREFIX = "venus-1595-campaign-"


def sexagesimal(expression):
    """Signed D:M:S in degrees, or H:M:S in hours."""
    major, minute, second = map(int, expression.lstrip("+-").split(":"))
    sign = -1 if expression.startswith("-") else 1
    return sign * (major + minute / 60 + second / 3600)


ALTAIR_RA = sexagesimal("292:44:20")
ALTAIR_DEC = sexagesimal("07:52:30")


def reduced(distance, declination, ref_ra, ref_dec):
    """The morning geometry puts Venus on the increasing-RA branch."""
    offset = ra_offset(distance, ref_dec, declination)
    ra = (ref_ra + offset) % 360
    longitude, latitude = ecliptic(ra, declination, TYCHO_OBLIQUITY)
    return offset, ra, longitude, latitude


def station():
    out = []
    for row in read(HERE / (PREFIX + "station.csv")):
        result = {}
        if row["distance"]:
            calculated = reduced(
                sexagesimal(row["distance"]),
                sexagesimal(row["venus_dec"]),
                sexagesimal(row["altair_ra"]),
                ALTAIR_DEC,
            )
        else:
            # The marginal revision prints a new RA without specifying its distance.
            calculated = (
                None,
                None,
                *ecliptic(
                    sexagesimal(row["printed_ra"]),
                    sexagesimal(row["venus_dec"]),
                    TYCHO_OBLIQUITY,
                ),
            )
        for name, value in zip(
            ("ra_offset", "ra", "longitude", "latitude"), calculated, strict=True
        ):
            result[name + "_deg"] = round(value, 6) if value is not None else ""
            result[name + "_minus_printed_arcsec"] = (
                round(3600 * (value - sexagesimal(row["printed_" + name])), 2)
                if value is not None
                else ""
            )
        out.append(row | result)
    return out


def station_fits(reductions):
    out = []
    for name, first, days in [
        ("five mornings", "first reduction", [7, 16, 17, 18, 20]),
        ("earlier March 7 reading", "earlier reading", [7, 16, 17, 18, 20]),
        ("revised March 7 reading", "revised declination", [7, 16, 17, 18, 20]),
        ("first three sampled mornings", "first reduction", [7, 16, 17]),
        ("first, lowest sampled, and last mornings", "first reduction", [7, 16, 20]),
    ]:
        times, longitudes = [], []
        for day in days:
            row = next(
                r
                for r in reductions
                if int(r["julian_date"][-2:]) == day
                and r["case"] == (first if day == 7 else "first reduction")
            )
            times.append(day + sexagesimal(row["clock"]) / 24)
            longitudes.append(sexagesimal(row["printed_longitude"]))
        curve = Polynomial.fit(times, longitudes, 2)
        vertex = float(curve.deriv().roots()[0])
        out.append(
            dict(
                case=name,
                days=" ".join(map(str, days)),
                julian_march_day=round(vertex, 4),
                longitude_deg=round(curve(vertex), 6),
                max_absolute_residual_arcmin=round(max(abs(curve(times) - longitudes)) * 60, 3),
            )
        )
    return out


def solar_distance(longitude, latitude, solar_longitude):
    return float(separation(unit(longitude, latitude), unit(solar_longitude, 0)) / 60)


def model_grid():
    out = []
    for start, end, hour in [
        (date(1595, 3, 7), date(1595, 3, 20), 5),
        (date(1595, 4, 3), date(1595, 5, 26), 3),
    ]:
        for n in range((end - start).days + 1):
            day = (start + timedelta(days=n)).isoformat()
            t = jd(1595, day, hour)
            lon, lat = place("Venus", t)
            solar = sun().longitude(table_days(t))
            out.append(
                dict(
                    julian_date=day,
                    local_hour=hour,
                    longitude_deg=round(lon, 6),
                    latitude_deg=round(lat, 6),
                    solar_longitude_deg=round(solar, 6),
                    elongation_deg=round(solar_distance(lon, lat, solar), 6),
                )
            )
    return out


def jupiter_ra(t):
    return ascension(*place("Jupiter", t), TYCHO_OBLIQUITY)


def branch_checks():
    """Test the unmarked May declination signs against the printed altitude."""
    out = []
    phi = radians(sexagesimal("55:54:45"))
    angles = read(HERE / (PREFIX + "angles.csv"))
    for day, clock, ref_hour_angle, ref_dec in [
        ("1595-05-21", "02:41:20", "-05:30:00", ALTAIR_DEC),
        ("1595-05-26", "03:20:40", "-61:51:00", -sexagesimal("00:59:00")),
    ]:
        row = next(r for r in angles if r["julian_date"] == day and r["clock"] == clock)
        for dec_sign, ra_sign in product((1, -1), repeat=2):
            dec = dec_sign * sexagesimal(row["venus_dec_1"])
            offset = ra_offset(sexagesimal(row["distance"]), ref_dec, dec)
            h = radians(sexagesimal(ref_hour_angle) - ra_sign * offset)
            height = degrees(
                asin(sin(phi) * sin(radians(dec)) + cos(phi) * cos(radians(dec)) * cos(h))
            )
            out.append(
                dict(
                    julian_date=day,
                    clock=clock,
                    reference=row["reference"],
                    reference_hour_angle=ref_hour_angle,
                    declination_sign=dec_sign,
                    ra_offset_sign=ra_sign,
                    altitude=row["altitude"],
                    calculated_altitude_deg=round(height, 4),
                )
            )
    return out


def spring():
    equinoxes, items = inputs()
    solar_model = Model(items, equinoxes)
    # XII, May 16 Jupiter entry. The declination is unsigned in this table.
    t16 = jd(1595, "1595-05-16", sexagesimal("02:40:50"))
    distance16 = sexagesimal("66:54:30")
    reference_shifts = [
        (
            ALTAIR_RA
            + ra_offset(distance16, ALTAIR_DEC, sign * sexagesimal("01:32:00"))
            - jupiter_ra(t16)
            + 180
        )
        % 360
        - 180
        for sign in (-1, 1)
    ]
    out = []
    for row in read(HERE / (PREFIX + "angles.csv")):
        for sight in ("venus_dec_1", "venus_dec_2"):
            if not row[sight]:
                continue
            t = jd(1595, row["julian_date"], sexagesimal(row["corrected_clock"] or row["clock"]))
            slon = solar_model.longitude(t)
            venus_dec = sexagesimal(row[sight])
            distance = sexagesimal(row["distance"])
            if row["reference"] == "Jupiter":
                ref_ra = jupiter_ra(t)
                # Both simultaneous Jupiter sights at 03:06, carried forward 15 minutes.
                ref_dec = -(sexagesimal("00:59:00") + sexagesimal("00:59:15")) / 2
            else:
                ref_ra, ref_dec = ALTAIR_RA, ALTAIR_DEC
            offset, ra, lon, lat = reduced(distance, venus_dec, ref_ra, ref_dec)
            elongation = solar_distance(lon, lat, slon)
            # A geometric sensitivity scale. Vary both raw angles in all four directions.
            perturbed = [
                reduced(distance + dx / 60, venus_dec + dy / 60, ref_ra, ref_dec)
                for dx, dy in product((-10, 10), repeat=2)
            ]
            alternatives = []
            if row["reference"] == "Jupiter":
                for shift in reference_shifts:
                    ll = ecliptic(ra + shift, venus_dec, TYCHO_OBLIQUITY)
                    alternatives.append(round(solar_distance(*ll, slon), 6))
            else:
                alternatives = ["", ""]
            out.append(
                dict(
                    julian_date=row["julian_date"],
                    clock=row["clock"],
                    sight=sight,
                    reference=row["reference"],
                    distance_id=row["distance_id"],
                    reference_ra_deg=round(ref_ra, 6),
                    reference_dec_deg=round(ref_dec, 6),
                    ra_offset_deg=round(offset, 6),
                    ra_deg=round(ra, 6),
                    longitude_deg=round(lon, 6),
                    latitude_deg=round(lat, 6),
                    solar_longitude_deg=round(slon, 6),
                    elongation_deg=round(elongation, 6),
                    max_elongation_change_for_10arcmin_each_arcmin=round(
                        max(
                            abs(solar_distance(x, y, slon) - elongation) * 60
                            for _, _, x, y in perturbed
                        ),
                        3,
                    ),
                    max_latitude_change_for_10arcmin_each_arcmin=round(
                        max(abs(y - lat) * 60 for _, _, _, y in perturbed), 3
                    ),
                    elongation_using_may16_south_jupiter_deg=alternatives[0],
                    elongation_using_may16_north_jupiter_deg=alternatives[1],
                )
            )
    return out


def study(output):
    reductions = station()
    for suffix, rows in [
        ("reductions", reductions),
        ("fits", station_fits(reductions)),
        ("places", spring()),
        ("model", model_grid()),
        ("branches", branch_checks()),
    ]:
        write(output / (PREFIX + suffix + ".csv"), rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE.parent / "docs/figures")
    args = parser.parse_args()
    study(args.output)
