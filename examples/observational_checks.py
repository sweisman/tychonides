"""Independent optical checks. No downloaded ephemeris or distance fit enters the tests."""

import argparse
import csv
import json
import math
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from datetime import date, timedelta
from fractions import Fraction as F
from pathlib import Path
from statistics import median

import numpy as np
import archive_angles as archive
import calibration_1859 as cal
import leo_controls as leo
import mars_scale_geometry as geom

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent / "docs/figures/optical"


def load(name, base=TABLES):
    with (base / (name + ".csv")).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def worksheets():
    """Only explicitly reviewed links. Never join by approximate longitude."""
    rows = {r["id"]: r for r in load("mars-audit")}
    review = {r["id"]: r for r in load("mars-longitude-review", HERE)}
    if set(review) != {k for k, r in rows.items() if not r["review"]}:
        raise ValueError("Check worksheet coverage")
    for k, r in review.items():
        if not r["related"]:
            continue
        a, b = rows[k], rows[r["related"]]
        days = (date.fromisoformat(b["date"]) - date.fromisoformat(a["date"])).days
        dt = int(a["clock_seconds"]) - int(b["clock_seconds"])
        if (days, dt) not in (
            [(0, 0)] if r["relation"] == "same epoch" else [(0, 43200), (1, 43200)]
        ):
            raise ValueError(k)
        deg = "longitude_degrees_exact"
        yield dict(
            summary=k,
            other=b["id"],
            volume=a["volume"],
            summary_page=r["pdf_page"],
            other_page=(review.get(b["id"]) or b)["pdf_page"],
            relation=r["relation"],
            date=a["date"],
            seconds=a["clock_seconds"],
            other_date=b["date"],
            other_seconds=b["clock_seconds"],
            summary_degrees=a[deg],
            other_degrees=b[deg],
            difference_arcsec=(F(a[deg]) - F(b[deg])) * 3600,
        )


# Part II pp. 3-4. Aldebaran to the three marked stars of Aries. Only rows with
# a printed minute. Repeated lines share the preceding star and explicit hour.
ARIES = {"alpha": 9884, "beta": 8903, "gamma": 8832}
NIGHTS = [
    ("1679-09-01", [(2849, "alpha", 14, 56.5), (2850, "beta", 14, 58), (2851, "gamma", 15, 5)]),
    (
        "1679-11-17",
        [
            (2865, "gamma", 11, 1),
            (2868, "beta", 11, 26),
            (2870, "beta", 11, 31),
            (2871, "alpha", 11, 34),
            (2872, "alpha", 11, 37),
            (2873, "alpha", 11, 38),
        ],
    ),
    (
        "1680-02-07",
        [
            (2879, "alpha", 6, 9),
            (2880, "alpha", 6, 15),
            (2881, "gamma", 6, 20),
            (2882, "gamma", 6, 22),
            (2883, "beta", 6, 24),
            (2884, "beta", 6, 27),
        ],
    ),
    (
        "1680-02-17",
        [
            (2931, "gamma", 6, 21),
            (2932, "gamma", 6, 24),
            (2933, "beta", 6, 26),
            (2934, "beta", 6, 27),
            (2935, "alpha", 6, 30),
            (2936, "alpha", 6, 32),
        ],
    ),
    ("1680-11-13", [(2939, "alpha", 11, 35), (2940, "alpha", 11, 37)]),
    ("1680-11-27", [(2945, "alpha", 10, 22)]),
]
RULES = ("none", "Tycho", "readings", "Flamsteed", "Bennett")


def refits():
    """Use the historical computation alone, retaining one total vote per date."""
    selected = {r["id"] for r in load("mars-audit")}
    rows = [r for r in geom.lm.observations() if r["longitude_id"] in selected]
    by_id = {r["longitude_id"]: r for r in rows}
    pairs = list(worksheets())
    if len(rows) != len(selected) or set(by_id) != selected:
        raise ValueError("Review selection changed")
    clock = [p for p in pairs if p["relation"] == "clock convention"]
    for sample, omit in [
        ("original", set()),
        ("align_midnight", set()),
        ("same_epoch", {p["summary"] for p in pairs if p["relation"] == "same epoch"}),
        ("keep_working", {p["summary"] for p in pairs}),
        ("keep_summary", {p["other"] for p in pairs}),
        ("omit_both", {p[k] for p in pairs for k in ("summary", "other")}),
    ]:
        keep = [r.copy() for r in rows if r["longitude_id"] not in omit]
        dates = Counter(r["julian_date"] for r in keep)
        for r in keep:
            r["weight"] = 1 / dates[r["julian_date"]]
            if sample == "align_midnight" and r["longitude_id"].startswith(
                "assertion-v12-e43edf3b"
            ):
                r["jd_ut"] += 0.5
        fit = geom.Fit(keep)
        obs = np.array([float(F(r["longitude_degrees_exact"])) for r in keep])
        delta, _ = fit.solve(obs)
        yield dict(
            sample=sample,
            n=len(keep),
            dates=len(dates),
            original_clock_matches=sum(
                by_id[p["summary"]]["jd_ut"] == by_id[p["other"]]["jd_ut"] for p in clock
            ),
            longitude_arcmin=60 * delta[0],
            apogee_arcmin=60 * delta[1],
            rms_arcmin=fit.rms(delta, obs),
        )


def aries():
    pairs = {r["line"]: r for r in leo.optical.read_pairs()}
    laws = leo.ref.models()
    for day, group in NIGHTS:
        for line, star, h, m in group:
            r = pairs[line]
            if (
                r["body"] != "Fixed stars"
                or r["instrument"] != "sextant"
                or r["day"][4:] != day[4:]
            ):
                raise ValueError(line)
            sec = int(h * 3600 + m * 60)
            up, a, b, annual = leo.sightlines(day, sec, (21421, ARIES[star]))
            yield dict(
                page=3 if line < 2931 else 4,
                line=line,
                screen=r["day"],
                day=day,
                seconds=sec,
                star=star,
                hip=ARIES[star],
                diagonal=int(r["diagonal"]),
                screw=int(r["screw_arc"]),
                annual=annual,
                **leo.effects(up, a, b, laws),
                diagonal_id=r["diagonal_id"],
                screw_id=r["screw_arc_id"],
            )


def predictions(settings):
    """Predict a night from other nights of the same pair. Both scales share the sky."""
    cells = defaultdict(list)
    for r in settings:
        cells[r["star"], r["day"]].append(r)
    for (star, day), test in cells.items():
        train = [t for (s, d), t in cells.items() if s == star and d != day]
        for scale in ("diagonal", "screw"):
            for rule in RULES:
                for annual in (0, 1):

                    def base(group, scale=scale, rule=rule, annual=annual):
                        return median(r[scale] - r[rule] - annual * r["annual"] for r in group)

                    intercept = median(base(g) for g in train)
                    yield dict(
                        star=star,
                        day=day,
                        n_train=len(train),
                        n_test=len(test),
                        scale=scale,
                        rule=rule,
                        annual=annual,
                        intercept=intercept,
                        error=base(test) - intercept,
                    )


def sensitivity(settings):
    """Balance the four common nights, then omit each date and repeat all fits."""
    days = sorted({r["day"] for r in settings})
    common = {day for day in days if {r["star"] for r in settings if r["day"] == day} == set(ARIES)}
    samples = {"full": settings, "shared": [r for r in settings if r["day"] in common]}
    for day in days:
        samples[day] = [r for r in settings if r["day"] != day]
    for sample, chosen in samples.items():
        errors = defaultdict(list)
        for r in predictions(chosen):
            errors[r["scale"], r["rule"], r["annual"]].append(abs(r["error"]))
        for (scale, rule, annual), values in errors.items():
            yield dict(
                sample=sample,
                scale=scale,
                rule=rule,
                annual=annual,
                pairs=len(values),
                median_abs=median(values),
            )


def clock_stress(db):
    """Does the pattern survive excluding or replacing tabulated comparisons?"""
    events, _ = cal.obs.read(db)
    selected = cal.air.extract(events)
    refs = {r["event"]: r for r in events if "locator" in r}
    for channel in ("GT", "PT"):
        rows = [r for r in selected if r["channel"] == channel]
        cal.clock_links(channel, rows, refs)
        ids, d = cal.air.contrasts(rows)
        early = d["raw"]

        def change(key, rows=rows, ids=ids):
            i, j, k, l = ids.T
            x = np.array([r.get(key, np.nan) for r in rows])
            return cal.obs.wrap(x[i] - x[j] - x[k] + x[l], 900)

        present = np.array(["reference" in r for r in rows])
        counts = present[ids].sum(axis=1)
        reference = change("reference")
        late = cal.obs.wrap(early + change("instrument") + change("clock"), 900)
        matched = np.isfinite(late)
        names = cal.TERMS
        design = np.column_stack([d[name] for name in names])
        used = {r["star"] for r in rows if "reference" in r}
        clean = np.array([r["star"] not in used for r in rows])
        for label, subset in (
            ("none", counts == 0),
            ("partial", (counts > 0) & (counts < 4)),
            ("all", counts == 4),
            ("never", np.all(clean[ids], axis=1)),
        ):
            use = subset & matched
            stages = {"first": early, "published": late}
            if label == "all":
                stages.update(
                    table=cal.obs.wrap(early + reference, 900), table_minus_first=reference
                )
            for stage, y in stages.items():
                rank = np.linalg.matrix_rank(design[use]) if use.any() else 0
                coeff = None
                if rank == len(names):
                    fit, _ = cal.air.fit(d, names, y, use, use)
                    coeff = fit["signal"]
                omissions = []
                if label == "none" and stage == "first":
                    stars = np.array([r["star"] for r in rows])[ids]
                    for star in sorted(set(stars[use].flat)):
                        keep = use & np.all(stars != star, axis=1)
                        if keep.any() and np.linalg.matrix_rank(design[keep]) == len(names):
                            omissions.append(cal.air.fit(d, names, y, keep, keep)[0]["signal"])
                yield dict(
                    register=channel,
                    tabular_fields=label,
                    stage=stage,
                    comparisons=int(sum(use)),
                    settings=len(set(ids[use].flat)),
                    stars=len({rows[t]["star"] for t in ids[use].flat}),
                    rank=rank,
                    parameters=len(names),
                    arcsec=coeff,
                    omissions=len(omissions),
                    minimum=min(omissions, default=None),
                    maximum=max(omissions, default=None),
                )


def sun_clocks(db):
    groups = defaultdict(list)
    for r in load("greenwich-clocks"):
        if (
            r["body"] == "Sun"
            and r["date_context"]
            and r["raw_scale"] == r["corrected_scale"] == "hour_minute_second"
        ):
            groups[r["date_context"]].append(r)
    result = []
    for key, group in groups.items():
        d = json.loads(db.execute("select data_json from dates where id=?", (key,)).fetchone()[0])
        day = date(d["year"], d["month"], d["day"])
        change = [F(r["change_seconds"]) for r in group]
        result.append(
            dict(
                day=day,
                context=key,
                rows=len(group),
                minimum=min(change),
                maximum=max(change),
                median=median(change),
                lines=" ".join(r["line"] for r in group),
            )
        )
    return sorted(result, key=lambda r: r["day"])


def noons():
    """Difference of successive equal-length spans. A constant daily gain cancels."""
    days = load("solar-noons")
    for width in (1, 7, 15, 30):
        for i in range(len(days) - 2 * width + 1):
            tests = {}
            for model in ("full", "second"):
                values = [float(r[model]) for r in days[i : i + 2 * width]]
                tests[model] = sum(values[width:]) - sum(values[:width])
            first = date.fromisoformat(days[i]["julian"])
            yield dict(
                days=width,
                first=first,
                middle=first + timedelta(days=width),
                last=first + timedelta(days=2 * width),
                **tests,
                difference=tests["full"] - tests["second"],
            )


def comparisons(db):
    """Compare by endpoint names before looking at any numbers."""
    blocks = {r["named"]: r for r in load("hevelius-blocks") if r["observed_gap"]}
    labels = {
        "Canis Minor": "Procyon",
        "heart of Leo": "Regulus",
        "Regulus": "Regulus",
        "lower head of Gemini": "Pollux",
        "southern head of Gemini": "Pollux",
        "upper head of Gemini": "Castor",
        "northern head of Gemini": "Castor",
    }
    for vol in [10, 11, 12, 13]:
        for key, page, payload in db.execute(
            "select id,printed_page,original_json from quantities where source_id=? order by id",
            (f"tycho-oo-{vol}",),
        ):
            r = json.loads(payload)
            if r.get("quantity") != "angular_separation":
                continue
            names = [r.get("subject"), r.get("reference")]
            endpoints = {labels.get(n) for n in names}
            if set(names) == {"one head of Gemini", "other head of Gemini"}:
                endpoints = {"Castor", "Pollux"}
            if None in endpoints:
                continue
            for pair in ("Procyon / Regulus", "Castor / Pollux", "Pollux / Regulus"):
                if endpoints != set(pair.split(" / ")):
                    continue
                h = blocks[pair]
                v = F(r["normalized"]["magnitude"])
                values = []
                for ctx in r["source_date_claim_ids"]:
                    d = json.loads(
                        db.execute("select data_json from dates where id=?", (ctx,)).fetchone()[0]
                    )
                    values.append(date(d["year"], d["month"], d["day"]).isoformat())
                yield dict(
                    pair=pair,
                    volume=vol,
                    page=page,
                    day=" ".join(values),
                    role=r["role"],
                    subject=names[0],
                    reference=names[1],
                    tycho=v,
                    hevelius=F(h["hevelius"]),
                    hevelius_page=h["page"],
                    block=h["block"],
                    difference=F(h["hevelius"]) - v,
                    id=key,
                )


def distances():
    # Printed historical quantities and two explicit geometric trials.
    for label, kind, value in [
        ("Copernicus via Tycho", "radius", 1142),
        ("Tycho", "radius", 1150),
        ("Longomontanus", "radius", 1288),
        ("Flamsteed ceiling", "angle", 10),
        ("Cassini Mars", "angle", 9.5),
        ("Newton first edition", "angle", 20),
        ("Newton third edition", "angle", 10.5),
        ("Euler Venus", "angle", 8.82),
        ("Lalande Venus", "angle", 8.5),
        ("Encke Venus", "angle", 8.5776),
        ("Airy Venus", "angle", 8.754),
        ("Stone Venus", "angle", 8.884),
        ("Hinks Eros", "angle", 8.806),
        ("Spencer Jones Eros", "angle", 8.790),
        ("Twentyfold trial", "radius", 23000),
    ]:
        angle = value if kind == "angle" else math.degrees(math.asin(1 / value)) * 3600
        radius = value if kind == "radius" else 1 / math.sin(math.radians(value / 3600))
        yield dict(
            label=label,
            input=kind,
            arcsec=angle,
            earth_radii=radius,
            relative_to_1150=radius / 1150,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    def save(name, rows):
        archive.save(args.output, name, rows)

    save("mars-repetitions", worksheets())
    save("mars-repeat-fits", refits())
    sights = list(aries())
    save("aries-settings", sights)
    save("aries-predictions", predictions(sights))
    save("aries-sensitivity", sensitivity(sights))
    save("noon-intervals", noons())
    save("optical-distances", distances())
    with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        save("solar-clock-dates", sun_clocks(db))
        save("danzig-traces", comparisons(db))
        save("reference-tests", clock_stress(db))
