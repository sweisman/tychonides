"""Recover both positions allowed by the Copenhagen star distances on 12 December 1610."""

import argparse
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np

from later_comets import CPH, jd, separation, unit
from mars_parallax_1587 import of_date, raised, sidereal, star_direction, tycho_table
from planetary_parallax import modern
from solar_theory import mean_elements
from stellar_catalogs import EPOCH, HERE, HIP, PLACES, read, write
from zero_point_extensions import hip_j2000

DATE = jd(1610, "1610-12-12", Fraction(50, 3))
STARS = (("Altair", "Aql", "3", "97649"), ("Markab", "Peg", "17", "113963"))
RADII = np.array([37 + 8.5 / 60, 36 + 13.25 / 60])
READING_IDS = {
    "Altair": "assertion-slongomontanus-astronomia-danica-e8dc8714e8046ed23c94",
    "Markab": "assertion-slongomontanus-astronomia-danica-3f346e72a1eaae7a3919",
}
PRINT_LON, PRINT_LAT = 317 + 56.5 / 60, 1 + 29 / 60
DISTANCE = 47 + 2 / 60
TABULAR_SUN = 270 + (42 + 1 / 3) / 60


def intersections(stars, radii):
    """Intersect the planes s·v = cos(radius) and the unit sphere."""
    s = np.asarray(stars)
    foot = s.T @ np.linalg.solve(s @ s.T, np.cos(np.radians(radii)))
    normal = np.cross(*s)
    offset = normal / np.linalg.norm(normal) * np.sqrt(1 - foot @ foot)
    return foot - offset, foot + offset


def angles(v):
    return np.degrees(np.arctan2(v[1], v[0])) % 360, np.degrees(np.arcsin(v[2]))


def to_ecliptic(v, epsilon):
    x, y, z = v
    c, s = np.cos(np.radians(epsilon)), np.sin(np.radians(epsilon))
    return np.array([x, c * y + s * z, c * z - s * y])


def danica_epoch():
    """Original pp. 219, 223–224. Mean terms, additive equation, and obliquity."""
    # Completed 1600 + nine years + eleven months + part of December.
    dec_fraction = (11 + (16 + 2 / 3) / 24) / 31
    mean = (54 * 3600 + 50 * 60 + 53) + (22 * 3600 + 7 * 60 + 34)
    mean += (7 * 60 + 28) + 46 + 4 * dec_fraction
    anomaly = (36 + (37 + 1 / 12) / 60) + 160 + 54 / 60 + (330 + 30 * dec_fraction) / 3600
    equation = np.interp(anomaly, [197, 198], [8 * 60, 8 * 60 + 27])
    excess = np.interp(anomaly, [197, 198], [31, 34])  # seconds above 23°31′07″
    catalogue_precession = 77 * 3600 + 6 * 60 + 10
    return (mean + equation - catalogue_precession) / 3600, excess


def places():
    historic = {(r["author"], r["constellation"], r["ordinal"]): r for r in read(PLACES)}
    hips = {r["hip"]: r for r in read(HIP)}
    advance, excess = danica_epoch()
    skies = {}
    for author in ("longomontanus", "brahe", "Hipparcos"):
        epsilon = 23 + 31 / 60 + (7 + excess) / 3600
        if author == "brahe":
            epsilon = 23 + 31.5 / 60
        elif author == "Hipparcos":
            epsilon = mean_elements(DATE)[2]
        stars = []
        for name, constellation, ordinal, hip in STARS:
            if author == "Hipparcos":
                v = of_date(star_direction(hip_j2000(hips[hip]), DATE), DATE)
                stars.append(to_ecliptic(v, epsilon))
                continue
            row = historic[author, constellation, ordinal]
            lon, lat = (float(Fraction(row[k])) for k in ("lon", "lat"))
            if author == "brahe":
                lon += 51 * (DATE - EPOCH) / 365.25 / 3600
            else:
                lon += advance
                # The two northern stars occupy southern signs. P. 224 prescribes
                # addition, reducing the excess by one second per minute first.
                if name == "Altair":
                    weight = np.interp(lon, [296, 297], [53 * 60 + 44, 53 * 60 + 16])
                else:
                    weight = np.interp(lon, [348, 349], [12 * 60 + 26, 11 * 60 + 25])
                lat += (excess * 59 / 60) * (weight / 3600) / 3600
            stars.append(unit(lon, lat))
        zenith = to_ecliptic(unit(np.degrees(sidereal(DATE, CPH)), 55 + 43 / 60), epsilon)
        skies[author] = stars, zenith
    return skies


def solar(lon, lat):
    """Keep the printed motion and vertical projections; test the longitude shortcut."""
    earlier = lon - 6.5 / 60
    simple = earlier - DISTANCE - 5 / 60
    delta = np.degrees(np.arccos(np.cos(np.radians(DISTANCE)) / np.cos(np.radians(lat))))
    spherical = earlier - delta - 5 / 60
    return dict(
        venus_1420_deg=earlier,
        apparent_sun_deg=earlier - DISTANCE,
        solar_longitude_deg=simple,
        solar_minus_table_arcmin=(simple - TABULAR_SUN) * 60,
        spherical_sun_deg=spherical,
        spherical_minus_table_arcmin=(spherical - TABULAR_SUN) * 60,
    )


def study():
    centers, solutions = [], []
    for author, (stars, up) in places().items():
        rules = [("Tycho stellar", tycho_table()), ("Bennett", modern)]
        if author == "Hipparcos":
            rules = [("Bennett", modern)]
        for air, rule in rules:
            seen = [raised(v, up, rule) for v in stars]
            for (name, *_, hip), v, w, radius in zip(STARS, stars, seen, RADII, strict=True):
                lon, lat = angles(w)
                centers.append(
                    dict(
                        catalog=author,
                        star_refraction=air,
                        star=name,
                        hip=hip,
                        reading_id=READING_IDS[name],
                        jd_ut=DATE,
                        star_lon_deg=lon,
                        star_lat_deg=lat,
                        star_airless_lon_deg=angles(v)[0],
                        star_airless_lat_deg=angles(v)[1],
                        airless_alt_deg=np.degrees(np.arcsin(v @ up)),
                        lift_arcmin=separation(v, w),
                        reading_deg=radius,
                        printed_north_minus_reading_arcmin=separation(w, unit(PRINT_LON, PRINT_LAT))
                        - 60 * radius,
                        reversed_sign_minus_reading_arcmin=separation(
                            w, unit(PRINT_LON, -PRINT_LAT)
                        )
                        - 60 * radius,
                    )
                )
            pair = sorted(
                intersections(seen, RADII), key=lambda p: abs(np.degrees(np.arcsin(p @ up)) - 15.5)
            )
            for branch, v in zip(("low", "high"), pair, strict=True):
                lon, lat = angles(v)
                altitude = np.degrees(np.arcsin(v @ up))
                reduction = solar(lon, lat) if branch == "low" else {}
                solutions.append(
                    dict(
                        catalog=author,
                        star_refraction=air,
                        branch=branch,
                        lon_deg=lon,
                        lat_deg=lat,
                        altitude_deg=altitude,
                        altair_distance_deg=separation(v, seen[0]) / 60,
                        markab_distance_deg=separation(v, seen[1]) / 60,
                        **reduction,
                    )
                )
    return centers, solutions


def rounding_range():
    """Corner sensitivity for four catalog coordinates and two measured distances."""
    stars, up = places()["longomontanus"]
    values = np.array([coord for v in stars for coord in angles(v)] + list(RADII))
    widths = np.array([0.5, 0.5, 0.5, 0.5, 0.25, 0.125]) / 60
    out = []
    for signs in product((-1, 1), repeat=6):
        a, b, c, d, r, s = values + signs * widths
        pair = intersections([unit(a, b), unit(c, d)], [r, s])
        out.append(angles(min(pair, key=lambda v: abs(np.degrees(np.arcsin(v @ up)) - 15.5))))
    return np.min(out, axis=0), np.max(out, axis=0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE.parent / "docs/figures")
    output = parser.parse_args().output
    for suffix, rows in zip(("stars", "solutions"), study(), strict=True):
        write(
            output / f"venus-1610-two-stars-{suffix}.csv",
            [{k: round(v, 8) if isinstance(v, float) else v for k, v in r.items()} for r in rows],
        )
    print("Low-branch coordinate extrema at rounding corners (degrees):", *rounding_range())
