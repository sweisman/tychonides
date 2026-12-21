"""Diurnal parallax at Danzig. See docs/hevelius-parallax.md."""

import argparse
import csv
import hashlib
import json
import math
import re
import sqlite3
from collections import defaultdict
from contextlib import closing
from datetime import date
from fractions import Fraction
from pathlib import Path

import numpy as np

import mars_parallax_1587 as sky
import planetary_parallax_recovery as recovery
from solar_theory import equation_of_time

HERE = Path(__file__).resolve().parent
WORK = HERE.parent / "work/research/hevelius-parallax"
FIG = HERE.parent / "docs/figures"
SOURCE = "hevelius-machina-coelestis-vol2"
HASH = "dd25e348790a5ddede7a07a1713f958ed40620bf9809fbc3175aed55e9778d04"
BODY = re.compile(r"Mars|♂|Venus|♀", re.I)
ARC = sky.ARCSECONDS
TYCHO_AIR = sky.tycho_table()


def write(path, rows):
    rows = list(rows)
    with path.open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(
            f, fieldnames=dict.fromkeys(k for r in rows for k in r), lineterminator="\n"
        )
        w.writeheader()
        w.writerows(rows)


def read(path):
    with path.open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def inventory(path):
    with path.open("rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != HASH:
            raise ValueError("Requires Tychonides 1.4.12")
    WORK.mkdir(exist_ok=True, parents=True)
    rows = defaultdict(dict)
    mentions = []
    fixed = defaultdict(list)
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        dates = {}
        for key, raw in db.execute(
            "SELECT id,data_json FROM dates WHERE json_extract(data_json,'$.source_id')=?",
            (SOURCE,),
        ):
            m = json.loads(raw)
            try:
                dates[key] = date(m["year"], m["month"], m["day"]).isoformat()
            except (ValueError, KeyError, TypeError):
                continue
        q = """SELECT c.id,c.event_id,c.locator,c.subject,c.role,c.value_exact,q.scientific_metadata_json,c.printed_page
        FROM catalogue c join quantities q on c.id=q.id where c.source_id=? order by c.id"""
        for key, ev, loc, name, role, v, raw, page in db.execute(q, (SOURCE,)):
            m = json.loads(raw)
            field = m.get("field", "")
            ref = m.get("reference_object", m.get("reference_label", ""))
            body = BODY.search(name or "")
            reverse = BODY.search(ref or "")
            ds = m.get("source_date_claim_ids", [])
            d = dates.get(ds[0], "") if len(ds) == 1 else ""
            if field == "Hevelius" and role == "recorded_reading" and v and m.get("endpoint_lines"):
                line = int(re.search(r"line (\d+)", loc)[1])
                code = re.sub("[^A-Z]", "", m.get("printed_code", ""))
                fixed[tuple(m["endpoint_lines"])].append((line, key, float(Fraction(v)), code, d))
            if body or reverse:
                mentions.append(
                    dict(
                        id=key,
                        event=ev,
                        locator=loc,
                        name=name,
                        ref=ref,
                        field=field,
                        role=role,
                        date=d,
                        exact=v,
                        reverse=bool(reverse),
                    )
                )
            if m.get("register") not in ("journal", "journal_companion") or field not in (
                "instrument_angle",
                "portable_clock",
                "corrected_time",
            ):
                continue
            r = rows[ev]
            if field in r:
                raise ValueError(f"Ambiguous journal event {ev} for {field}")
            r[field] = float(Fraction(v)) if v else None
            r[field + "_id"] = key
            if field == "instrument_angle":
                r.update(
                    line=int(re.search(r"line (\d+)", loc)[1]),
                    book=3 if loc.startswith("Book III ") else 2,
                    page=page,
                    date=d,
                    subject=name,
                    ref=ref,
                    role=role,
                    kind=m["register"],
                    event=ev,
                    target=("Mars" if body[0].lower() in ("mars", "♂") else "Venus")
                    if body
                    else "",
                    instrument=m.get("instrument", m.get("instrument_label", "")),
                    parent=m.get("repeats_label_line"),
                    year_line=m.get("year_line"),
                    date_line=m.get("date_line"),
                )
    result = sorted((r for r in rows.values() if "line" in r), key=lambda r: r["line"])
    controls = []
    for entries in fixed.values():
        a, *rest = sorted(entries)
        if a[3] not in ("SO", "OO") or not a[4]:
            continue
        for b in rest:
            if b[0] == a[0] + 1 and b[3] in ("", a[3]) and b[4] == a[4]:
                controls.append(
                    dict(
                        first=a[1],
                        second=b[1],
                        instrument=a[3],
                        date=a[4],
                        delta=b[2] - a[2],
                        line=a[0],
                    )
                )
    write(WORK / "control.csv", controls)
    write(WORK / "mentions.csv", mentions)
    write(WORK / "journal.csv", result)
    return read(WORK / "journal.csv")


# Book III day headings and the weekday on the next line. AM stored separately.
DAYS = {
    "Mars": [
        "1657-11-14",
        "1659-10-20",
        "1659-11-12",
        "1666-03-22",
        "1670-07-28",
        "1670-10-13",
        "1670-12-05",
        "1672-11-27",
        "1674-10-03",
        "1677-03-30",
    ],
    "Venus": [
        "1657-11-19",
        "1660-11-10",
        "1660-11-13",
        "1662-03-21",
        "1662-03-22",
        "1662-03-23",
        "1662-09-06",
        "1670-02-27",
        "1670-03-30",
    ],
}
MORNING = {"1657-11-19", "1660-11-10", "1660-11-13", "1662-09-06"}
MERIDIAN = {81258, 81362}
EVENING = {
    81312,
    81313,
    81314,
    81319,
    81326,
    81332,
    81337,
    81338,
    81375,
    81378,
    81382,
    81386,
    81389,
    81393,
}
LAT = np.deg2rad(54 + 21 / 60 + 15 / 3600)
EAST = 18 + 38 / 60 + 54 / 3600
CACHE = HERE / "hevelius-positions.csv"


def midnight(day):
    return date.fromisoformat(day).toordinal() + 1721424.5


def instant(day, sec):
    jd = midnight(day) + (0 if day in MORNING else 0.5) + sec / 86400 - EAST / 360
    return jd - equation_of_time(jd)


def fetch():
    """Cache six-hour samples of geocentric ICRF astrometry from Horizons."""
    import subprocess
    import urllib.parse
    from mars_ephemeris import API, SETTINGS, numbers

    output = []
    for target, days in DAYS.items():
        epochs = sorted({midnight(d) + i / 4 for d in days for i in range(-1, 6)})
        for start in range(0, len(epochs), 35):
            part = epochs[start : start + 35]
            query = {
                **SETTINGS,
                "COMMAND": "'4'" if target == "Mars" else "'2'",
                "QUANTITIES": "'1,20'",
                "TLIST": "'" + " ".join(map(str, part)) + "'",
            }
            url = API + "?" + urllib.parse.urlencode(query)
            text = subprocess.check_output(["curl", "-fsSL", "--retry", "3", url], text=True)
            if "DE441" not in text or "$$SOE" not in text:
                raise ValueError(text[:400])
            found = [
                numbers(line)
                for line in text.split("$$SOE")[1].split("$$EOE")[0].splitlines()
                if line.strip()
            ]
            for jd, row in zip(part, found, strict=True):
                if len(row) != 5 or abs(row[0] - jd) > 1e-6:
                    raise ValueError(row)
                output.append(dict(target=target, jd=jd, ra=row[1], dec=row[2], au=row[3]))
    write(CACHE, output)


# Literal identifications for the audited Book III panels. Keep less secure
# traditional figure labels separate in the sensitivity experiment.
HIP = {
    "Regulus ♌": 49669,
    "the tail of ♌": 57632,
    "Arcturus": 69673,
    "Capella": 24608,
    "Procyon": 37279,
    "the Palilicium": 21421,
    "Markab of Pegasus": 113963,
    "the Bright Star ♈": 9884,
    "the second of ♈": 8903,
    "the right shoulder of Auriga": 28360,
    "Castor ♊": 36850,
    "the last one in the tail of Ursa Major": 67301,
    "Aquila": 97649,
    "the Bright Star of Aquila": 97649,
    "the mouth of Pegasus": 107315,
    "the head of Ophiuchus": 86032,
    "the northern horn of ♉": 25428,
    "Rigel of Orion": 24436,
    "the left shoulder of Orion": 25336,
    "the Heart of Hydra": 46390,
    "the bright foot of ♊": 31681,
    "Sirius": 32349,
    "Schedar of Cassiopeia": 3179,
    "Pollux ♊": 37826,
    "the bright side of Perseus": 15863,
    "the outermost one of the wing of Pegasus": 1067,
}
TENTATIVE = {8903, 28360, 97649, 107315, 31681, 15863, 1067}
STARS = {int(r["hip"]): r for r in read(HERE / "stellar-catalog-hipparcos.csv")}
CLOUD = {79647, 79648, 79651, 81445}
LOCAL = {
    ("1657-11-14", 9884): (77443, 77479),
    ("1670-07-28", 97649): (78982, 79030),
    ("1662-03-22", 21421): (81315, 81412),
}


def star(hip, jd):
    row = STARS[hip]
    a, d = np.deg2rad([float(row["ra_1991"]), float(row["dec_1991"])])
    u = sky.unit(a, d)
    e = np.array([-np.sin(a), np.cos(a), 0])
    dt = (jd - 2451545) / 365.25 + 8.75
    u = u + dt * (float(row["pm_ra"]) * e + float(row["pm_dec"]) * np.cross(u, e)) / (1000 * ARC)
    return sky.of_date(u, jd)


def up(jd):
    return sky.unit(sky.sidereal(jd, EAST), LAT)


def alt(u, z):
    return np.degrees(np.arcsin(u @ z))


def bend(u, z):
    return sky.raised(u, z, sky.STANDARD)


def time_shift(hip, jd, value):
    def at(t):
        z = up(t)
        return alt(bend(star(hip, t), z), z) * 3600

    rate = (at(jd + 1 / 86400) - at(jd - 1 / 86400)) / 2
    if abs(rate) < 2:
        return None
    t = jd
    for _ in range(4):
        t += (value - at(t)) / rate / 86400
    return (t - jd) * 86400


class Positions:
    def __init__(self):
        from scipy.interpolate import CubicSpline

        self.splines = {}
        for body, days in DAYS.items():
            for day in days:
                epochs, xyz = [], []
                for r in read(CACHE):
                    t = float(r["jd"]) - midnight(day)
                    if r["target"] == body and -0.25 <= t <= 1.25:
                        epochs.append(t)
                        xyz.append(
                            sky.unit(*np.deg2rad([float(r["ra"]), float(r["dec"])]))
                            * float(r["au"])
                        )
                assert len(epochs) == 7
                self.splines[body, day] = CubicSpline(epochs, xyz, extrapolate=False)

    def at(self, body, day, jd):
        v = self.splines[body, day](jd - midnight(day))
        au = np.linalg.norm(v)
        if not au > 0:
            raise ValueError((body, day, jd))
        return sky.of_date(v / au, jd), au

    def transit(self, day):
        t = midnight(day) + 0.58
        for _ in range(6):
            u, _ = self.at("Venus", day, t)
            ra = np.arctan2(u[1], u[0])
            t += math.remainder(ra - sky.sidereal(t, EAST), 2 * np.pi) / (2 * np.pi * 1.00274)
        return t

    def predict(self, body, day, jd, hip):
        z = up(jd)
        u, au = self.at(body, day, jd)
        ref = star(hip, jd) if hip else None

        def measure(p, air=sky.STANDARD):
            v = u - z * p / ARC
            v /= np.linalg.norm(v)
            if air:
                v = sky.raised(v, z, air)
            if hip:
                return sky.angle(v, sky.raised(ref, z, air) if air else ref)
            return alt(v, z) * 3600

        baseline = measure(0)
        x = (measure(30) - measure(-30)) / 60
        east = np.cross([0, 0, 1], u)
        east /= np.linalg.norm(east)

        def response(b):
            return (sky.angle(u + b / ARC, ref) - sky.angle(u - b / ARC, ref)) / 2 if hip else 0

        return dict(
            base=baseline,
            factor=x,
            air=baseline - measure(0, False),
            tycho_air=measure(0, TYCHO_AIR) - measure(0, False),
            modern=measure(ARC / sky.AU_IN_EARTH_RADII / au) - baseline,
            au=au,
            altitude=alt(u, z),
            star_alt=alt(ref, z) if hip else None,
            east=response(east),
            north=response(np.cross(u, east)),
        )


def panels(rows):
    groups = defaultdict(list)
    clock = []
    for r in rows:
        n = int(r["line"])
        if not (77460 <= n < 82200 and r["date"] in DAYS["Mars"] + DAYS["Venus"]):
            continue
        d = r["date"]
        if (n < 80242) != (d in DAYS["Mars"]):
            continue
        if not r["instrument_angle"]:
            continue
        if not r["portable_clock"] and n not in MERIDIAN:
            continue
        if not r["target"] and not r["ref"]:
            hip = HIP.get(r["subject"].split(",")[0].split(" for correcting")[0])
            if hip:
                t = instant(d, float(r["portable_clock"]))
                err = time_shift(hip, t, float(r["instrument_angle"]))
                if err is not None:
                    clock.append(
                        dict(
                            day=d,
                            line=n,
                            hip=hip,
                            id=r["instrument_angle_id"],
                            clock_id=r["portable_clock_id"],
                            time=t,
                            shift=err,
                            published=float(r["corrected_time"]) - float(r["portable_clock"])
                            if r["corrected_time"]
                            else None,
                            doubtful="doubtful" in r["subject"],
                        )
                    )
        if r["target"] and (r["ref"] in HIP or n in MERIDIAN | EVENING):
            groups[d].append(r)
    return clock, groups


def observations(rows, out):
    pos = Positions()
    clock, groups = panels(rows)
    write(out / "clocks.csv", clock)
    obs = []
    byline = {int(r["line"]): r for r in rows}
    for d, rr in sorted(groups.items()):
        anchors = sorted(
            (r for r in clock if r["day"] == d and not r["doubtful"]), key=lambda r: r["time"]
        )
        correction = np.median([r["shift"] for r in anchors]) if anchors else 0
        for r in rr:
            n = int(r["line"])
            hip = HIP.get(r["ref"], 0)
            mer = n in MERIDIAN
            name = r["target"]
            t = pos.transit(d) if mer else instant(d, float(r["portable_clock"]))
            printed = not mer and bool(r["corrected_time"])
            dt = float(r["corrected_time"]) - float(r["portable_clock"]) if printed else 0
            jd = t if mer else t + correction / 86400
            g = pos.predict(name, d, jd, hip)
            value = float(r["instrument_angle"])
            # II p. 618 explicitly marks the first Markab distance doubtful.
            # Match the two accounts without looking at their angles.
            witness = byline[45067] if n == 79647 else None
            if witness and (
                witness["date"],
                witness["portable_clock"],
                witness["ref"].removesuffix(", doubtful"),
            ) != (d, r["portable_clock"], r["ref"]):
                raise ValueError("Unresolved Book II Markab reading")

            def variant(delta, body=name, day=d, epoch=t, star_id=hip):
                return pos.predict(body, day, epoch + delta / 86400, star_id)

            raw = variant(0)
            corrected = variant(dt)
            adjusted = variant(0 if mer else correction + 60)
            local_clock = (
                np.interp(t, array(anchors, "time"), array(anchors, "shift"))
                if anchors and not mer
                else 0
            )
            variable = variant(local_clock)
            motion = None
            if (d, hip) in LOCAL:
                l, h = (byline[i] for i in LOCAL[d, hip])
                times = [instant(p["date"], float(p["portable_clock"])) for p in (l, h)]
                motion = (float(h["instrument_angle"]) - float(l["instrument_angle"])) / (
                    times[1] - times[0]
                )
            obs.append(
                dict(
                    day=d,
                    planet=name,
                    hip=hip,
                    page=r["page"],
                    line=n,
                    id=r["instrument_angle_id"],
                    instrument=r["instrument"],
                    clock_id=r["portable_clock_id"],
                    clock_s=None if mer else float(r["portable_clock"]),
                    role=r["role"],
                    alternate_id=witness["instrument_angle_id"] if witness else None,
                    alternate=float(witness["instrument_angle"]) if witness else None,
                    motion_before=l["instrument_angle_id"] if motion is not None else None,
                    motion_after=h["instrument_angle_id"] if motion is not None else None,
                    published_id=r["corrected_time_id"],
                    meridian=mer,
                    approx="about" in r["subject"],
                    cloud=n in CLOUD,
                    tentative=hip in TENTATIVE,
                    jd=jd,
                    clock_shift=0 if mer else correction,
                    anchors=len(anchors),
                    printed=printed,
                    **g,
                    observed=value,
                    res=value - g["base"],
                    raw=value - raw["base"],
                    raw_x=raw["factor"],
                    published=value - corrected["base"],
                    published_x=corrected["factor"],
                    later=value - adjusted["base"],
                    later_x=adjusted["factor"],
                    rate=motion,
                    variable=value - variable["base"],
                    variable_x=variable["factor"],
                    local_clock=local_clock,
                )
            )
    return obs


def screen(rows, out):
    # Only the systematic planet tables enter the fit. Link alternative
    # witnesses by observing circumstances, never by the size of the angle.
    by = defaultdict(list)

    def key(r):
        d = r["date"]
        if 20383 <= int(r["line"]) <= 20521 and d in ("1659-11-10", "1659-11-13"):
            d = "1660" + d[4:]
        ref = r["ref"].removesuffix(", doubtful")
        return d, r["target"], ref, r["portable_clock"]

    for r in rows:
        if r["book"] == "2" and r["target"] and r["date"] and r["portable_clock"] and r["ref"]:
            by[key(r)].append(r)
    candidates = []
    coverage = defaultdict(list)
    for r in rows:
        if not r["target"]:
            continue
        d, p, s, t = key(r)
        in_series = r["book"] == "3"
        if in_series and s and t and d and r["instrument_angle"]:
            coverage[p, d, r["ref"]].append(r)
        others = by.get(key(r), []) if r["book"] == "3" else []
        candidates.append(
            dict(
                id=r["instrument_angle_id"],
                book=r["book"],
                page=r["page"],
                target=p,
                claimed=r["date"],
                working=d,
                ref=s,
                clock=t,
                role=r["role"],
                possible_witnesses=" ".join(o["instrument_angle_id"] for o in others),
            )
        )
    write(out / "witnesses.csv", candidates)
    groups = []
    for (p, d, s), group in sorted(coverage.items()):
        times = [float(r["portable_clock"]) for r in group]
        groups.append(
            dict(
                planet=p,
                day=d,
                star=s,
                n=len(group),
                span=(max(times) - min(times)) / 60,
                hip=HIP.get(s),
                ids=" ".join(r["instrument_angle_id"] for r in group),
            )
        )
    write(out / "coverage.csv", groups)


def groupby(rows, key):
    result = defaultdict(list)
    for r in rows:
        result[key(r)].append(r)
    return result


def repeated(rows):
    by = groupby(rows, lambda r: (r["day"], r["hip"]))
    return [r for g in by.values() if np.ptp([q["clock_s"] for q in g]) >= 900 for r in g]


def array(a, k):
    return np.array([r[k] for r in a], float)


def columns(keys):
    return np.eye(len(set(keys)))[np.unique(keys, return_inverse=True)[1]]


def matrix(a, mode):
    night = columns([r["day"] for r in a])
    if mode in ("common", "split", "rate"):
        m = night
        if mode != "common":
            m = np.column_stack((m, array(a, "meridian")))
        if mode == "rate":
            m = np.column_stack((m, night * (array(a, "later") - array(a, "res"))[:, None]))
        return m
    pair = columns([r["day"] + str(r["hip"]) for r in a])
    if mode == "motion":
        t = array(a, "jd")
        return np.column_stack(
            (pair, pair * (t - pair @ ((pair.T @ t) / pair.sum(axis=0)))[:, None])
        )
    if mode == "field":
        return np.column_stack([night * array(a, k)[:, None] for k in ("east", "north")])
    if mode == "field zero":
        return np.column_stack((night, matrix(a, "field")))
    return pair


def slope(x, m):
    """Project off nuisance parameters and return the weights of the signed estimate."""
    u = x - m @ np.linalg.lstsq(m, x, rcond=1e-10)[0]
    if u @ u < 1e-14:
        return None
    return u / (u @ u)


def fit(label, a, mode="pair", field="res", xkey="factor"):
    x = array(a, xkey)
    m = matrix(a, mode)
    y = array(a, field)
    w = slope(x, m)
    base = dict(
        case=label,
        model=mode,
        n=len(a),
        days=len(set(r["day"] for r in a)),
        contrasts=len(a) - np.linalg.matrix_rank(m),
    )
    if w is None:
        return base

    def resid(v):
        return v - m @ np.linalg.lstsq(m, v, rcond=1e-10)[0]

    noise = resid(y - x * (w @ y))
    dated = x / array(a, "au")
    v = slope(dated, m)
    se = (
        np.linalg.norm(w) * np.linalg.norm(noise) / np.sqrt(base["contrasts"] - 1)
        if base["contrasts"] > 1
        else None
    )
    return dict(
        **base,
        K=w @ y,
        empirical_se=se,
        unit_error=np.linalg.norm(w),
        norm=np.linalg.norm(resid(x)),
        modern_equiv=w @ array(a, "modern"),
        historical_equiv=w @ (180 * dated),
        solar_scale=v @ y if v is not None else None,
        solar_unit_error=np.linalg.norm(v) if v is not None else None,
        rms=np.sqrt(np.mean(noise**2)),
        rms_zero=np.sqrt(np.mean(resid(y) ** 2)),
        rms_modern=np.sqrt(np.mean(resid(y - array(a, "modern")) ** 2)),
        rms_historical=np.sqrt(np.mean(resid(y - 180 * dated) ** 2)),
    )


SIGNALS = (0, 10, 30, 60, 100, 200, 300, 500, 800, 1200, 2000, 3000, 5000, 10000, 20000)


def simulations(label, a, mode, controls, clocks, seed):
    # The least-squares estimator is linear. A vectorized trial on readings
    # followed by projection is identical to refitting each offset and slope.
    rng = np.random.default_rng(seed)
    x = array(a, "factor")
    m = matrix(a, mode)
    w = slope(x, m)
    if w is None:
        return
    trial = 20000
    visit = columns(
        [f"{r['day']} {r['hip']} {int(((r['jd'] - midnight(r['day'])) * 96) + 1e-6)}" for r in a]
    )
    days = columns([r["day"] for r in a])
    sd = np.hypot(60 * np.linalg.norm(w), 30 * np.linalg.norm(visit.T @ w))
    for scenario in ["60+30", "repeat and clock", "drift"]:
        z = rng.normal(0, 60, (trial, len(a)))
        if scenario != "60+30":
            for i, r in enumerate(a):
                if r["hip"]:
                    sample = controls["OO" if r["day"] == "1672-11-27" else "SO"]
                    z[:, i] = rng.choice(sample, trial) * rng.choice([-1, 1], trial) / np.sqrt(2)
            # Refit the nightly median using residuals of stellar altitude clocks.
            timing = np.zeros((trial, len(a)))
            for day in days.T:
                j = np.flatnonzero(day)
                n = a[j[0]]["anchors"]
                if n:
                    err = np.median(
                        rng.choice(clocks, (trial, n)) * rng.choice([-1, 1], (trial, n)), axis=1
                    )
                else:
                    err = rng.normal(0, 600, trial)
                timing[:, j] = err[:, None]
            if scenario == "drift":
                t = array(a, "jd")
                epochs = days @ ((days.T @ t) / days.sum(axis=0))
                timing += (rng.normal(0, 60, (trial, days.shape[1])) @ days.T) * (t - epochs) * 24
                z += rng.normal(0, 0.1, (trial, 1)) * array(a, "air")
            timing[:, array(a, "meridian").astype(bool)] = 0
            z += timing * (array(a, "later") - array(a, "res")) / 60
        z += rng.normal(0, 30, (trial, visit.shape[1])) @ visit.T
        # Independent calibration and test sets. Quantile intervals allow
        # heavy-tailed controls without treating rare misprints as Gaussian.
        e = z @ w
        lo, hi = np.percentile(e[:10000], [2.5, 97.5])
        e = e[10000:]
        # use a fresh set of 10,000 draws for the evaluation
        if scenario == "60+30":
            lo, hi = -recovery.CRITICAL * sd, recovery.CRITICAL * sd

        def power(signal, noise=e, right=hi):
            return np.mean(noise + signal > right)

        fixed = 286 if a[0]["planet"] == "Mars" else ARC / 850
        k = w @ array(a, "res")
        dated = w @ (180 * x / array(a, "au"))
        modern = w @ array(a, "modern")
        summary = dict(
            case=label,
            scenario=scenario,
            trials=len(e),
            K=k,
            low=k - hi,
            high=k - lo,
            bias=np.mean(e),
            median_error=np.median(e),
            false_positive=np.mean((e < lo) | (e > hi)),
            false_if_baseline=np.mean(abs(e) > recovery.CRITICAL * sd),
            modern=power(modern),
            historical=power(dated),
            fixed=power(fixed),
            threshold80=hi - np.percentile(e, 20),
            threshold95=hi - np.percentile(e, 5),
        )
        if scenario == "60+30":
            summary.update(
                gaussian_sd=sd,
                threshold80=hi + sd * recovery.NORMAL.inv_cdf(0.80),
                threshold95=hi + sd * recovery.NORMAL.inv_cdf(0.95),
            )
        for signal in SIGNALS:
            yield dict(
                **summary,
                signal=signal,
                detection=power(signal),
                coverage=np.mean((e >= lo) & (e <= hi)),
            )


def testset(rows):
    experiments = {}
    for planet in DAYS:
        data = [r for r in rows if r["planet"] == planet and r["hip"]]
        a = repeated(data)
        clean = repeated([r for r in data if not r["cloud"]])
        experiments[planet] = clean, "pair"
        if planet == "Mars":
            experiments["Mars all"] = a, "pair"
            experiments["Mars cloud night"] = [r for r in a if r["day"] == "1672-11-27"], "pair"
        else:
            for season in ["1660-11", "1662-03"]:
                experiments[season] = [r for r in clean if r["day"].startswith(season)], "pair"
            for name in ("common", "split", "rate"):
                experiments["altitude " + name] = [r for r in rows if not r["hip"]], name
    return experiments


def fields(obs):
    # Fixed-star positions and a common local tangent-plane displacement,
    # with ordinary motion inside the session supplied by DE441.
    for (p, d), g in groupby(
        [r for r in obs if r["hip"] and not r["cloud"]], lambda r: (r["planet"], r["day"])
    ).items():
        m = matrix(g, "field")
        if len({r["hip"] for r in g}) < 2 or np.linalg.matrix_rank(m) < 2:
            continue
        y = array(g, "res")
        b = np.linalg.lstsq(m, y, rcond=None)[0]
        yield dict(
            planet=p,
            date=d,
            n=len(g),
            directions=len(set(r["hip"] for r in g)),
            condition=np.linalg.cond(m),
            east=b[0],
            north=b[1],
            rms=np.sqrt(np.mean((y - m @ b) ** 2)),
        )


def assess(obs, out):
    fits = []
    simulations_out = []
    predictions = []
    controls = {
        k: array(g, "delta")
        for k, g in groupby(read(WORK / "control.csv"), lambda r: r["instrument"]).items()
    }
    scatter = []
    for g in groupby(
        [r for r in read(WORK / "clocks.csv") if r["doubtful"] == "False"], lambda r: r["day"]
    ).values():
        if len(g) > 1:
            shifts = array(g, "shift")
            scatter.extend(shifts - np.median(shifts))
    cases = testset(obs)
    for seed, (label, (a, model)) in enumerate(cases.items(), 1672):
        fits.append(fit(label, a, model))
        simulations_out.extend(simulations(label, a, model, controls, scatter, seed))
        if label not in ("Mars", "Venus", "Mars all", "altitude common", "altitude split"):
            continue
        for name in ("raw", "published", "variable", "later"):
            fits.append(fit(label + " " + name, a, model, name, name + "_x"))
        for name in ("no air", "tycho air", "extra air", "limb", "phase"):

            def adjusted(r, case=name):
                if case == "no air":
                    return r["res"] + r["air"]
                if case == "tycho air":
                    return r["res"] + r["air"] - r["tycho_air"]
                if case == "extra air":
                    return r["res"] - 0.1 * r["air"]
                # Bounds for a change in apparent center at high vs low altitude
                return r["res"] + (1 if case == "limb" else -1) * (
                    8.35 if r["planet"] == "Venus" else 4.68
                ) / r["au"] * (r["altitude"] < 30)

            fits.append(
                fit(
                    label + " " + name,
                    [dict(r, adjusted=adjusted(r)) for r in a],
                    model,
                    "adjusted",
                )
            )
        if label.startswith("altitude"):
            fits.append(fit(label + " precise", [r for r in a if not r["approx"]], model))
            for day, group in groupby(a, lambda r: r["day"]).items():
                fits.append(fit(label + " " + day, group, model))
            continue
        fits.append(fit(label + " free motion", a, "motion"))
        fits.append(
            fit(
                label + " first readings",
                repeated([r for r in a if r["role"] == "recorded_reading"]),
            )
        )
        for minutes in (20, 30):
            longer = [
                r
                for group in groupby(a, lambda r: (r["day"], r["hip"])).values()
                if np.ptp(array(group, "clock_s")) >= minutes * 60
                for r in group
            ]
            fits.append(fit(f"{label} {minutes} min", longer))
        fits.append(fit(label + " secure names", [r for r in a if not r["tentative"]]))
        for floor in (10, 20):
            fits.append(
                fit(
                    f"{label} above {floor}",
                    repeated([r for r in a if min(r["altitude"], r["star_alt"]) >= floor]),
                )
            )
        fits.append(fit(label + " anchored", [r for r in a if r["anchors"]]))
        field = [
            r
            for r in obs
            if r["planet"] == a[0]["planet"]
            and r["hip"]
            and (label == "Mars all" or not r["cloud"])
        ]
        field = [
            r
            for group in groupby(field, lambda r: r["day"]).values()
            if len({q["hip"] for q in group}) >= 2
            for r in group
        ]
        for mode in ("field", "field zero"):
            fits.append(fit(label, field, mode))
        for key in ("day", "hip"):
            for k, test in groupby(a, lambda r, field=key: r[field]).items():
                train = [r for r in a if r[key] != k]
                b = fit(label, train)
                if "K" not in b:
                    continue
                y = array(test, "res")
                x = array(test, "factor")
                m = matrix(test, "pair")

                def rms(v, z=m):
                    e = v - z @ np.linalg.lstsq(z, v, rcond=None)[0]
                    return np.sqrt(np.mean(e**2))

                predictions.append(
                    dict(
                        case=label,
                        omit=key,
                        value=k,
                        K=b["K"],
                        null=rms(y),
                        transfer=rms(y - b["K"] * x),
                    )
                )
    for (d, _hip), g in groupby(
        [r for r in obs if r["rate"] is not None], lambda r: (r["day"], r["hip"])
    ).items():
        for r in g:
            r["local"] = r["observed"] - r["rate"] * (r["jd"] - g[0]["jd"]) - r["air"]
        fits.extend([fit(d + " JPL", g), fit(d + " local", g, field="local")])
    mars = cases["Mars all"][0]
    alternate = [dict(r, res=r["alternate"] - r["base"]) if r["alternate_id"] else r for r in mars]
    fits.append(fit("Mars Book II Markab", alternate))
    write(out / "fits.csv", fits)
    write(out / "prediction.csv", predictions)
    write(out / "fields.csv", fields(obs))
    write(out / "trials.csv", simulations_out)
    return fits, simulations_out


def venus_pairs(obs):
    """Transfer each raw high/low comparison to declination at fixed model azimuth."""
    pos = Positions()
    for day, g in groupby([r for r in obs if not r["hip"]], lambda r: r["day"]).items():
        (high,) = [r for r in g if r["meridian"]]

        def reduce(r, day=day):
            u, au = pos.at("Venus", day, r["jd"])
            z = up(r["jd"])
            h = np.arcsin(z @ u)
            horizontal = (u - (z @ u) * z) / np.cos(h)

            def dec(vector):
                return np.arcsin(vector[2] / np.linalg.norm(vector)) * ARC

            def shifted(p):
                return dec(u - p * z / ARC) - dec(u)

            angle = h + r["res"] / ARC
            return dict(
                observed_dec=dec(horizontal * np.cos(angle) + z * np.sin(angle)),
                no_parallax_dec=dec(u),
                factor_dec=(shifted(30) - shifted(-30)) / 60,
                modern_dec=shifted(ARC / sky.AU_IN_EARTH_RADII / au),
                scale_dec=shifted(180 / au),
            )

        start = reduce(high)
        for low in g:
            if low["meridian"]:
                continue
            end = reduce(low)
            diff = {key: end[key] - v for key, v in start.items()}
            yield dict(
                day=day,
                high=high["id"],
                low=low["id"],
                hours=(low["jd"] - high["jd"]) * 24,
                altitude_residual=low["res"] - high["res"],
                factor_alt=low["factor"] - high["factor"],
                modern_alt=low["modern"] - high["modern"],
                scale_alt=180 * (low["factor"] / low["au"] - high["factor"] / high["au"]),
                residual_dec=diff["observed_dec"] - diff["no_parallax_dec"],
                **diff,
            )


def tycho_trials():
    """Use the published Tycho designs, including both errors in a declination pair."""
    design, _ = recovery.study()
    rng = np.random.default_rng(15831590)
    for name, g in groupby(design, lambda r: r["campaign"]).items():
        venus = name.startswith("Venus")
        for free in [False, True] if venus else [True]:
            w = recovery.weights(array(g, "factor"), [r["offset"] for r in g] if free else None)
            shared = recovery.measure_weights(w, [r["setup"] for r in g])
            sd = np.hypot(60 * np.linalg.norm(w), 30 * np.linalg.norm(shared)) * (
                np.sqrt(2) if venus else 1
            )
            error = rng.normal(0, sd, 10000)
            hi = recovery.CRITICAL * sd
            label = "Tycho " + name + (" split" if venus and free else "")
            for signal in SIGNALS:
                yield dict(
                    case=label,
                    scenario="60+30",
                    trials=len(error),
                    bias=np.mean(error),
                    median_error=np.median(error),
                    false_positive=np.mean(abs(error) > hi),
                    modern=np.mean(error + w @ array(g, "dated_modern") > hi),
                    fixed=np.mean(error + w @ array(g, "historical_reference") > hi),
                    gaussian_sd=sd,
                    threshold80=hi + sd * recovery.NORMAL.inv_cdf(0.8),
                    threshold95=hi + sd * recovery.NORMAL.inv_cdf(0.95),
                    signal=signal,
                    detection=np.mean(error + signal > hi),
                    coverage=np.mean(abs(error) <= hi),
                )


def intervals(obs):
    """Report endpoint changes and the information from all timings in each group."""
    for planet, records in groupby(obs, lambda r: r["planet"]).items():
        sample = repeated([r for r in records if r["hip"]])
        for (day, hip), group in groupby(sample, lambda r: (r["day"], r["hip"])).items():
            timed = sorted(group, key=lambda r: r["clock_s"])
            a, b = timed[0], timed[-1]
            changes = {
                key: b[key] - a[key]
                for key in ("observed", "base", "air", "res", "factor", "modern")
            }
            x = array(timed, "factor")
            yield dict(
                planet=planet,
                day=day,
                hip=hip,
                n=len(timed),
                first=a["id"],
                last=b["id"],
                first_page=a["page"],
                last_page=b["page"],
                hours="morning" if day in MORNING else "evening",
                minutes=(b["clock_s"] - a["clock_s"]) / 60,
                cloud=any(r["cloud"] for r in timed),
                tentative=a["tentative"],
                **changes,
                scale=180 * (b["factor"] / b["au"] - a["factor"] / a["au"]),
                endpoint_K=changes["res"] / changes["factor"]
                if abs(changes["factor"]) > 1e-8
                else None,
                all_K=fit(day, timed).get("K"),
                factor_ss=np.sum((x - np.mean(x)) ** 2),
            )


def publish(obs, fits, trials):
    """Export only derived results, reviewed numbers and public catalog keys."""
    clean = {
        r["id"] for key, (g, mode) in testset(obs).items() if key in ("Mars", "Venus") for r in g
    }
    full = {r["id"] for r in testset(obs)["Mars all"][0]}

    def design():
        for r in obs:
            row = {k: v for k, v in r.items() if k not in ("line", "instrument", "rate", "local")}
            row["same_star"] = r["id"] in clean
            row["mars_including_cloud"] = r["id"] in full
            yield row

    for name, g in (
        ("design", design()),
        ("intervals", intervals(obs)),
        ("fits", fits),
        ("recovery", trials),
        ("venus", venus_pairs(obs)),
        ("fields", fields(obs)),
        ("holdout", read(WORK / "prediction.csv")),
        (
            "clocks",
            ({k: v for k, v in r.items() if k != "line"} for r in read(WORK / "clocks.csv")),
        ),
    ):
        write(FIG / f"hevelius-parallax-{name}.csv", g)


def plot(obs, trials):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import ScalarFormatter

    blue, red, purple, gold, ink = "#006b76", "#b34e28", "#65469c", "#b47700", "#213854"
    fig, axes = plt.subplots(2, 2, figsize=(10.7, 8.3), layout="constrained")
    mars, venus = axes[0]
    for ax in axes.flat:
        ax.spines[["right", "top"]].set_visible(False)
        ax.grid(axis="y", color="#dce3e9", lw=0.65)
        ax.set_axisbelow(True)
    for ax in (mars, venus):
        ax.axhline(0, color=ink, lw=0.9)
    for hip, label, color, marker in [
        (113963, "Markab", blue, "o"),
        (8903, "β Ari (proposed)", red, "s"),
    ]:
        g = [r for r in obs if r["day"] == "1672-11-27" and r["hip"] == hip]
        x = 1440 * (array(g, "jd") - g[0]["jd"])
        for k, style in [("res", "-"), ("modern", ":"), ("scaled", "--")]:
            y = array(g, k) if k != "scaled" else 180 * array(g, "factor") / array(g, "au")
            mars.plot(
                x,
                y - y[0],
                style,
                color=color,
                lw=1.7,
                marker=marker if k == "res" else None,
                label=label if k == "res" else None,
            )
    mars.set(
        title="Mars  ·  November 27, 1672",
        xlabel="Minutes since first distance to each star",
        ylabel="Change beyond ordinary motion (″)",
        ylim=(-390, 105),
    )
    mars.legend(loc="lower left", frameon=False, fontsize=9)
    for day, color, marker in [("1662-03-21", blue, "o"), ("1662-03-22", red, "s")]:
        g = [r for r in venus_pairs(obs) if r["day"] == day]
        x = array(g, "hours")
        venus.scatter(
            x,
            array(g, "altitude_residual"),
            marker=marker,
            color=color,
            s=30,
            label="March " + day[-2:],
        )
        for k, style in [("modern_alt", ":"), ("scale_alt", "--")]:
            venus.plot(x, array(g, k), style, color=color, lw=1.7)
    venus.set(
        title="Venus  ·  March 1662",
        xlabel="Hours after meridian transit",
        ylabel="Evening minus meridian residual (″)",
        ylim=(-560, 740),
    )
    venus.legend(loc="upper left", frameon=False, fontsize=9)
    for ax, series, title in [
        (
            axes[1, 0],
            [
                ("Tycho Mars 1582-83", "Tycho 1582–83"),
                ("Tycho Mars 1587", "Tycho 1587"),
                ("Mars all", "Hevelius including Nov. 27"),
                ("Mars", "Hevelius excluding Nov. 27"),
            ],
            "Mars distances",
        ),
        (
            axes[1, 1],
            [
                ("Tycho Venus 1590", "Tycho, known zero"),
                ("Tycho Venus 1590 split", "Tycho, free zero"),
                ("altitude common", "Hevelius, common zero"),
                ("altitude split", "Hevelius, split zero"),
                ("Venus", "Hevelius, stars"),
            ],
            "Venus altitudes and distances",
        ),
    ]:
        x = np.geomspace(10, 30000, 400)
        for (name, legend), color in zip(series, [ink, gold, red, blue, purple], strict=False):
            row = next(t for t in trials if t["case"] == name and t["scenario"] == "60+30")
            ax.semilogx(
                x,
                [recovery.NORMAL.cdf(p / row["gaussian_sd"] - recovery.CRITICAL) for p in x],
                color=color,
                label=legend,
                lw=2,
            )
            ax.scatter(row["threshold80"], 0.8, color=color, s=20)
        ax.axhline(0.8, color="0.55", lw=0.8, ls="--", zorder=0)
        ax.set(
            title=title,
            xlabel="Injected horizontal parallax (″, log scale)",
            ylim=(0, 1.02),
            xlim=(10, 30000),
            xticks=[10, 100, 1000, 10000],
        )
        ax.xaxis.set_major_formatter(ScalarFormatter())
        ax.legend(
            loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2, fontsize=8, frameon=False
        )
    axes[1, 0].set_ylabel("Probability of positive detection")
    fig.savefig(FIG / "hevelius-parallax.png", dpi=165)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument(
        "--figure", action="store_true", help="also write the public tables and figure"
    )
    parser.add_argument(
        "--refresh", action="store_true", help="replace the position cache from JPL Horizons"
    )
    args = parser.parse_args()
    rows = inventory(args.catalog)
    screen(rows, WORK)
    if args.refresh:
        fetch()
    obs = observations(rows, WORK)
    write(WORK / "obs.csv", obs)
    fits, trials = assess(obs, WORK)
    trials.extend(tycho_trials())
    if args.figure:
        publish(obs, fits, trials)
        plot(obs, trials)
    for r in trials:
        if r["scenario"] == "60+30" and not r["signal"]:
            print(f"{r['case']:24} 80% at {r['threshold80']:8.1f} arcsec")


if __name__ == "__main__":
    main()
