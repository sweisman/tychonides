"""How much of an annual shift survives daily and seasonal errors at Hven?

The comparison starts with the five already selected series of log readings.
Star directions, precession and the solar calendar use historical tables.
"""

import argparse
from datetime import date
from fractions import Fraction
from pathlib import Path

import numpy as np

from archive_angles import save
from bradley_refraction import factors
import longomontanus_sun as danica
import mars_parallax_log as log
import refraction_parallax as ref
import stellar_aberration as prior

SERIES = {
    "49669": ("revolving quadrant", "mural quadrant"),
    "65474": ("revolving quadrant", "Tychonic quadrant", "steel quadrant"),
}
RULES = ("none", "Tycho", "readings", "Flamsteed", "Bennett", "warm", "cold")


def sights():
    laws = ref.models()
    sun = danica.Theory(danica.items())
    for row in log.base.read("meridian-stars-reviewed.csv"):
        hip = row["hip"]
        if (
            row["instrument"] not in SERIES.get(hip, ())
            or row["site"] != "Hven"
            or row["kind"] != "altitude"
            or not row["date"]
        ):
            continue
        day = date.fromisoformat(row["date"])
        moment = log.mm.julian_day_number(day)
        solar = np.deg2rad(sun.longitude(moment - danica.EPOCH))
        sun_ra = np.arctan2(np.sin(solar) * np.cos(log.OBLIQUITY), np.cos(solar))
        lon, lat = log.tycho_places()[hip]
        year = 2000 + (moment - log.J2000) / 365.25
        x, y, z = log.ecliptic(lon + log.PRECESSION * (year - log.CATALOG_YEAR), lat)
        ra, dec = np.arctan2(y, x) % (2 * np.pi), np.arcsin(z)
        # Both stars have just the south upper transit above Hven's horizon.
        if row["culmination"] not in ("", "upper") or dec >= min(
            log.LATITUDE, np.pi / 2 - log.LATITUDE
        ):
            raise ValueError("Review the crossing for " + row["id"])
        hour = ra - sun_ra
        altitude = float(Fraction(row["arcseconds"])) / 3600
        baseline = 90 + np.rad2deg(dec - log.LATITUDE)
        yield dict(
            **{
                k: row[k]
                for k in ("id", "volume", "page", "date", "hip", "instrument", "arcseconds")
            },
            altitude_deg=altitude,
            ra_deg=np.rad2deg(ra),
            dec_deg=np.rad2deg(dec),
            sun_deg=np.rad2deg(solar),
            solar_hour=(12 * hour / np.pi + 12) % 24,
            daily_sin=np.sin(hour),
            daily_cos=np.cos(hour),
            factor=factors(ra, dec, solar)[0],
            residual=3600 * (altitude - baseline),
            air_scale=laws["Bennett"][0](baseline),
            **{name: laws[name][0](altitude) for name in RULES},
        )


def fit(rows, model, rule):
    """Eliminate each offset from the annual direction and observed angle together."""

    def col(name):
        return np.array([r[name] for r in rows])

    dates = col("date")
    groups = prior.indicators([(r["hip"], r["instrument"]) for r in rows])
    years = prior.indicators([d[:4] for d in dates])
    phase = np.deg2rad(col("sun_deg"))
    season = np.column_stack([np.sin(phase), np.cos(phase)])
    daily = np.column_stack([col("daily_sin"), col("daily_cos")])
    # The size of the annual air change is free even for the no-table trial.
    air = season * col("air_scale")[:, None]
    blocks = {"year": years, "season": season, "daily": daily, "air": air}
    terms = [] if model == "offsets" else model.split(" and ")
    design = np.column_stack([groups, *(blocks[term] for term in terms)])
    x = col("factor")
    y = col("residual") - col(rule)
    k, e, ss, rank = prior.slope(design, x, y)
    base = prior.slope(groups, x, y)[2]
    # How large a periodic zero or air change could mimic a *specified*
    # 20 arcsec pattern on this sampling? No residual heights enter that fit.
    mimic = np.linalg.lstsq(design, 20 * x, rcond=None)[0]
    size = {}
    index = groups.shape[1]
    for term in terms:
        n = blocks[term].shape[1]
        if term != "year":
            size[term] = np.linalg.norm(mimic[index : index + n])
        index += n
    deleted = []
    for d in sorted(set(dates)):
        keep = dates != d
        deleted.append(prior.slope(design[keep], x[keep], y[keep])[0])
    # Before adding the annual template, the residual includes the fitted
    # component along the residualized template, perpendicular to e.
    return dict(
        model=model,
        law=rule,
        rows=len(rows),
        dates=len(deleted),
        rank=int(rank),
        amplitude=k,
        date_se=np.std(deleted) * np.sqrt(len(deleted) - 1),
        omit_min=min(deleted),
        omit_max=max(deleted),
        fraction=ss / base,
        remaining_20_rms=20 * np.sqrt(ss / len(rows)),
        trial_daily_arcsec=size.get("daily"),
        trial_season_arcsec=size.get("season"),
        trial_air_fraction=size.get("air"),
        rms_without=np.sqrt((e @ e + k * k * ss) / len(rows)),
        rms_with=np.sqrt(e @ e / len(rows)),
    )


def write(out):
    rows = list(sights())
    save(out, "tycho-season-rows", rows)
    models = (
        "offsets",
        "year",
        "season",
        "daily",
        "air",
        "year and season",
        "year and daily",
        "year and air",
        "daily and season",
    )
    save(out, "tycho-season-fits", (fit(rows, m, r) for r in RULES for m in models))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    write(p.parse_args().output)
