"""The Venus distances and the 100-star equatorial table in Tycho's Progymnasmata."""

import argparse
import sqlite3
from fractions import Fraction
from pathlib import Path
from statistics import median

import numpy as np

import meridian_stars as meridian
import zero_point as zero
from mars_ephemeris import fetch
from mars_select import date_claim
from moon_parallax import refracted, sidereal
from refraction_logs import altitude_at
from star_distances_select import BOOK, NAMES
from stellar_catalogs import EPOCH, HERE, HIP, modern_place, read, write
from zero_point_select import hours

CACHE = HERE / "zero-point-venus-ephemeris.csv"
SITE = f"{zero.mm.SITE_EAST_LONGITUDE},{np.rad2deg(meridian.LATITUDE)},0"


def select(db):
    rows = []
    query = (
        "SELECT id,event_id,printed_page,reference_object,expression,value_exact FROM catalogue "
        "WHERE source_id=? AND printed_page BETWEEN 157 AND 192 AND subject='Venus' "
        "AND quantity='angular_separation' AND role='recorded_reading' ORDER BY printed_page,id"
    )
    for identifier, event, page, reference, expression, exact in db.execute(query, (BOOK,)):
        day, part, _, issue = date_claim(db, identifier)
        members = db.execute(
            "SELECT id,quantity,subject,value_exact FROM catalogue WHERE event_id=? "
            "AND quantity IN ('altitude','recorded_clock') AND status='exact'",
            (event,),
        ).fetchall()
        clocks = [(i, v) for i, q, _, v in members if q == "recorded_clock"]
        heights = {body: (i, v) for i, q, body, v in members if q == "altitude"}
        height_subject = "Venus or Spica" if "Venus or Spica" in heights else "Venus"
        jd = None
        if (
            not issue
            and day
            and len(clocks) == 1
            and part in ("after_noon", "before_noon", "morning", "after_midnight")
        ):
            jd = f"{zero.instant(day.isoformat(), hours(part, clocks[0][1])):.6f}"
        rows.append(
            dict(
                id=identifier,
                printed_page=page,
                date=day.isoformat() if day else "",
                reference=reference,
                clock_id=clocks[0][0] if len(clocks) == 1 else "",
                jd_ut=jd,
                expression=expression,
                distance_arcsec=exact,
                recorded_altitude_subject=height_subject,
                recorded_altitude_id=heights.get(height_subject, ("", ""))[0],
                recorded_altitude=heights.get(height_subject, ("", ""))[1],
                sun_altitude_id=heights.get("Sun", ("", ""))[0],
                sun_altitude=heights.get("Sun", ("", ""))[1],
            )
        )
    return rows


def airless(distance, h1, h2):
    """Remove refraction along the two vertical circles, preserving the measured azimuth difference."""
    d, a, b = np.deg2rad([distance, h1, h2])
    cosaz = (np.cos(d) - np.sin(a) * np.sin(b)) / (np.cos(a) * np.cos(b))
    if abs(cosaz) > 1:
        return None
    a, b = np.deg2rad([h - meridian.modern_refraction(h) / 3600 for h in (h1, h2)])
    return float(
        np.rad2deg(np.arccos(np.clip(np.sin(a) * np.sin(b) + np.cos(a) * np.cos(b) * cosaz, -1, 1)))
    )


def hip_j2000(row):
    east = float(row["pm_ra"]) * 8.75 / 3600000 / np.cos(np.deg2rad(float(row["dec_1991"])))
    return dict(
        ra_degrees=float(row["ra_1991"]) + east,
        dec_degrees=float(row["dec_1991"]) + float(row["pm_dec"]) * 8.75 / 3600000,
        pm_ra_mas_per_year=row["pm_ra"],
        pm_dec_mas_per_year=row["pm_dec"],
    )


def pole_angle(distance, dec1, dec2):
    """Unsigned difference in right ascension from the three sides of the polar triangle."""
    distance, a, b = np.deg2rad([distance, dec1, dec2])
    cosine = (np.cos(distance) - np.sin(a) * np.sin(b)) / (np.cos(a) * np.cos(b))
    return float(np.rad2deg(np.arccos(cosine))) if abs(cosine) <= 1 else None


def venus(rows, eph, modern):
    for row in rows:
        key = row["jd_ut"]
        reference = row["reference"]
        result = dict(
            row,
            modern_deg=None,
            raw_difference_arcmin=None,
            airless_difference_arcmin=None,
            altitude_basis="",
            alternative_airless_difference_arcmin=None,
            model_venus_ra=None,
            model_venus_dec=None,
            model_reference_ra=None,
            model_reference_dec=None,
        )
        if key and row["distance_arcsec"]:
            p = eph[key]
            direction = zero.base.unit(*np.deg2rad([float(p["venus_ra"]), float(p["venus_dec"])]))
            coordinates = None
            if reference.startswith("Sun"):
                coordinates = float(p["sun_ra"]), float(p["sun_dec"])
            else:
                hip = str(NAMES.get(reference, ""))
                if hip in modern:
                    star = hip_j2000(modern[hip])
                    # Apparent equatorial coordinates with nutation, matching Horizons quantity 2.
                    coordinates = (
                        zero.apparent_ascension(star, float(key)),
                        meridian.declination(star, float(key)),
                    )
            if coordinates is not None:
                target = zero.base.unit(*np.deg2rad(coordinates))
                sep = float(
                    np.rad2deg(
                        np.arctan2(np.linalg.norm(np.cross(direction, target)), direction @ target)
                    )
                )
                observed = float(Fraction(row["distance_arcsec"])) / 3600
                result.update(
                    modern_deg=sep,
                    raw_difference_arcmin=(observed - sep) * 60,
                    model_venus_ra=float(p["venus_ra"]),
                    model_venus_dec=float(p["venus_dec"]),
                    model_reference_ra=coordinates[0],
                    model_reference_dec=coordinates[1],
                )
                if row["recorded_altitude"]:
                    measured = float(Fraction(row["recorded_altitude"])) / 3600
                    if row["sun_altitude"] and reference.startswith("Sun"):
                        other = float(Fraction(row["sun_altitude"])) / 3600
                        result["altitude_basis"] = "both recorded"
                    else:
                        local = sidereal(float(key))
                        other = refracted(altitude_at(local - coordinates[0], coordinates[1]))[0]
                        result["altitude_basis"] = "recorded Venus and calculated star"
                        if row["recorded_altitude_subject"] == "Venus or Spica":
                            # The wording leaves the endpoint of the 19-degree height unsettled.
                            alternate = refracted(
                                altitude_at(local - float(p["venus_ra"]), float(p["venus_dec"]))
                            )[0]
                            alt_distance = airless(observed, measured, alternate)
                            if alt_distance is not None:
                                result["alternative_airless_difference_arcmin"] = (
                                    alt_distance - sep
                                ) * 60
                            result["altitude_basis"] = "conditional: height of Venus or Spica"
                    true = airless(observed, measured, other)
                    if true is not None:
                        result["airless_difference_arcmin"] = (true - sep) * 60
        yield result


def triangle_legs(samples, declinations):
    """Vary one printed operand at a time, keeping the modern east/west branch of each leg."""
    by_clock = {r["clock_id"]: r for r in samples}
    for r in declinations:
        sample = by_clock.get(r["clock_id"])
        if not sample or sample["modern_deg"] is None:
            continue
        day = sample["reference"].startswith("Sun")
        delta = float(zero.mm.wrapped(sample["model_venus_ra"] - sample["model_reference_ra"]))
        sign = np.sign(delta) if day else -np.sign(delta)
        observed = float(Fraction(sample["distance_arcsec"])) / 3600
        measured_dec = (
            float(Fraction(r["magnitude_arcsec"]))
            / 3600
            * (-1 if r["hemisphere"] == "south" else 1)
        )
        for label, correction in (
            ("as measured", None),
            ("standard air", "airless_difference_arcmin"),
            ("standard air, height of Spica", "alternative_airless_difference_arcmin"),
        ):
            if correction and sample[correction] is None:
                continue
            d = sample["modern_deg"] + sample[correction] / 60 if correction else observed
            a = pole_angle(d, sample["model_venus_dec"], sample["model_reference_dec"])
            b = pole_angle(d, measured_dec, sample["model_reference_dec"])
            yield dict(
                investigation=r["investigation"],
                observation=r["observation"],
                leg="day" if day else "night",
                distance_id=sample["id"],
                declination_id=r["id"],
                clock_id=r["clock_id"],
                declination_arcsec=r["magnitude_arcsec"],
                correction=label,
                distance_contribution_arcsec=round(sign * (a - abs(delta)) * 3600, 2)
                if a is not None
                else None,
                distance_and_declination_arcsec=round(sign * (b - abs(delta)) * 3600, 2)
                if b is not None
                else None,
            )


def equatorial(modern):
    for r in read(HERE / "zero-point-equatorial.csv"):
        star = (
            modern.get(r["hip"])
            if r["flag"] in ("1", "2") and r["hip"] not in ("32349", "37279", "36850")
            else None
        )
        ra = dec = None
        if star:
            _, _, a, d = modern_place(star, EPOCH)
            if r["right_ascension"]:
                ra = float(zero.mm.wrapped(float(Fraction(r["right_ascension"])) / 3600 - a)) * 60
            if r["hemisphere"] in ("B", "A") and r["declination"]:
                sign = 1 if r["hemisphere"] == "B" else -1
                dec = (sign * float(Fraction(r["declination"])) / 3600 - d) * 60
        yield dict(r, ra_difference_arcmin=ra, declination_difference_arcmin=dec)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("catalog", type=Path)
    p.add_argument("--ephemeris", action="store_true")
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    with sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True) as db:
        rows = select(db)
    dates = sorted({r["jd_ut"] for r in rows if r["jd_ut"]})
    if args.ephemeris:
        epochs = list(map(float, dates))
        sun = fetch(epochs, "10", "2", site=SITE, source="DE441")
        planet = fetch(epochs, "299", "2", site=SITE, source="DE441")
        write(
            CACHE,
            [
                dict(jd_ut=d, sun_ra=s[0], sun_dec=s[1], venus_ra=v[0], venus_dec=v[1])
                for d, s, v in zip(dates, sun, planet, strict=True)
            ],
        )
    eph = {r["jd_ut"]: r for r in read(CACHE)}
    modern = {r["hip"]: r for r in read(HIP)}
    samples = list(venus(rows, eph, modern))
    equat = list(equatorial(modern))
    for label, selected, cols in [
        (
            "Venus–Sun",
            [r for r in samples if r["reference"].startswith("Sun")],
            ["raw_difference_arcmin", "airless_difference_arcmin"],
        ),
        (
            "Venus–star",
            [r for r in samples if not r["reference"].startswith("Sun")],
            ["raw_difference_arcmin", "airless_difference_arcmin"],
        ),
        ("Equatorial catalog", equat, ["ra_difference_arcmin", "declination_difference_arcmin"]),
    ]:
        for col in cols:
            ns = [r[col] for r in selected if r[col] is not None]
            print(label, col, len(ns), "of", len(selected), "median", median(ns) if ns else None)
    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
        write(args.output / "zero-point-venus-distances.csv", samples)
        write(args.output / "zero-point-equatorial.csv", equat)
        declinations = read(HERE.parent / "docs/figures/zero-point-venus-declinations.csv")
        write(args.output / "zero-point-venus-legs.csv", list(triangle_legs(samples, declinations)))


if __name__ == "__main__":
    main()
