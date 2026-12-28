"""Evening-to-morning changes in Mars–star distances at Uraniborg and Greenwich.

Regenerate the comparison offline. With --catalog, also check the page 396
snapshot against the public SQLite catalog. Angles are in arcseconds.
The interval fields signal and reference are per 1″ of solar parallax.
"""

import argparse
import csv
import re
import sqlite3
from collections import defaultdict
from contextlib import closing
from datetime import date
from fractions import Fraction
from pathlib import Path

import numpy as np

import flamsteed_parallax as fp
import mars_parallax_1583 as early
import mars_parallax_1587 as sky
import mars_parallax_log as log
from hevelius_parallax import write
from mars_scale_geometry import orb

TABLE = Path(__file__).with_name("flamsteed-refraction.csv")
TRIAL = 8.79
TYCHO = sky.ARCSECONDS * np.arcsin(1 / 1150)


def select_table(path):
    """Keep the three catalog bindings and both printed occurrences of 65°."""
    cells = {}
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        for uid, loc, expression, value, quantity in db.execute(
            """SELECT id,locator,expression,value_exact,quantity FROM catalogue
               WHERE source_id=? AND printed_page=396 AND subject='Refraction'""",
            (fp.SOURCE,),
        ):
            match = re.fullmatch(r"Part I, tables p\. 396, line (\d+), column ([1-6])", loc)
            if not match:
                raise ValueError(loc)
            line, col = map(int, match.groups())
            kind = "zenith_distance" if col in (1, 4) else "refraction_angle"
            if (line, col) in cells or kind != quantity:
                raise ValueError(loc)
            cells[line, col] = uid, expression, value
    if len(cells) != 186:
        raise ValueError("Expected both panels of the 1698 table")
    # Munich copies, images 470 and 466. Keep the catalog field empty.
    scanned = {(24840, 6, "2[?]″"): "20", (24854, 3, "0[?]″"): "00"}
    result = []
    for line in range(24834, 24865):
        for col in (1, 4):
            z, m, s = (cells[line, c] for c in range(col, col + 3))
            witness = scanned.get((line, col + 2, s[1]), "")
            if bool(witness) != (s[2] is None):
                raise ValueError("Recheck the two queried seconds on p. 396")
            result.append(
                dict(
                    line=str(line),
                    first_column=str(col),
                    zd_id=z[0],
                    minutes_id=m[0],
                    seconds_id=s[0],
                    zd_arcsec=str(z[2]),
                    minutes_arcsec=str(m[2]),
                    seconds_expression=s[1],
                    seconds_arcsec=str(s[2]) if s[2] is not None else "",
                    witness_seconds=witness,
                )
            )
    return result


def read_table():
    with TABLE.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def flamsteed_table(rows):
    """Treat distance from the zenith as apparent and interpolate in altitude."""
    table = {}
    for row in rows:
        altitude = 90 - int(row["zd_arcsec"]) / 3600
        seconds = int(row["minutes_arcsec"]) + int(row["seconds_arcsec"] or row["witness_seconds"])
        if altitude in table and (altitude != 25 or table[altitude] != seconds):
            raise ValueError("Disagreement at the join of the panels")
        table[altitude] = seconds
    if len(rows) != 62 or len(table) != 61 or min(table) != 0 or max(table) != 90:
        raise ValueError("Incomplete refraction table")
    heights, values = zip(*sorted(table.items()), strict=True)
    return lambda seen: float(np.interp(seen, heights, values))


def endpoints(rows):
    """At most one pair of intact outer sessions per star and observing night."""
    groups = defaultdict(lambda: defaultdict(list))
    for r in rows:
        groups[r["night"], r["hip"]][r["session"]].append(r)
    for sessions in groups.values():
        panels = sorted(sessions.values(), key=lambda rs: min(map(early.into_night, rs)))
        if max(map(early.into_night, panels[0])) < 12 <= min(map(early.into_night, panels[-1])):
            yield from panels[0]
            yield from panels[-1]


def tycho_settings(campaign):
    for r in endpoints(r for r in log.readings(campaign) if not r["neighbor"]):
        yield dict(
            day=r["night"],
            star="HIP " + r["hip"],
            field="arc",
            setting=r["id"],
            hip=int(r["hip"]),
            seconds=early.into_night(r) * 3600,
            limb=0,
            value=float(Fraction(r["separation_arcseconds_exact"])),
        )


def place(day, seconds, greenwich, path):
    """Local apparent noon plus the clock, expressed at the tables' meridian."""
    meridian = log.mm.SITE_EAST_LONGITUDE / 360 if greenwich else 0
    moment = log.mm.julian_day_number(date.fromisoformat(day)) + seconds / 86400 + meridian
    return moment, log.lm.theories()[path].place(moment - log.ls.EPOCH)


def derby():
    # Nominal Greenwich midnight, for a distance ratio only. No star assignment.
    _, p = place("1672-09-26", 43200, True, "as directed")
    ratio = p["seen_distance"] / orb()
    return dict(
        ratio=ratio, solar_from_25=25 * ratio, mars_at_10=10 / ratio, mars_at_8_79=TRIAL / ratio
    )


def projection(r, path, air):
    """Tychonic directions and the response to one second of solar parallax."""
    greenwich = r["field"] != "arc"
    moment, p = place(r["day"], r["seconds"], greenwich, path)
    sun = log.ecliptic(p["sun"] + p["equinox"], 0)
    turn = np.arctan2(sun[1], sun[0]) + 2 * np.pi * r["seconds"] / 86400
    up = sky.unit(turn, np.deg2rad(51 + 28.6 / 60) if greenwich else log.LATITUDE)
    mars = log.ecliptic(p["longitude"], p["latitude"])
    lon, lat = log.tycho_places()[str(r["hip"])]
    year = 2000 + (moment - log.J2000) / 365.25
    star = log.ecliptic(lon + log.PRECESSION * (year - log.CATALOG_YEAR), lat)
    if min(star @ up, mars @ up) <= 0:
        raise ValueError(f"Review horizon at {r['setting']}")

    def seen(v):
        return sky.raised(v, up, air) if air else v

    apparent_star = seen(star)
    base = sky.angle(seen(mars), apparent_star)
    # Use the same projected distance convention as the scale study.
    parallax = orb() / p["seen_distance"]
    local = mars - up * np.sin(parallax / sky.ARCSECONDS)
    shift = sky.angle(seen(local / np.linalg.norm(local)), apparent_star) - base
    return dict(base=base, refraction=base - sky.angle(mars, star), shift=shift, parallax=parallax)


def comparisons():
    with fp.INPUTS.open(encoding="utf-8", newline="") as source:
        data = fp.settings(csv.DictReader(source))
    samples = {c: list(tycho_settings(c)) for c in log.CAMPAIGNS}
    greenwich = [r for r in fp.pointings(data) if r["body"] == "Mars"]
    both = {r["line"] for r in fp.paired_settings(greenwich)}
    samples["Greenwich"] = [dict(r, hip=fp.HIP[r["star"]]) for r in greenwich]
    for name, air in [
        ("Tycho", sky.tycho_table()),
        ("Flamsteed", flamsteed_table(read_table())),
        ("Bennett", sky.STANDARD),
        ("none", None),
    ]:
        for path in log.lm.LEAST:
            for campaign, settings in samples.items():
                groups = defaultdict(list)
                for r in settings:
                    groups[r["day"], r["star"], r["field"]].append(r)
                readings = (dict(r, **projection(r, path, air)) for r in settings)
                for pair in fp.intervals(readings):
                    members = groups[pair["day"], pair["star"], pair["field"]]
                    yield dict(
                        campaign=campaign,
                        path=path,
                        air_model=name,
                        **pair,
                        paired=int(all(r.get("line") in both for r in members)),
                        settings=" ".join(r["setting"] for r in members),
                    )


def scale(rows):
    """Common multiplier of the predicted shift at each epoch, signs retained."""
    x = np.array([r["signal"] for r in rows])
    y = np.array([r["remainder"] for r in rows])
    if x @ x < 1e-10:
        raise ValueError("Insufficient projected displacement")
    return float((x @ y) / (x @ x))


def omissions(rows):
    nights = sorted({r["day"] for r in rows})
    return {d: scale([r for r in rows if r["day"] != d]) for d in nights} if len(nights) > 1 else {}


def summarize(rows):
    x = np.array([r["signal"] for r in rows])
    y = np.array([r["remainder"] for r in rows])

    def rms(k):
        return np.sqrt(np.mean((y - k * x) ** 2))

    return dict(
        nights=len({r["day"] for r in rows}),
        pairs=len(rows),
        readings=sum(r["evening"] + r["morning"] for r in rows),
        solar=scale(rows),
        median_signal=np.median(abs(x * TRIAL)),
        median_error=np.median(abs(y - x * TRIAL)),
        rms_zero=rms(0),
        rms_8_79=rms(TRIAL),
        rms_ten=rms(10),
        max_ten_difference=max(abs(x * (10 - TRIAL))),
        rms_tycho=rms(TYCHO),
    )


def write_tables(output):
    intervals = list(comparisons())
    samples = defaultdict(list)
    for r in intervals:
        group = r["campaign"], r["field"], r["path"], r["air_model"]
        samples[group, "all"].append(r)
        if r["paired"]:
            samples[group, "paired"].append(r)
    fits, omitted = [], []
    for ((campaign, field, path, air), sample), rows in samples.items():
        key = dict(campaign=campaign, field=field, path=path, air_model=air, sample=sample)
        fits.append(dict(**key, **summarize(rows)))
        for day, k in omissions(rows).items():
            omitted.append(dict(**key, omitted=day, solar=k))
    output.mkdir(exist_ok=True, parents=True)
    for label, table in [("intervals", intervals), ("fits", fits), ("omissions", omitted)]:
        write(
            output / f"diurnal-mars-{label}.csv",
            [
                {k: f"{v:.6f}" if isinstance(v, (float, np.floating)) else v for k, v in r.items()}
                for r in table
            ],
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--catalog", type=Path)
    args = parser.parse_args()
    if args.catalog and select_table(args.catalog) != read_table():
        parser.error("Recheck the 1698 table against the catalog")
    write_tables(args.output)
    print("Derby at nominal midnight", derby())
