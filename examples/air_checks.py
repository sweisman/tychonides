"""Check refraction using stars, printed reductions and paired Mars predictions.

Arcseconds throughout except heights in degrees. No ephemeris or fitted planet place.
"""

import argparse
from collections import defaultdict
from contextlib import closing
from datetime import date
from fractions import Fraction
from itertools import product
from pathlib import Path
import re
import sqlite3
from statistics import mean, median

import archive_angles as archive
import optical_records as records
import refraction_parallax as ref

COLATITUDE = 38 * 3600 + 31 * 60 + 22  # Airy, 1859 Introduction, p. lviii
RULES = ("none", "Tycho", "readings", "Flamsteed", "Bennett", "warm", "cold")
POLAR = (*RULES, "Greenwich")


def march(laws):
    rows = [
        r
        for r in records.sessions.selected("1587")
        if (r["night"], r["hip"], r["session"]) == ("1587-03-10", "69673", "toward setting")
    ]
    for scale in ("tycho", "x20"):
        for sight, vacuum, r in records.project_rays(rows, scale, RULES, laws):
            yield dict(
                **r,
                vacuum=vacuum,
                clock=sight["clock_seconds"],
                origin=sight["clock_origin"],
                scale=scale,
                air=r["net"] - r["parallax"],
                predicted=vacuum + r["net"],
            )


def omissions(rows, laws):
    for day in sorted({r["day"] for r in rows}):
        train = [r for r in rows if r["day"] != day]
        held = [r for r in rows if r["day"] == day]
        for name in RULES:
            law = (
                ref.empirical_law(train, laws["Tycho"][0]) if name == "readings" else laws[name][0]
            )
            expected = [
                ref.rl.declination_component(r["height"], ref.rl.LOG_DECLINATION, law(r["height"]))
                for r in held
            ]
            zero = mean(r["observed"] - x for r, x in zip(held, expected, strict=True))
            for r, x in zip(held, expected, strict=True):
                yield dict(
                    **r,
                    law=name,
                    expected=x,
                    difference=r["observed"] - x,
                    centered=r["observed"] - x - zero,
                )


def leo(laws):
    data = ref.dm.fp.settings(ref.sky.read("flamsteed-inputs.csv"))
    for line in range(25387, 25393):
        label, hip = (("Regulus", 49669), ("n (eta?)", 49583), ("gamma", 50583))[(line - 25387) % 3]
        r = data[line]
        epoch, epoch_id = data[25387 if line < 25390 else 25390]["comparison_epoch"]
        observed, obs_id = r["observed"]
        reduced, red_id = r["refracted"]
        row = dict(field="summary", day="1679-01-14", seconds=epoch, hip=hip, setting=line)
        for name in RULES:
            # Published changes go from apparent separation back to unrefracted.
            result = ref.dm.projection(row, "as directed", laws[name][0])
            yield dict(
                line=line,
                label=label,
                hip=hip,
                seconds=epoch,
                observed=observed,
                reduced=reduced,
                printed=reduced - observed,
                law=name,
                modeled=-result["refraction"],
                difference=reduced - observed + result["refraction"],
                epoch_id=epoch_id,
                observed_id=obs_id,
                reduced_id=red_id,
            )


def nearby_controls():
    """Screen the existing paired scales by recorded date, before assigning any star names."""
    rows = ref.optical.read_pairs()
    stars = [
        r for r in rows if r["instrument"] == "sextant" and r["body"] == "Fixed stars" and r["day"]
    ]
    for target in ("1679-01-14", "1681-03-09"):
        divisions = {
            r["degree"]
            for r in rows
            if r["day"] == target and r["body"] == "Mars" and r["instrument"] == "sextant"
        }
        for r in sorted(stars, key=lambda r: (r["day"], r["line"])):
            if r["day"][:7] != target[:7]:
                continue
            yield dict(
                target=target,
                days=(date.fromisoformat(r["day"]) - date.fromisoformat(target)).days,
                matches_degree=int(r["degree"] in divisions),
                **{
                    k: r[k]
                    for k in (
                        "day",
                        "claim",
                        "printed",
                        "line",
                        "degree",
                        "gap",
                        "diagonal_id",
                        "screw_arc_id",
                        "clock_id",
                    )
                },
            )


def solar(source, laws):
    """Keep incomplete fields in the audit. Never supply missing degrees by agreement."""
    rows = defaultdict(dict)
    for key, body, line, _, value, page, m in source:
        field = m["field"]
        if body == "Sun" and field in ("refraction", "observed_zd", "computed_zd"):
            if field in rows[line]:
                raise ValueError(f"Repeated solar field {field} on line {line}")
            rows[line][field] = (key, value, page, m["printed_scale"])
    for line, r in sorted(rows.items()):
        if "refraction" not in r:
            continue
        key, value, page, unit = r["refraction"]
        obs, z, _, obs_unit = r.get("observed_zd", (None,) * 4)
        comp, c, _, comp_unit = r.get("computed_zd", (None,) * 4)
        h = 90 - float(Fraction(z)) / 3600 if z and obs_unit == "degree_arcminute" else None
        lift = float(Fraction(value)) if value and unit == "arcminute" else None
        delta = None
        if h is not None and lift is not None and c and comp_unit == "degree_arcminute":
            delta = float(Fraction(c) - Fraction(z) - Fraction(value))
        eligible = h is not None and 4 <= h < 18 and lift is not None
        yield dict(
            line=line,
            page=page,
            observed_zd=z,
            obs_scale=obs_unit,
            computed_zd=c,
            comp_scale=comp_unit,
            printed=lift,
            height=h,
            arithmetic=delta,
            in_band=int(eligible),
            **{name: laws[name][0](h) if eligible else None for name in (*RULES, "solar")},
            observed_id=obs,
            computed_id=comp,
            refraction_id=key,
        )


def passages(events, laws):
    """Keep both signs. Positive z is south of zenith. S.P. is the lower passage."""
    groups = defaultdict(lambda: [[], []])
    for r in events:
        if r["source"] != "airy-greenwich-1859" or r["register"] != "circle":
            continue
        name = re.sub(r" S\. *P$", "", r["name"])
        groups[name][name != r["name"]].append(r)
    for name, (upper, lower) in sorted(groups.items()):
        if not upper or not lower:
            continue
        for kind, rows in (("upper", upper), ("lower", lower)):
            for r in sorted(rows, key=lambda r: (r["day"], r["event"])):
                v = {k: float(Fraction(val)) for k, val in r["values"].items() if val is not None}
                z = v["apparent_zd_south"]
                h = 90 - abs(z) / 3600
                npd = v.get("geocentric_npd")
                correction = None if npd is None else npd - COLATITUDE - z
                yield dict(
                    star=name,
                    kind=kind,
                    day=r["day"],
                    page=r["page"],
                    event=r["event"],
                    height=h,
                    z=z,
                    npd=npd,
                    to_mean=v.get("correction_to_mean_npd"),
                    printed=v.get("refraction"),
                    Greenwich=correction,
                    **{rule: (1 if z > 0 else -1) * laws[rule][0](h) for rule in RULES},
                    **{
                        field + "_id": r["ids"].get(field)
                        for field in (
                            "apparent_zd_south",
                            "geocentric_npd",
                            "refraction",
                            "correction_to_mean_npd",
                        )
                    },
                )


def stars(sights):
    groups = defaultdict(lambda: ([], []))
    for r in sights:
        groups[r["star"]][r["kind"] == "lower"].append(r)
    return sorted(groups.items())


def pairs(sights):
    """Short gaps. Compare two independent measurements before any annual reduction."""
    for star, (upper, lower) in stars(sights):
        for a, b in product(upper, lower):
            if abs((date.fromisoformat(a["day"]) - date.fromisoformat(b["day"])).days) > 1:
                continue
            raw = 2 * COLATITUDE + a["z"] + b["z"]
            yield dict(
                star=star,
                upper=a["day"],
                lower=b["day"],
                high_height=a["height"],
                low_height=b["height"],
                **{
                    rule: raw + a[rule] + b[rule]
                    if a[rule] is not None and b[rule] is not None
                    else None
                    for rule in POLAR
                },
                upper_id=a["event"],
                lower_id=b["event"],
            )


def annual(sights):
    """Same complete rows for every rule. Mean-place adjustment changes sign below pole."""
    for star, (upper, lower) in stars(sights):
        a, b = (
            [r for r in group if r["to_mean"] is not None and r["Greenwich"] is not None]
            for group in (upper, lower)
        )
        if not a or not b:
            continue
        for adjust in (0, 1):
            row = dict(
                star=star,
                adjust=adjust,
                upper=len(a),
                lower=len(b),
                low_height=median(r["height"] for r in b),
            )
            for rule in POLAR:
                high = median(r["z"] + r[rule] + adjust * r["to_mean"] for r in a)
                low = median(r["z"] + r[rule] - adjust * r["to_mean"] for r in b)
                row[rule] = 2 * COLATITUDE + high + low
            yield row


def summaries(paired, year, spica, sun, leo_rows, mars):
    """Summarize each test on its native observable. Never pool different experiments."""

    def result(test, metric, n, rule, value):
        return dict(test=test, metric=metric, n=n, rule=rule, arcsec=value)

    short = [r for r in paired if 4 <= r["low_height"] < 18]
    for rule in POLAR:
        by_star = defaultdict(list)
        for r in short:
            by_star[r["star"]].append(abs(r[rule]))
        yield result(
            "close dates",
            "median of star median absolute differences",
            len(by_star),
            rule,
            median(median(v) for v in by_star.values()),
        )
        for adjust in (0, 1):
            group = [r for r in year if r["adjust"] == adjust and 4 <= r["low_height"] < 18]
            yield result(
                ("year unadjusted", "year adjusted")[adjust],
                "median absolute difference",
                len(group),
                rule,
                median(abs(r[rule]) for r in group),
            )
        if rule == "Greenwich":
            continue
        held = [r for r in spica if r["law"] == rule]
        for col in ("difference", "centered"):
            yield result("Spica", "RMS " + col, len(held), rule, ref.rms([r[col] for r in held]))
        for scale in ("tycho", "x20"):
            group = [r for r in mars if r["law"] == rule and r["scale"] == scale]
            for col in ("parallax", "air", "net", "predicted", "measured"):
                yield result(
                    scale,
                    "mean " + col,
                    len(group),
                    rule,
                    mean(float(Fraction(r[col])) for r in group),
                )
        values = [r for r in leo_rows if r["law"] == rule]
        for a, b in zip(values[:3], values[3:], strict=True):
            yield result(
                a["label"], "morning minus evening correction", 2, rule, b["modeled"] - a["modeled"]
            )
    for rule in (*RULES, "solar"):
        for check in (False, True):
            group = [r for r in sun if r["in_band"] and (not check or r["arithmetic"] == 0)]
            yield result(
                "Sun checked" if check else "Sun",
                "median absolute difference",
                len(group),
                rule,
                median(abs(r["printed"] - r[rule]) for r in group),
            )


def write(out, events, source):
    laws = ref.models()
    sights = list(passages(events, laws))
    archive.save(out, "polar-sights", sights)
    archive.save(out, "sextant-controls", nearby_controls())
    tables = {
        "polar-pairs": list(pairs(sights)),
        "polar-year": list(annual(sights)),
        "spica-omissions": list(omissions(list(ref.spica()), laws)),
        "solar-reductions": list(solar(source, laws)),
        "leo-reductions": list(leo(laws)),
        "march-shifts": list(march(laws)),
    }
    for name, rows in tables.items():
        archive.save(out, name, rows)
    summary = summaries(
        paired=tables["polar-pairs"],
        year=tables["polar-year"],
        spica=tables["spica-omissions"],
        sun=tables["solar-reductions"],
        leo_rows=tables["leo-reductions"],
        mars=tables["march-shifts"],
    )
    archive.save(out, "air-checks", summary)


if __name__ == "__main__":
    import aberration_1859

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        events, _ = aberration_1859.read(db)
        write(args.output, events, archive.catalog(db, archive.FLAM, "1"))
