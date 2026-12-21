"""1859-only stellar aberration experiment. See docs/annual-motion-1859.md.

Run from the checkout with the analysis dependencies. Output belongs under work/.
"""

# ruff: noqa: RUF001
import argparse
from collections import Counter, defaultdict
from contextlib import closing
import csv
from datetime import date
from fractions import Fraction
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3

import astronomy as astro
import numpy as np

if __package__:
    from .observatories_1859 import FIELDS, GREENWICH, MAIN, NAMES, PARIS, compare
else:
    from observatories_1859 import FIELDS, GREENWICH, MAIN, NAMES, PARIS, compare

ROOT = Path(__file__).resolve().parents[1]
ARC = 180 * 3600 / math.pi
SPEED = 29.7889
YEAR = date(1859, 1, 1)
MONTHS = (5, 6, 7, 8, 11, 12)
CHANNELS = ("GT", "PT", "GC", "PC")
START = astro.Time.Make(1859, 1, 1, 0, 0, 0)
RAD = math.pi / 180
# Rounded medians from the 1859 Greenwich register, checked in observations().
GAMMA_DIRECTION = (268.3, 51.5)


def write(path, rows):
    rows = list(rows)
    if not rows:
        raise ValueError(f"No rows for {path}")
    with path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(
            out, fieldnames=dict.fromkeys(k for r in rows for k in r), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)


def read(db):
    dates = {}
    for key, raw in db.execute(
        "SELECT id,data_json FROM dates WHERE json_extract(data_json,'$.source_id') IN (?,?,?)",
        (GREENWICH, PARIS, MAIN),
    ):
        t = json.loads(raw)
        if t.get("year") == 1859 and t.get("month") and t.get("day"):
            dates[key] = date(1859, t["month"], t["day"]).isoformat()
    events = {}
    extras = []
    query = """SELECT c.id,c.event_id,c.source_id,c.subject,c.printed_page,c.locator,c.role,
               coalesce(c.signed_value_exact,c.value_exact),q.scientific_metadata_json
               FROM catalogue c JOIN quantities q ON q.id=c.id
               WHERE c.source_id IN (?,?,?) ORDER BY c.source_id,c.printed_page,c.id"""
    for key, ev, source, name, page, loc, role, val, raw in db.execute(
        query, (GREENWICH, PARIS, MAIN)
    ):
        m = json.loads(raw)
        f = m["field"]
        claims = m.get("source_date_claim_ids", [])
        day = dates.get(claims[0]) if len(claims) == 1 else None
        side = m.get("micrometer_A", "")
        register = m.get("register", "")
        if (
            role == "printed_correction"
            or not day
            or (not side and source != MAIN and (source, register) not in FIELDS)
        ):
            extras.append(
                dict(
                    id=key,
                    source=source,
                    role=role,
                    name=name,
                    day=day,
                    field=f,
                    value=val,
                    locator=loc,
                    meta=m,
                )
            )
            continue
        row = events.setdefault(
            (ev, side),
            dict(
                event=ev,
                name=name,
                day=day,
                side=side,
                source=source,
                register=register,
                page=page,
                observer=m.get("observer", ""),
                position=m.get("position", ""),
                group=m.get("main_group"),
                values={},
                ids={},
            ),
        )
        if row["day"] != day or f in row["ids"]:
            extras.append(
                dict(
                    id=key,
                    source=source,
                    role=role,
                    name=name,
                    day=day,
                    field=f,
                    value=val,
                    locator=loc,
                    meta=m,
                )
            )
            row["mixed"] = True
            continue
        row["ids"][f] = key
        if val is not None:
            row["values"][f] = val
        if f in ("apparent_north_zd", "group_mean"):
            row["meta"] = m
        if (source, register) in FIELDS and f == FIELDS[source, register]:
            row.update(name=name, locator=loc, meta=m)
    return sorted(events.values(), key=lambda r: (r["day"], r["event"], r["side"])), extras


def load_catalog(db_path, out):
    with db_path.open("rb") as handle:
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    if digest != "dd25e348790a5ddede7a07a1713f958ed40620bf9809fbc3175aed55e9778d04":
        raise ValueError("Study requires the verified 1.4.12 database")
    with closing(sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        events, extra = read(db)
    (out / "inputs.json").write_text(json.dumps([events, extra], ensure_ascii=False))
    return events, extra


def values(r):
    return {k: float(Fraction(v)) for k, v in r["values"].items()}


def wrap(x, period=60):
    return (x + period / 2) % period - period / 2


def offset(day):
    return (date.fromisoformat(day) - YEAR).days


@lru_cache(maxsize=4200)
def sky(t):
    epoch = START.AddDays(t)
    state = astro.BaryState(astro.Body.Earth, epoch)
    rotation = np.array(astro.Rotation_EQJ_EQD(epoch).rot).T
    v = rotation @ np.array([state.vx, state.vy, state.vz]) * 149597870.7 / 86400 / SPEED
    pos = rotation @ np.array([state.x, state.y, state.z])
    return rotation, v, pos, astro.SunPosition(epoch).elon


def geometry(t, ra, dec, axis):
    """Motion of a fixed direction, then velocity and negative position projections."""
    a, d = ra * RAD, dec * RAD
    r = np.array([math.cos(a) * math.cos(d), math.sin(a) * math.cos(d), math.sin(d)])
    east = np.array([-math.sin(a), math.cos(a), 0])
    north = np.cross(r, east)
    tangent = {"T": east, "C": -north, "Z": north}[axis]
    rotation, v, pos, lon = sky(round(t * 24) / 24)
    moving = rotation @ sky(0)[0].T @ r
    return (float(tangent @ (moving - r)) * ARC, float(tangent @ v), float(-tangent @ pos), lon)


def epoch(day, ra, site):
    # Upper transit in the local astronomical day beginning at mean noon.
    longitude = 0 if site == "G" else 2.337
    noon = offset(day) + 0.5 - longitude / 360
    st = astro.SiderealTime(START.AddDays(noon)) * 15 + longitude
    return noon + ((ra - st) % 360) / 360.985647


def solve(y, x, p, w):
    a = np.column_stack((np.ones(len(x)), x, p))
    sw = np.sqrt(w)
    b = np.linalg.lstsq(a * sw[:, None], y * sw, rcond=None)[0]
    return b, y - a @ b


def micrometer(v):
    level = 0.00646 * (v["level_divisions_1"] + v["level_divisions_2"])
    total = 16.78 * (v["micrometer_A_revolutions"] + v["micrometer_B_revolutions"] - 80)
    return level, total + level + 217.738 * (v["wire_number"] - 15)


def main_prediction(v, t):
    # Main 1856 pp. 152–153, with the epoch update on p. 172 of the 1861 memoir.
    s, m, h = (v[k] / 3600 for k in ("Sun", "Moon", "lunar_node"))
    phase = (s + 1 + 23 / 60) * RAD
    c = lambda d: math.cos(d * RAD)
    nut = (
        -9.221 * c(h + 1 + 19 / 60)
        + 0.090 * c(2 * h + 1 + 38 / 60)
        - 0.089 * c(2 * m + 1 + 38 / 60)
        - 0.551 * c(2 * s + 1 + 38 / 60)
    )
    # Approximate tabular annual step. The printed prose gives a different sum.
    return 106.36 - 0.64 * t / 365.25 + nut, -0.96588 * math.cos(phase), 0.96588 * math.sin(phase)


def tube(events, out):
    settings, readings, groups, means, raw = {}, {}, {}, {}, {}
    instrument = []
    for r in events:
        k = r["ids"].get("apparent_north_zd")
        v = values(r)
        if k:
            z = Fraction(r["values"]["apparent_north_zd"])
            if r["side"]:
                settings[k] = r["day"], z, r["side"]
                level, total = micrometer(v)
                delta = total - v["sum_of_equivalents"]
                raw[k] = total, delta, r
                instrument.append(
                    dict(
                        day=r["day"],
                        side=r["side"],
                        id=k,
                        observer=r["observer"],
                        wire=v["wire_number"],
                        level_difference=level - v["level_equivalent"],
                        sum_difference=delta,
                        implied_zero=v["sum_of_equivalents"]
                        + (1 if r["side"] == "Right" else -1) * float(z),
                    )
                )
            else:
                readings[k] = r["day"], z, r["meta"]["setting_ids"]
        if "group_mean" in v:
            groups[r["group"]] = Fraction(r["values"]["group_mean"]), r["meta"]["input_ids"]
            means[r["group"]] = r
    differences, checks, singles = compare(settings, readings, groups)
    if (len(settings), len(differences), len(singles), sorted(groups)) != (
        162,
        78,
        6,
        list(range(89, 107)),
    ):
        raise ValueError("Incomplete tube series")
    write(out / "settings.csv", instrument)
    daily, block = [], []
    for n, printed, mean in checks:
        r = means[n]
        v = values(r)
        t = offset(r["day"]) + v["mean_hour"] / 86400
        baseline, a, p = main_prediction(v, t)
        pairs = []
        for key in groups[n][1]:
            day, z, ids = readings[key]
            left, right = sorted(ids, key=lambda k: settings[k][2])
            l, rgt = settings[left][1], settings[right][1]
            pair = (l + rgt) / 2
            pairs.append(pair)
            t = offset(day) + 0.5 + int(raw[left][2]["meta"]["hour"]) / 24
            shift, x, px, lon = geometry(t, *GAMMA_DIRECTION, "Z")
            rebuilt = (raw[left][0] - raw[right][0]) / 2
            daily.append(
                dict(
                    day=day,
                    group=n,
                    id=key,
                    observer=raw[left][2]["observer"],
                    printed=float(z),
                    pair=float(pair),
                    right_left=float(rgt - l),
                    rebuilt=rebuilt,
                    consistent=max(abs(raw[k][1]) for k in ids) < 0.05,
                    baseline=shift,
                    x=x,
                    parallax=px,
                    longitude=lon,
                )
            )
        block.append(
            dict(
                group=n,
                day=r["day"],
                weight=v["equation_weight"],
                a=v["aberration_factor"],
                p=v["parallax_factor"],
                rhs=v["constant_term"],
                printed=float(printed),
                daily=float(mean),
                pair=float(sum(pairs) / len(pairs)),
                computed_a=a,
                computed_p=p,
                baseline=baseline,
                literal=baseline
                - (1.001 - 0.64) * (offset(r["day"]) + v["mean_hour"] / 86400) / 365.25,
                rhs_difference=float(printed) - baseline - 20.4 * a - v["constant_term"],
            )
        )
    write(out / "daily.csv", daily)
    write(out / "groups.csv", block)
    fits = []

    def fit(label, y, x, p, w):
        for free in (True, False):
            b, res = solve(y, x, p if free else np.zeros(len(x)), w)
            fits.append(
                dict(
                    series=label,
                    n=len(y),
                    K=b[1],
                    parallax=b[2] if free else "fixed",
                    offset=b[0],
                    rms=np.sqrt(np.average(res**2, weights=w)),
                )
            )

    w, x, p, d, printed, days, pairs, calc, cx, cp = np.array(
        [
            [
                r[k]
                for k in (
                    "weight",
                    "a",
                    "p",
                    "rhs",
                    "printed",
                    "daily",
                    "pair",
                    "baseline",
                    "computed_a",
                    "computed_p",
                )
            ]
            for r in block
        ]
    ).T
    if w.sum() != 78:
        raise ValueError("Main weights")
    for start in (0, 20.4, 40):
        absolute = d + (20.4 - start) * x
        b, _ = solve(absolute, x, p, w)
        if not np.isclose(b[1] + start, solve(d, x, p, w)[0][1] + 20.4):
            raise ValueError("Starting scale changed solution")
    fit("IV", d + 20.4 * x, x, p, w)
    for title, group_mean in (("II", printed), ("I", days), ("settings", pairs)):
        fit(title, group_mean - calc, cx, cp, w)
    fit("literal rate I", days - np.array([r["literal"] for r in block]), cx, cp, w)
    for title in ("pair", "printed", "rebuilt", "right_left"):
        sample = [r for r in daily if title != "rebuilt" or r["consistent"]]
        y, b, x, p, lon = np.array(
            [[r[k] for k in (title, "baseline", "x", "parallax", "longitude")] for r in sample]
        ).T
        fit(title, y if title == "right_left" else y - b, x, p, np.ones(len(y)))
        if title == "pair":
            harmonics = np.column_stack([np.ones(len(x)), p, np.sin(lon * RAD), np.cos(lon * RAD)])
            for target in (x, y - b):
                e = target - harmonics @ np.linalg.lstsq(harmonics, target, rcond=None)[0]
                if target is x:
                    rem = e
                else:
                    res = e
            fits.append(
                dict(
                    series="pair plus seasonal zero",
                    n=len(y),
                    K=rem @ res / (rem @ rem),
                    surviving_norm=np.linalg.norm(rem) / np.linalg.norm(x - x.mean()),
                )
            )
    write(out / "tube-fits.csv", fits)
    return fits


# Independent, literal same-site labels. The cross-site comparison transfers only K.
PLAIN = re.compile(r"[α-ω](?:\^\d\^)? [^().;,0-9*]+")
PARIS_NAMES = {p: g for g, p in NAMES.items()}
COLAT = 38 * 3600 + 31 * 60 + 22


def channel(r):
    return ("G" if r["source"] == GREENWICH else "P") + r["register"][0].upper()


def observations(events, extras, out):
    """Freeze coverage from dates and field availability without using fit residuals."""
    coord = defaultdict(list)
    archive = []
    reasons = []
    for r in events:
        if "locator" not in r:
            continue
        c = channel(r)
        name = r["name"]
        star = PARIS_NAMES.get(name, name) if c[0] == "P" else name
        if star not in NAMES and not PLAIN.fullmatch(name):
            continue
        v = values(r)
        f = FIELDS[r["source"], r["register"]]
        row = dict(
            channel=c,
            star=star,
            day=r["day"],
            id=r["ids"][f],
            event=r["event"],
            page=r["page"],
            observer=r["observer"],
            position=r["position"],
        )
        if r.get("mixed") or f not in v:
            reasons.append(dict(**row, reason="mixed or unresolved"))
            continue
        if c[1] == "T":
            coord[c[0], star, "T"].append(v[f] / 240)
        else:
            npd = v.get("geocentric_npd", v.get("apparent_npd"))
            if npd is not None:
                coord[c[0], star, "C"].append(90 - npd / 3600)
        archive.append((row, v))
    zps = defaultdict(list)
    for r in extras:
        if r["field"] == "zenith_point_correction" and r["value"]:
            zps[int(re.search(r"p. (\d+)", r["locator"])[1])].append(float(Fraction(r["value"])))
    directions = {}
    for site, star, _ in coord:
        ra, dec = (coord.get((site, star, k), []) for k in "TC")
        if ra and dec:
            directions[site, star] = round(float(np.median(ra)), 1), round(float(np.median(dec)), 1)
    if directions["G", "γ Draconis"] != GAMMA_DIRECTION:
        raise ValueError("Check Greenwich γ Draconis direction against the tube projection")
    multiplicity = Counter((r["channel"], r["star"], r["day"]) for r, v in archive)
    rows = []
    spica = []
    for r, v in archive:
        c, star = r["channel"], r["star"]
        if star == "Spica":
            spica.append(dict(**r, **v, common_month=int(r["day"][5:7]) in MONTHS))
        if multiplicity[c, star, r["day"]] > 1:
            reasons.append(dict(**r, reason="multiple entries in one day"))
            continue
        if (c[0], star) not in directions:
            reasons.append(dict(**r, reason="missing direction"))
            continue
        ra, dec = directions[c[0], star]
        if not -20 <= dec <= 65 or not r["observer"]:
            reasons.append(dict(**r, reason="declination or observer"))
            continue
        t = epoch(r["day"], ra, c[0])
        shift, x, px, lon = geometry(t, ra, dec, c[1])
        lever = math.cos(dec * RAD) if c[1] == "T" else 1.0
        ref = 0
        check = None
        if c[1] == "T":
            q = v["central_wire" if c == "GT" else "observed_transit"]
            measure = wrap(q - ra * 240, 86400) * 15
            corrected = v.get("corrected_transit_seconds" if c == "GT" else "corrected_T_seconds")
            instrument = measure + 15 * wrap(corrected - q) if corrected is not None else None
            if "apparent_ra" in v:
                check = 15 * wrap(v["apparent_ra"] - ra * 240, 86400)
        elif c == "GC":
            # B, colatitude + apparent ZD + signed refraction. No reduction to mean.
            if "geocentric_npd" not in v:
                reasons.append(dict(**r, reason="no Greenwich polar distance"))
                continue
            q = v["apparent_zd_south"]
            ref = v["geocentric_npd"] - COLAT - q
            measure = v["geocentric_npd"] - (90 - dec) * 3600
            instrument = measure
            check = measure
            if star == "Spica":
                z = zps[r["page"]]
                spica[-1]["zenith_candidates"] = z
                if "circle_seconds" in v:
                    spica[-1]["implied_zenith_seconds"] = wrap(q - v["circle_seconds"])
        else:
            if "refraction" not in v:
                reasons.append(dict(**r, reason="no Paris refraction"))
                continue
            ref = v["refraction"]
            q = v["circle_reading"]
            # An arbitrary full turn and a constant origin cancel in the star intercept.
            measure = wrap(-q + ref - (90 - dec) * 3600, 360 * 3600)
            corrected = v.get("corrected_circle_seconds")
            instrument = measure - wrap(corrected - q) if corrected is not None else None
            if "apparent_npd" in v:
                check = v["apparent_npd"] - (90 - dec) * 3600
        rows.append(
            dict(
                **r,
                t=t,
                ra=ra,
                dec=dec,
                lon=lon,
                x=x,
                px=px,
                shift=shift,
                lever=lever,
                y=measure * lever - shift,
                ref=ref,
                corrected=None if instrument is None else instrument * lever - shift,
                historical=None if check is None else check * lever - shift,
                weight=v.get("wire_count", sum(f"wire_{i}" in v for i in range(1, 10))) or 1,
            )
        )
    spans = defaultdict(list)
    months = Counter()
    for r in rows:
        spans[r["channel"], r["star"]].append(r["lon"])
        months[r["channel"], r["star"], r["day"][5:7]] += 1
    coverage = []
    for (c, s), lons in sorted(spans.items()):
        span = max(abs(wrap(a - b, 360)) for a in lons for b in lons)
        coverage.append(
            dict(
                channel=c,
                star=s,
                count=len(lons),
                span=span,
                eligible=span >= 90,
                **{f"month_{m:02}": months[c, s, f"{m:02}"] for m in range(1, 13)},
            )
        )
        spans[c, s] = span
    for r in rows:
        r["span"] = spans[r["channel"], r["star"]]
    write(out / "coverage.csv", coverage)
    write(out / "excluded.csv", reasons)
    write(out / "observations.csv", rows)
    write(out / "spica.csv", spica)
    return rows


def sample(rows, c, span=90, common=False):
    return [
        r
        for r in rows
        if r["channel"] == c and r["span"] >= span and (not common or r["star"] in NAMES)
    ]


def session(r, mode="standard"):
    key = (r["day"], r["observer"], r["position"])
    if mode == "hours":
        return (*key, int(((r["t"] - 0.5) % 1) * 4))
    if mode == "day":
        return (r["day"],)
    return key


def partition(keys):
    groups = defaultdict(list)
    for i, k in enumerate(keys):
        groups[k].append(i)
    return [np.array(v) for v in groups.values()]


def prepare(a, mode="standard", field="y", weight=False):
    """Project out local calibration first, including the cos(dec) clock lever."""

    def col(k):
        return np.array([r[k] for r in a], dtype=float)

    stars, idx = np.unique([r["star"] for r in a], return_inverse=True)
    t, lev, dec, lon = col("t"), col("lever"), col("dec") * RAD, col("lon") * RAD
    groups = partition(session(r, mode) for r in a)
    star = np.eye(len(stars))[idx]
    y = col(field)
    if mode == "no_refraction":
        y = y - col("ref")
    if mode == "half_day":
        geo = np.array([geometry(r["t"] - 0.5, r["ra"], r["dec"], r["channel"][1])[:2] for r in a])
        y = y + col("shift") - geo[:, 0]
        x = geo[:, 1]
    else:
        x = col("x")
    if mode == "motion":
        star = np.column_stack((star, star * ((t - 182) / 365)[:, None]))
    if mode == "parallax":
        star = np.column_stack((star, star * col("px")[:, None]))
    if mode == "annual":
        star = np.column_stack((star, np.sin(lon) * lev, np.cos(lon) * lev))
    w = np.sqrt(col("weight") / np.mean(col("weight"))) if weight else np.ones(len(a))
    matrix = np.column_stack((star, x, y)) * w[:, None]
    rank = 0
    for g in groups:
        design = [lev[g]]
        if mode == "drift":
            design.append(lev[g] * (t[g] - np.mean(t[g])))
        if mode == "tilt":
            design.append(np.sin(dec[g]))
        if mode == "air":
            design.append(np.tan((51.48 if a[0]["channel"][0] == "G" else 48.84) * RAD - dec[g]))
        if len(design) == 1:
            z = lev[g] * w[g]
            matrix[g] -= np.outer(z, z @ matrix[g] / (z @ z))
            rank += 1
        else:
            local = np.column_stack(design) * w[g, None]
            q, s, _ = np.linalg.svd(local, full_matrices=False)
            q = q[:, s > 1e-9]
            matrix[g] -= q @ (q.T @ matrix[g])
            rank += q.shape[1]
    return matrix, rank, groups


def residuals(matrix):
    z = matrix[:, :-2]
    coeff, _, rank, _ = np.linalg.lstsq(z, matrix[:, -2:], rcond=1e-10)
    x, y = (matrix[:, -2:] - z @ coeff).T
    return x, y, rank


def fit_sample(a, mode="standard", field="y", weight=False):
    matrix, rank, groups = prepare(a, mode, field, weight)
    x, y, nuisance = residuals(matrix)
    dof = len(a) - rank - nuisance
    if dof < 2 or x @ x < 1e-10:
        return dict(n=len(a), contrasts=dof)
    k = x @ y / (x @ x)
    e = y - k * x
    original = np.array([r["x"] for r in a])
    original -= np.mean(original)
    return dict(
        n=len(a),
        stars=len({r["star"] for r in a}),
        sessions=len(groups),
        contrasts=dof,
        K=k,
        norm=np.linalg.norm(x) / np.linalg.norm(original),
        null=np.linalg.norm(y) / math.sqrt(dof),
        error=np.linalg.norm(e) / math.sqrt(dof),
        max_residual=max(abs(e)),
        info=x @ x,
    )


def repeats(a, mode="standard"):
    """A contrast uses two named stars observed together on two dates."""
    from itertools import combinations

    by_pair = defaultdict(list)
    for g in partition(session(r, mode) for r in a):
        for i, j in combinations(sorted(g, key=lambda k: a[k]["star"]), 2):
            if a[i]["star"] != a[j]["star"]:
                by_pair[a[i]["star"], a[j]["star"]].append((i, j))
    rows = [
        (i, j, k, l)
        for pairs in by_pair.values()
        for (i, j), (k, l) in combinations(pairs, 2)
        if a[i]["day"] != a[k]["day"]
    ]
    return np.array(rows, dtype=int).reshape(-1, 4)


def contrast(a, indices, values, clock=False):
    # Differences in native seconds of time cancel clock zero before sky projection.
    lev = np.array([r["lever"] for r in a])
    z = values / lev
    i, j, k, l = indices.T
    delta = (z[i] - z[j]) - (z[k] - z[l])
    if clock:
        delta = wrap(delta, 900)
    return delta * np.sqrt(2 / (lev[i] ** -2 + lev[j] ** -2))


def robust(x, y, w=None, cut=5):
    """Huber slope, in arcseconds. No fixed amplitude or sign."""
    if w is None:
        w = np.ones(len(x))
    if (w * x) @ x < 1e-10:
        return np.nan
    beta = (w * x) @ y / ((w * x) @ x)
    for _ in range(60):
        ww = w / np.maximum(1, np.abs(y - x * beta) / cut)
        new = (ww * x) @ y / ((ww * x) @ x)
        if abs(new - beta) < 1e-8:
            break
        beta = new
    return beta


def pairs(a, mode="standard", field="y"):
    ids = repeats(a, mode)

    def col(key):
        return np.array([r[key] for r in a], dtype=float)

    x = contrast(a, ids, col("x"))
    y = contrast(a, ids, col(field), a[0]["channel"][1] == "T")
    return ids, x, y


def triples(a):
    """Eliminate a separate constant and linear drift on each of two dates."""
    from itertools import combinations

    groups = defaultdict(list)
    for g in partition(session(r) for r in a):
        for triple in combinations(sorted(g, key=lambda i: a[i]["star"]), 3):
            groups[tuple(a[i]["star"] for i in triple)].append(triple)
    links = [
        first + second
        for group in groups.values()
        for first, second in combinations(group, 2)
        if a[first[0]]["day"] != a[second[0]]["day"]
    ]
    ids = np.array(links, dtype=int).reshape(-1, 6)
    t = np.array([r["t"] for r in a])[ids]
    # The same upper transits must span the same intervals at both epochs.
    # Omit triples that crossed the astronomical day boundary in between.
    keep = np.ptp(t[:, 3:] - t[:, :3], axis=1) < 1e-8
    ids = ids[keep]
    i, j, k = t[keep, :3].T
    w = np.column_stack((j - k, k - i, i - j))
    lev = np.array([r["lever"] for r in a])
    scale = np.linalg.norm(w / lev[ids[:, :3]], axis=1)
    keep = scale > 1e-10
    ids = ids[keep]
    w = w[keep] * np.sqrt(2) / scale[keep, None]

    def apply(field):
        q = (np.array([r[field] for r in a]) / lev)[ids]
        delta = q[:, :3] - q[:, 3:]
        delta -= delta[:, :1].copy()
        if field == "y" and a[0]["channel"].endswith("T"):
            delta = wrap(delta, 900)
        return np.sum(w * delta, axis=1)

    return ids, apply("x"), apply("y")


def calibration(events, extras, out):
    """Document pre- and post-calibration fields. A candidate group is not an inferred bar."""
    clock = [
        r
        for r in extras
        if r["meta"].get("printed_column") == 19
        or (r["field"] == "clock_slow_at_zero" and "original_assertion" in r["meta"])
    ]
    if len(clock) != 258:
        raise ValueError("Column 19 coverage")
    write(out / "clock.csv", clock)
    write(out / "errata.csv", [r for r in extras if r["role"] == "printed_correction"])
    links = defaultdict(list)
    fields = {"GT": "clock_slow", "PT": "individual_clock", "PC": "collimation_seconds"}
    for r in events:
        if "locator" not in r:
            continue
        c = channel(r)
        f = fields.get(c)
        if f in r["values"]:
            if c == "PC" and re.search(r"\bPI\b|\^m\^", r["name"]):
                continue
            if c == "GT" and (
                "Polaris" in r["name"]
                or "S.P" in r["name"]
                or any(p in r["name"] for p in ("Cephei 51", "Ursæ Min"))
            ):
                continue
            links[c, session(r)].append((r["name"], r["ids"][f], values(r)[f]))
    ledger = []
    with (out / "spica.csv").open() as handle:
        for r in csv.DictReader(handle):
            c = r["channel"]
            pool = links[c, session(r)]
            row = {k: r[k] for k in ("day", "channel", "observer", "id", "page", "common_month")}
            row["candidate_ids"] = " ".join(t[1] for t in pool)
            row["candidate_stars"] = "|".join(t[0] for t in pool)
            row["other_stars"] = sum(t[0] not in ("Spica", "L’Épi") for t in pool)
            if c == "GT":
                row["clock_context"] = " ".join(t["id"] for t in clock if t["day"] == r["day"])
            if c in fields and r[fields[c]]:
                z = float(r[fields[c]])
                row["individual"] = z
                others = [wrap(t[2] - z) for t in pool if t[0] not in ("Spica", "L’Épi")]
                if others:
                    row["excluding_minus_including"] = np.mean(others) / (len(others) + 1)
            if c in ("GT", "PT"):
                f = "corrected_transit_seconds" if c == "GT" else "corrected_T_seconds"
                tab = "tabular_ra_seconds" if c == "GT" else "calculated_ra_seconds"
                if r[tab] and r[f] and r[fields[c]]:
                    row["clock_identity_error"] = wrap(float(r[tab]) - float(r[f]) - z)
                if r["apparent_ra"] and r[f]:
                    row["applied_mod_minute"] = wrap(float(r["apparent_ra"]) - float(r[f]))
                    if c == "PT" and r["adopted_clock"]:
                        row["applied_error"] = wrap(
                            row["applied_mod_minute"] - float(r["adopted_clock"])
                        )
            if (
                c == "PC"
                and r["apparent_npd"]
                and r["refraction"]
                and r["corrected_circle_seconds"]
            ):
                row["implied_mean_seconds"] = (
                    float(r["apparent_npd"])
                    - float(r["refraction"])
                    + float(r["corrected_circle_seconds"])
                ) % 60
            if c == "GC" and r["apparent_zd_south"] and r["refraction"] and r["geocentric_npd"]:
                row["npd_error"] = (
                    float(r["apparent_zd_south"])
                    + COLAT
                    + float(r["refraction"])
                    - float(r["geocentric_npd"])
                )
            ledger.append(row)
    write(out / "dependencies.csv", ledger)


def pair_mask(a, ids):
    i, j, k, l = ids.T
    star = np.array([r["star"] for r in a])
    t = np.array([r["t"] for r in a])
    months = np.array([int(r["day"][5:7]) for r in a])
    sp = (star[i] == "Spica") | (star[j] == "Spica")
    return {
        "all": np.ones(len(i), dtype=bool),
        "without Spica": ~sp,
        "Spica": sp,
        "Spica six": sp & np.isin(months[i], MONTHS) & np.isin(months[k], MONTHS),
        "inventory": np.isin(star[i], list(NAMES)) & np.isin(star[j], list(NAMES)),
        "six hours": np.maximum(abs(t[i] - t[j]), abs(t[k] - t[l])) <= 0.25,
        "three hours": np.maximum(abs(t[i] - t[j]), abs(t[k] - t[l])) <= 0.125,
        "same observer": np.array([r["observer"] for r in a])[i]
        == np.array([r["observer"] for r in a])[k],
    }


def score(x, y, beta):
    e = np.abs(y - beta * x)
    return dict(
        n=len(x),
        rms=np.sqrt(np.mean(e**2)),
        median=np.median(e),
        capped_rms=np.sqrt(np.mean(np.minimum(e, 10) ** 2)),
        over10=int(sum(e > 10)),
    )


def interval(draws):
    return dict(zip(("low", "high"), np.nanpercentile(draws, [2.5, 97.5]), strict=True))


def resample(a, ids, x, y, draws):
    # Multiplicities for two different blocks multiply. One block is drawn only once
    # per replicate of a contrast wholly inside it.
    block = np.array([min(offset(r["day"]) // 14, 25) for r in a])
    u, v = block[ids[:, 0]], block[ids[:, ids.shape[1] // 2]]
    return np.array([robust(x, y, d[u] * np.where(u == v, 1, d[v])) for d in draws])


def validate(a, ids, x, y, other):
    # Reserve dates or stars *before* forming a train/test contrast. Never train
    # on a cross-boundary pair. For a star, drop all sessions containing it.
    i, j, k, _ = ids.T
    quarters = np.array([(int(r["day"][5:7]) - 1) // 3 for r in a])
    star = np.array([r["star"] for r in a])
    code = a[0]["channel"]

    def record(label, train, test, transfer=None):
        if not test.any() or not train.any():
            return
        beta = robust(x[train], y[train]) if transfer is None else transfer
        if not np.isfinite(beta):
            return
        s = score(x[test], y[test], 0)
        result = dict(channel=code, holdout=label, K=beta, **score(x[test], y[test], beta))
        for key in ("rms", "median", "capped_rms"):
            result["null_" + key] = s[key]
        yield result

    all_rows = np.ones(len(x), dtype=bool)
    yield from record("other site", all_rows, all_rows, other)
    for q in range(4):
        hold = quarters == q
        yield from record(f"Q{q + 1}", ~hold[i] & ~hold[k], hold[i] & hold[k])
    days = np.array([r["day"] for r in a])
    for s in sorted(set(star)):
        hold = np.isin(days, days[star == s])
        test = (star[i] == s) | (star[j] == s)
        yield from record("star " + s, ~hold[i] & ~hold[k], test)


def empirical(a, ids, x, y):
    """Fit a free sine and cosine to each repeated separation with adequate dates."""
    out = []
    lon = np.array([r["lon"] * RAD for r in a])
    for ii in partition((a[i]["star"], a[j]["star"]) for i, j, _, _ in ids):
        i, _, k, _ = ids[ii].T
        if len(set(i) | set(k)) < 6:
            continue
        z = np.column_stack([fn(lon[i]) - fn(lon[k]) for fn in (np.cos, np.sin)])
        if np.linalg.cond(z) > 10:
            continue
        beta = np.linalg.lstsq(z, y[ii], rcond=None)[0]
        pred = np.linalg.lstsq(z, x[ii], rcond=None)[0]
        if np.linalg.norm(pred) < 0.1:
            continue
        out.append(
            dict(
                first=a[i[0]]["star"],
                second=a[ids[ii[0], 1]]["star"],
                dates=len(set(i) | set(k)),
                cosine=beta[0],
                sine=beta[1],
                relative_phase_deg=wrap(
                    np.degrees(np.arctan2(*beta[::-1]) - np.arctan2(*pred[::-1])), 360
                ),
                amplitude=np.linalg.norm(beta),
                unit_amplitude=np.linalg.norm(pred),
            )
        )
    return out


def projections(rows, out):
    result = []
    for c in CHANNELS:
        a = sample(rows, c)
        variants = [
            ("standard", a),
            ("day", a),
            ("hours", a),
            ("drift", a),
            ("annual", a),
            ("motion", a),
            ("parallax", a),
            ("half_day", a),
            ("inventory", sample(rows, c, common=True)),
        ]
        if c.endswith("T"):
            variants.append(("tilt", a))
        else:
            variants.extend([("air", a), ("no_refraction", a)])
        for name, data in variants:
            result.append(dict(channel=c, model=name, **fit_sample(data, name)))
        for f in ("historical", "corrected"):
            subset = [r for r in a if r[f] is not None]
            result.append(dict(channel=c, model=f, **fit_sample(subset, field=f)))
        if c.endswith("T"):
            result.append(dict(channel=c, model="wire count", **fit_sample(a, weight=True)))
    write(out / "projection.csv", result)


def distribution(a, ids, x, y, draws):
    result = []
    masks = pair_mask(a, ids)
    for label, test in masks.items():
        if not test.any():
            continue
        beta = robust(x[test], y[test])
        record = dict(selection=label, K=beta, **score(x[test], y[test], beta))
        if label in ("all", "Spica six", "without Spica"):
            boot = resample(a, ids[test], x[test], y[test], draws)
            record.update(interval(boot), valid=int(np.isfinite(boot).sum()))
            if label == "all":
                full = boot
        result.append(record)
    return result, full


def sensitivity(rows, c):
    a = sample(rows, c)
    inventory = set.intersection(
        *[{r["star"] for r in sample(rows, code)} & set(NAMES) for code in CHANNELS]
    )
    for title, data, mode, field in [
        ("common across four", [r for r in a if r["star"] in inventory], "standard", "y"),
        ("60 degrees", sample(rows, c, 60), "standard", "y"),
        ("120 degrees", sample(rows, c, 120), "standard", "y"),
        ("six hour blocks", a, "hours", "y"),
        ("whole days", a, "day", "y"),
        ("instrument", [r for r in a if r["corrected"] is not None], "standard", "corrected"),
        ("published", [r for r in a if r["historical"] is not None], "standard", "historical"),
    ]:
        ids, x, y = pairs(data, mode, field)
        yield dict(selection=title, K=robust(x, y), n=len(ids))
    ids, x, y = pairs(a)
    # Vary observation time on both sides of the noon-based convention.
    for dt in (-0.5, 0.5):
        geo = [geometry(r["t"] + dt, r["ra"], r["dec"], c[1]) for r in a]
        xx = contrast(a, ids, np.array([g[1] for g in geo]))
        yy = contrast(
            a,
            ids,
            np.array([r["y"] + r["shift"] - g[0] for r, g in zip(a, geo, strict=True)]),
            c.endswith("T"),
        )
        yield dict(selection=f"epoch {dt}", K=robust(xx, yy), n=len(ids))
    if c == "PC":
        others = [r for r in a if r["star"] != "ω Poissons"]
        _, xx, yy = pairs(others)
        yield dict(selection="omit omega Piscium", K=robust(xx, yy), n=len(xx))
    # Leave the ordinary fit visible. These are influence checks, never edits to input data.
    touched = partition((a[i]["star"], a[j]["star"]) for i, j, _, _ in ids)
    w = np.zeros(len(x))
    for g in touched:
        w[g] = 1 / len(g)
    yield dict(selection="equal pairs", K=robust(x, y, w), n=len(x))
    for cut in (2, 10):
        yield dict(selection=f"Huber {cut}", K=robust(x, y, cut=cut), n=len(ids))
    yield dict(selection="least squares", K=x @ y / (x @ x), n=len(ids))
    if c.endswith("C"):
        r = contrast(a, ids, np.array([r["ref"] for r in a]))
        for scale in (0, 0.98, 1.02):
            yield dict(
                selection=f"refraction {scale}", K=robust(x, y + (scale - 1) * r), n=len(ids)
            )
    for field in ("corrected", "historical"):
        sub = [r for r in a if r[field] is not None]
        _, xx, yy = pairs(sub)
        yield dict(selection="raw on " + field, K=robust(xx, yy), n=len(xx))
    # Fix the same four sightings for all three stages of the reduction.
    sub = [r for r in a if r["corrected"] is not None and r["historical"] is not None]
    for field in ("y", "corrected", "historical"):
        _, xx, yy = pairs(sub, field=field)
        yield dict(selection="matched " + field, K=robust(xx, yy), n=len(xx))


def simulate(a, ids, x, seed, trials=100):
    """Generate readings before common zero, reapply contrasts and calibration each trial."""
    rng = np.random.default_rng(seed)
    clock = a[0]["channel"][1] == "T"
    v, lev, t, dec, ref = np.array([[r[k] for k in ("x", "lever", "t", "dec", "ref")] for r in a]).T
    groups = partition(session(r) for r in a)
    group = np.zeros(len(a), dtype=int)
    for n, g in enumerate(groups):
        group[g] = n
    mean = np.bincount(group, weights=t) / np.bincount(group)
    phase = mean[group] * 2 * np.pi / 365.25
    idx = np.unique([r["star"] for r in a], return_inverse=True)[1]
    # Zero signal, then reference positions carrying a fixed annual term.
    assumed = 20.49552
    means = np.bincount(group, weights=v / lev) / np.bincount(group)
    inherited = assumed * means[group] * lev

    def within_star(q):
        return q - (np.bincount(idx, weights=q) / np.bincount(idx))[idx]

    def through_origin(y):
        x0 = within_star(v)
        return x0 @ within_star(y) / (x0 @ x0)

    inherited_direct = through_origin(inherited)
    inherited_diff = robust(x, contrast(a, ids, inherited, clock))
    result = []
    for case, beta in (
        ("null", 0),
        ("positive", assumed),
        ("negative", -assumed),
        ("systematic", 0),
    ):
        estimates = []
        covered = []
        for _ in range(trials):
            zero = rng.normal(0, 30, len(groups))[group] + 20 * np.cos(phase)
            if clock:
                zero += 900 * rng.integers(-1, 2, len(a))
            raw = (
                lev * zero
                + rng.normal(0, 40, idx.max() + 1)[idx]
                + beta * v
                + rng.normal(0, 1, len(a))
            )
            if case == "systematic":
                raw += lev * 30 * (t - mean[group]) * np.sin(phase) + 0.03 * ref * np.cos(phase)
                raw += np.sin(dec * RAD) * 2 * np.cos(phase) + 0.4 * np.sin(phase * 12 / 14)
                raw += inherited
            y = contrast(a, ids, raw, clock)
            b = robust(x, y)
            estimates.append(b)
            # Delete one complete two-week interval, including all its pair links.
            block = np.minimum(np.array([offset(r["day"]) for r in a]) // 14, 25)
            u, w = block[ids[:, 0]], block[ids[:, 2]]
            jack = np.array([robust(x, y, (u != j) & (w != j)) for j in range(26)])
            se = np.sqrt(25 * np.mean((jack - jack.mean()) ** 2))
            covered.append(abs(b - beta) <= 1.96 * se)
        result.append(
            dict(
                scenario=case,
                input_K=beta,
                trials=trials,
                bias=np.mean(estimates) - beta,
                sd=np.std(estimates),
                coverage=np.mean(covered),
                inherited_direct=inherited_direct,
                inherited_differential=inherited_diff,
            )
        )
    return result


def experiment(rows, out, replicates=999, trials=100):
    draws = np.random.default_rng(1859).multinomial(26, np.full(26, 1 / 26), replicates)
    inputs = {c: sample(rows, c) for c in CHANNELS}
    data = {c: pairs(a) for c, a in inputs.items()}
    estimates = {c: robust(x, y) for c, (_, x, y) in data.items()}
    estimates_list, checks, harmonics, tests, links = [], [], [], [], []
    boot = {}
    for n, c in enumerate(CHANNELS):
        a = inputs[c]
        ids, x, y = data[c]
        result, boot[c] = distribution(a, ids, x, y, draws)
        estimates_list.extend(dict(channel=c, **r) for r in result)
        ti, tx, ty = triples(a)
        tb = resample(a, ti, tx, ty, draws)
        tk = robust(tx, ty)
        estimates_list.append(
            dict(
                channel=c,
                selection="linear drift triples",
                K=tk,
                **score(tx, ty, tk),
                **interval(tb),
                valid=int(np.isfinite(tb).sum()),
            )
        )
        estimates_list.extend(dict(channel=c, **r) for r in sensitivity(rows, c))
        other = ("P" if c[0] == "G" else "G") + c[1]
        checks.extend(validate(a, ids, x, y, estimates[other]))
        harmonics.extend(dict(channel=c, **r) for r in empirical(a, ids, x, y))
        for indices, xx, yy in zip(ids, x, y, strict=True):
            links.append(
                dict(
                    channel=c,
                    **{f"id{j}": a[i]["id"] for j, i in enumerate(indices)},
                    x=xx,
                    y=yy,
                    predicted=estimates[other] * xx,
                )
            )
        tests.extend(dict(channel=c, **r) for r in simulate(a, ids, x, 1859 + n, trials))
    for axis in "TC":
        g, p = "G" + axis, "P" + axis
        estimates_list.append(
            dict(
                channel=axis,
                selection="G minus P",
                K=estimates[g] - estimates[p],
                **interval(boot[g] - boot[p]),
            )
        )
    for filename, records in (
        ("pairs", estimates_list),
        ("prediction", checks),
        ("harmonics", harmonics),
        ("simulation", tests),
        ("contrasts", links),
    ):
        write(out / (filename + ".csv"), records)
    return estimates_list, checks


def wire_check(v, dec):
    # Greenwich introduction xxii–xxiii. All nine galvanic wires P through X.
    intervals = (13.794, 10.981, 8.213, 5.467, 0, -5.592, -8.336, -11.084, -13.852)
    if not all(f"wire_{n}" in v for n in range(1, 10)):
        return None
    return np.mean(
        [
            wrap(v[f"wire_{n}"] - v["central_wire"] + dt / math.cos(dec * RAD))
            for n, dt in enumerate(intervals, 1)
        ]
    )


def early(events, rows, out):
    """Hold the sample fixed but remove the use of apparent places even for geometry."""
    values_by_event = {r["event"]: values(r) for r in events if "locator" in r}
    decl = defaultdict(list)
    for r in rows:
        v = values_by_event[r["event"]]
        c = r["channel"]
        if c == "GC":
            decl["G", r["star"]].append(90 - (v["apparent_zd_south"] + COLAT) / 3600)
        if c == "PC":
            decl["P", r["star"]].append(90 - ((56 + 9 / 60) - v["circle_reading"] / 3600) % 360)
    angles = {k: round(float(np.median(v)), 1) for k, v in decl.items()}
    result = []
    for c in CHANNELS:
        a = sample(rows, c)
        for r in a:
            dec = angles.get((c[0], r["star"]))
            if dec is None:
                continue
            v = values_by_event[r["event"]]
            shift, x, _, _ = geometry(r["t"], r["ra"], dec, c[1])
            lev = math.cos(dec * RAD) if c[1] == "T" else 1.0
            if c == "GC":
                measure = v["apparent_zd_south"]
            elif c == "PC":
                measure = -v["circle_reading"]
            else:
                measure = 15 * v["central_wire" if c == "GT" else "observed_transit"]
            # A full sidereal day is an integer multiple of a minute.
            row = dict(r, lever=lev, x=x, y=measure * lev - shift)
            if c == "GT":
                delta = wire_check(v, dec)
                if delta is not None:
                    row.update(wire_delta=delta, rebuilt=row["y"] + 15 * lev * delta)
            result.append(row)
    write(out / "early.csv", result)
    fits = []
    for c in CHANNELS:
        a = [r for r in result if r["channel"] == c]
        indices, x, y = pairs(a)
        fits.append(dict(channel=c, case="early", K=robust(x, y), n=len(indices)))
        if c == "GT":
            full = [r for r in a if "rebuilt" in r]
            for field in ("y", "rebuilt"):
                indices, x, y = pairs(full, field=field)
                fits.append(dict(channel=c, case="nine wires " + field, K=robust(x, y), n=len(x)))
        # One sampling unit per distinct pair, regardless of how many dates repeat.
        keys = [(a[i]["star"], a[j]["star"]) for i, j, _, _ in repeats(a)]
        counts = Counter(keys)
        indices, x, y = pairs(a)
        weights = np.array([1 / counts[k] for k in keys])
        fits.append(dict(channel=c, case="equal pairs", K=robust(x, y, weights), n=len(x)))
    write(out / "early-fits.csv", fits)


def spica_check(events, extras, out):
    from datetime import datetime

    constants = defaultdict(list)
    for r in extras:
        if r["field"] not in ("run_correction_per_100_arcsec", "zenith_point_correction"):
            continue
        if not r["value"]:
            continue
        page = int(re.search(r"p. (\d+)", r["locator"])[1])
        condition = r["meta"].get("effective_from", "")
        if condition:
            label = condition.split(",")[0].rstrip(".")
            d = datetime.strptime(label + " 1859", "from %B %d %Y").date()
        else:
            d = YEAR
        constants[page, r["field"]].append((d, r["id"], float(Fraction(r["value"])), condition))
    results = []
    for r in events:
        if r["name"] != "Spica" or "apparent_zd_south" not in r["ids"]:
            continue
        day = date.fromisoformat(r["day"])
        page = r["page"] + (r["page"] % 2 == 0)
        v = values(r)
        row = dict(day=day, page=r["page"], event=r["event"])
        for f in ("run_correction_per_100_arcsec", "zenith_point_correction"):
            options = [q for q in constants[page, f] if q[0] <= day]
            if not options:
                continue
            d, key, num, condition = max(options)
            if d == day and "," in condition:
                continue
            row[f] = num
            row[f + "_id"] = key
        a = v["microscope_A_revolutions"]
        m = a * 60 + 10 * sum(
            wrap(v["microscope_" + letter + "_fractional_turn"] - a, 1) for letter in "BCDEF"
        )
        if "run_correction_per_100_arcsec" in row:
            seconds = (
                m * (1.02 + row["run_correction_per_100_arcsec"] / 100)
                + 29.602 * v["telescope_revolutions"]
            )
            row["remaining_circle_correction"] = wrap(v["circle_seconds"] - seconds)
            # Airy's p. lii at pointer 62 degrees, and the wire terms on p. liii.
            distance = v.get("wire_number", 4) - 4
            curvature = 0.1042 * distance**2 * math.tan(-10.4 * RAD)
            row["circle_error"] = row["remaining_circle_correction"] - (
                1.30 - 0.44 * distance + curvature
            )
        if "zenith_point_correction" in row:
            row["zenith_error"] = wrap(
                v["apparent_zd_south"] - v["circle_seconds"] - row["zenith_point_correction"]
            )
        results.append(row)
    write(out / "spica-circle.csv", results)


def public_summary(out, folder):
    import matplotlib.pyplot as plt

    def records(name):
        with (out / (name + ".csv")).open() as f:
            return list(csv.DictReader(f))

    fits = records("pairs")
    cross = records("prediction")
    obs = records("observations")
    contrasts = records("contrasts")
    write(folder / "annual-motion-1859-coverage.csv", records("coverage"))
    rows = []
    for c in CHANNELS:
        b = next(r for r in fits if r["selection"] == "all" and r["channel"] == c)
        p = next(r for r in cross if r["holdout"] == "other site" and r["channel"] == c)
        ids = {r[f"id{j}"] for r in contrasts if r["channel"] == c for j in range(4)}
        linked = {r["id"]: r["star"] for r in obs if r["channel"] == c and r["id"] in ids}
        stars = set(linked.values())
        if not stars or ids != linked.keys():
            raise ValueError("Unlinked comparisons")
        rows.append(
            dict(
                channel=c,
                stars=len(stars),
                observations=len(ids),
                contrasts=b["n"],
                slope=float(b["K"]) / SPEED,
                K=float(b["K"]),
                low=float(b["low"]),
                high=float(b["high"]),
                transfer_K=float(p["K"]),
                null_median=float(p["null_median"]),
                transfer_median=float(p["median"]),
                null_rms=float(p["null_rms"]),
                transfer_rms=float(p["rms"]),
            )
        )
    write(folder / "annual-motion-1859.csv", rows)
    fig, (left, right) = plt.subplots(
        1, 2, figsize=(10, 3.55), gridspec_kw={"width_ratios": [1.3, 1]}
    )
    fig.subplots_adjust(left=0.19, right=0.97, top=0.78, bottom=0.17, wspace=0.24)
    navy = "#183448"
    teal = "#006960"
    rust = "#aa4b21"
    labels = ["Greenwich transit", "Paris transit", "Greenwich circle", "Paris circle"]
    left.axvline(20.49552, color="#677b88", linestyle="--", linewidth=1.1)
    for i, r in enumerate(rows):
        k = r["K"]
        left.plot([r["low"], r["high"]], [i, i], color=teal, lw=2.5)
        left.scatter([k], [i], color=teal, s=48, zorder=4)
        left.text(25, i, f"{k:.2f}″", va="center", color=navy)
        a, b = r["null_median"], r["transfer_median"]
        right.plot([a, b], [i, i], color="#b6c5ca", lw=2)
        right.scatter([a], [i], color=rust, s=42, zorder=4)
        right.scatter([b], [i], color=teal, s=42, zorder=4)
        right.text(b - 0.12, i, f"{b:.2f}", va="center", ha="right", color=teal)
        right.text(a + 0.12, i, f"{a:.2f}", va="center", color=rust)
    for ax in (left, right):
        ax.spines[:].set_visible(False)
        ax.set_ylim(3.55, -0.55)
        ax.set_yticks([])
        ax.tick_params(length=0, pad=7, labelcolor=navy)
        ax.grid(axis="x", color="#e7edef")
        ax.set_axisbelow(True)
    left.set_yticks(range(4), labels)
    left.set_xlim(15.8, 28)
    left.set_xticks([16, 18, 20, 22, 24])
    right.set_xlim(0, 3.9)
    right.set_xticks([0, 1, 2, 3])
    left.set_title(
        "Fitted constant (arcseconds)", loc="left", pad=24, color=navy, fontweight="bold"
    )
    right.set_title("Median error (arcseconds)", loc="left", pad=24, color=navy, fontweight="bold")
    left.text(
        0,
        1.035,
        "95% block intervals  ·  dashed line at 20.50″",
        transform=left.transAxes,
        color=navy,
        fontsize=9,
    )
    right.text(
        0, 1.035, "● Other site’s estimate", color=teal, transform=right.transAxes, fontsize=9
    )
    right.text(0.59, 1.035, "● Zero", color=rust, transform=right.transAxes, fontsize=9)
    fig.savefig(folder / "annual-motion-1859.png", dpi=180)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("--figure", action="store_true", help="Refresh the public summary and plot")
    args = parser.parse_args()
    out = ROOT / "work/research/aberration1859"
    out.mkdir(parents=True, exist_ok=True)
    events, extras = load_catalog(args.database, out)
    print("Main Table IV", tube(events, out)[0])
    rows = observations(events, extras, out)
    calibration(events, extras, out)
    spica_check(events, extras, out)
    early(events, rows, out)
    projections(rows, out)
    result, _ = experiment(rows, out)
    for r in result:
        if r["selection"] == "all":
            print(r["channel"], f"{r['K']:.3f} [{r['low']:.3f}, {r['high']:.3f}]")
    if args.figure:
        public_summary(out, ROOT / "docs/figures")


if __name__ == "__main__":
    main()
