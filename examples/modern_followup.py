"""Transmission of recorded digits, separations of independent transits and photometric coverage."""

import argparse
import csv
from statistics import mean
from fractions import Fraction
import json
import math
import sqlite3
from contextlib import closing
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
from statistics import median

OUT = Path(__file__).resolve().parents[1] / "docs" / "figures"
CT = "cds-tokyo-planets"
CL = "cds-carlsberg-planets"
PROGRAMS = {
    "jpl-tokyo": CT,
    "jpl-lapalma": CL,
    "jpl-wash6b": "usno-w1",
    "jpl-wash6c": "usno-w2",
}
DAYS = 1_000_000  # units in one day, the finest clock step among these tables
FULL = 86_400_000  # milliseconds of right ascension
RA = "right_ascension"
DEC = "declination"
EPOCH = "recorded_epoch"
MAG = "observed_magnitude"


def read(db):
    programs = defaultdict(dict)
    for src, key, loc, field, body, value, flags, meta in db.execute(
        """
        SELECT q.source_id,q.event_id,q.locator,i.quantity,i.subject,d.derived_signed_value_decimal,
               i.flags_json,CASE WHEN i.quantity='recorded_epoch' THEN q.scientific_metadata_json END
          FROM quantities q JOIN interpretations i ON i.quantity_id=q.id
          LEFT JOIN derived_values d ON d.quantity_id=q.id
         WHERE (q.source_id LIKE 'jpl-%' OR q.source_id LIKE 'usno-%'
                OR q.source_id IN (?,?))
    """,
        (CL, CT),
    ):
        r = programs[src].setdefault(key, dict(event=key, target=body, src=src, loc=loc))
        if field in r or body != r["target"]:
            raise ValueError("Multiple interpretations or targets for " + key)
        if field == EPOCH:
            m = json.loads(meta)
            r.update(
                site=m.get("site", ""),
                origin=m["coordinate_origin"],
                scale=m["time_scale"],
                limb=m.get("ra_limb", "").strip() + "/" + m.get("dec_limb", "").strip(),
                system=m.get("reduction_system", m.get("catalogue_code", "").strip()),
                quality=m.get("source_quality_flag", "").strip(),
            )
        if field in (RA, DEC):
            flags = json.loads(flags)
            r[field + "_state"] = (
                "usable"
                if value is not None
                else " ".join(
                    f for f in flags if f.startswith("jpl_") or f == "incomplete_coordinate"
                )
                or "no value"
            )
        if value is not None and field in (RA, DEC, EPOCH):
            value = round(value * {RA: 1000 / 15, DEC: 100, EPOCH: DAYS}[field])
        r[field] = value
    return {
        s: sorted(g.values(), key=lambda r: (r[EPOCH], r["event"])) for s, g in programs.items()
    }


def calendar(r):
    return date(2000, 1, 1) + timedelta(days=(r[EPOCH] + DAYS // 2) // DAYS - 2451545)


def seconds(d):
    return round(d * 86400 / DAYS, 6)


def signed_ra(a, b):
    return (a - b + FULL // 2) % FULL - FULL // 2


def index(rows):
    targets = defaultdict(list)
    times = defaultdict(list)
    for r in rows:
        targets[r["target"]].append(r)
        times[r["target"]].append(r[EPOCH])
    return targets, times


def window(lookup, r, early, late):
    targets, times = lookup
    name = r["target"]
    t = times[name]
    return targets[name][bisect_left(t, r[EPOCH] + early) : bisect_right(t, r[EPOCH] + late)]


def candidate_links(db):
    result = set()
    for (raw,) in db.execute(
        "SELECT value_json FROM contexts WHERE kind='candidate_same_observation'"
    ):
        info = json.loads(raw)
        if info["left_source"] in PROGRAMS:
            result.add(frozenset(info["group_ids"]))
    return result


def compare(a, b, field):
    x, y = a[field], b[field]
    if x is None or y is None:
        return (
            "both unavailable"
            if x is y is None
            else "JPL unavailable"
            if x is None
            else "partner unavailable"
        ), None
    diff = signed_ra(x, y) if field == RA else x - y
    return ("equal" if diff == 0 else "different"), diff


def transmission(data, links):
    results = []
    for src, partner in PROGRAMS.items():
        lookup = index(
            r for r in data[partner] if not partner.startswith("usno") or r["site"] == "Washington"
        )
        by_day = defaultdict(list)
        for targets in lookup[0].values():
            for r in targets:
                by_day[r["target"], calendar(r)].append(r)
        for a in data[src]:
            # Match recorded digits only, before consulting the coordinates.
            hits = window(lookup, a, 0, 9) if partner == CL else window(lookup, a, -10, 10)
            calendar_hits = by_day[a["target"], calendar(a)]
            candidates = " ".join(r["event"] for r in hits)
            b = hits[0] if len(hits) == 1 else None
            row = dict(
                source=src,
                target=a["target"],
                event=a["event"],
                partner=partner,
                partner_events=candidates,
                candidates=len(hits),
                reviewed=bool(b and frozenset((a["event"], b["event"])) in links),
                jpl_scale=a["scale"],
                partner_scale=b["scale"] if b else "",
                epoch_step_partner_seconds=0.0864 if partner in (CT, CL) else 0.864,
                partner_minus_jpl_seconds=seconds(b[EPOCH] - a[EPOCH]) if b else None,
                alternative_50_70s_count=len(window(lookup, a, 579, 810)) if partner == CL else "",
                jpl_limb=a["limb"],
                jpl_catalog=a["system"],
                partner_system=b["system"] if b else "",
                day_candidates=len(calendar_hits),
            )
            for k, axis in [(RA, "ra_ms_time"), (DEC, "dec_centiarcsec")]:
                status, delta = compare(a, b, k) if b else ("unpaired", None)
                row["day_missing_" + axis] = sum(c[k] is None for c in calendar_hits)
                row["jpl_" + axis] = a[k]
                row["partner_" + axis] = b[k] if b else None
                row["jpl_" + axis + "_status"] = a[k + "_state"]
                row["partner_" + axis + "_status"] = b[k + "_state"] if b else ""
                row[axis + "_comparison"] = status
                row["jpl_minus_partner_" + axis] = delta
            results.append(row)
    return results


def ambiguous_sets(data):
    # Compare both coordinates jointly as multisets, leaving the individual
    # identities unresolved where several entries have the same clock digits.
    groups = defaultdict(lambda: [[], []])
    for i, src in enumerate(("jpl-lapalma", CL)):
        for r in data[src]:
            groups[r["target"], r[EPOCH] // 10][i].append(r)

    def counts(rr):
        return Counter((r[RA], r[DEC]) for r in rr)

    return [
        dict(
            target=name,
            jpl_events=" ".join(r["event"] for r in first),
            partner_events=" ".join(r["event"] for r in second),
            jpl_count=len(first),
            partner_count=len(second),
            common_positions=sum((counts(first) & counts(second)).values()),
            distinct_partner_epochs=len(set(r[EPOCH] for r in second)),
        )
        for (name, _), (first, second) in groups.items()
        if first and (len(first) > 1 or len(second) > 1)
    ]


def native(db, data):
    targets = {r["loc"]: r for r in data["jpl-wash6a"]}
    rows = []
    for loc, line in db.execute("""SELECT locator,raw_line FROM source_lines
         WHERE source_id='jpl-wash6a' AND trim(substr(raw_line,44,6))!='' ORDER BY locator"""):
        r = targets[loc]
        rows.append(
            dict(
                event=r["event"],
                target=r["target"],
                year=line[72:76],
                source_code=line[76:80],
                ra_native=int(line[43:49]),
                dec_native=int(line[60:65]),
                ra_seconds_digits_zero=int(line[37:42].replace(" ", "0")) == 0,
                dec_seconds_digits_zero=int(line[55:59].replace(" ", "0")) == 0,
            )
        )
    return rows


def good(r):
    return r[RA] is not None and r[DEC] is not None


def shift(a, b):
    """First minus second, east and north in arcseconds on a local tangent plane."""
    cos = math.cos(math.radians((a[DEC] + b[DEC]) / 720000))
    return signed_ra(a[RA], b[RA]) * 0.015 * cos, (a[DEC] - b[DEC]) * 0.01


def velocity(a, lookup, dt):
    # Center a local derivative on one program. Withhold the central
    # position to test how well the straight line reproduces that position.
    near = [r for r in window(lookup, a, -4 * DAYS, 4 * DAYS) if good(r) and r["limb"] == a["limb"]]
    before = [r for r in near if r[EPOCH] < a[EPOCH] - DAYS // 2]
    after = [r for r in near if r[EPOCH] > a[EPOCH] + DAYS // 2]
    if not before or not after:
        return None
    p, q = before[-1], after[0]
    left = shift(a, p)
    right = shift(q, a)
    span = (q[EPOCH] - p[EPOCH]) / DAYS
    v = [(x + y) / span for x, y in zip(left, right, strict=True)]
    gap = (a[EPOCH] - p[EPOCH]) / DAYS
    miss = math.hypot(left[0] - v[0] * gap, left[1] - v[1] * gap)
    # Local quadratic through the three unequally spaced positions.
    forward = span - gap
    quad = [
        x / gap * dt + (y / forward - x / gap) * dt * (dt + gap) / span
        for x, y in zip(left, right, strict=True)
    ]
    return p, q, v, miss, quad


def independent(data):
    rows = []
    for one, two, limit in [
        ("jpl-wash6a", "jpl-wash9", 0),
        ("jpl-wash6a", "jpl-herst", DAYS // 4),
        ("jpl-bordeaux", "jpl-lapalma", DAYS // 8),
    ]:
        left, right = index(data[one]), index(data[two])
        for a in data[one]:
            if one == "jpl-wash6a" and a["target"] != "Mars":
                continue
            hits = window(right, a, -limit, limit)
            if not hits:
                continue
            for b in hits:
                unique = len(hits) == 1 and len(window(left, b, -limit, limit)) == 1
                dt = (b[EPOCH] - a[EPOCH]) / DAYS
                x = y = length = None
                p = q = {}
                norm = trial = miss = quad_norm = None
                v = (None, None)
                if unique and good(a) and good(b):
                    x, y = shift(a, b)
                    length = math.hypot(x, y)
                    if dt and a["target"] in {"Uranus", "Neptune", "Pluto", "Mars"}:
                        estimate = velocity(a, left, dt)
                        if estimate:
                            p, q, v, miss, quad = estimate
                            quad_norm = math.hypot(x + quad[0], y + quad[1])
                            norm = math.hypot(x + v[0] * dt, y + v[1] * dt)
                            if two == "jpl-lapalma":
                                trial = math.hypot(
                                    x + v[0] * (dt - 60 / 86400), y + v[1] * (dt - 60 / 86400)
                                )
                result = dict(
                    first=one,
                    second=two,
                    target=a["target"],
                    date=calendar(a),
                    event=a["event"],
                    other_event=b["event"],
                    unique_pair=unique,
                    second_minus_first_seconds=seconds(b[EPOCH] - a[EPOCH]),
                    first_limb=a["limb"],
                    second_limb=b["limb"],
                    first_catalog=a["system"],
                    second_catalog=b["system"],
                    prior_event=p.get("event"),
                    later_event=q.get("event"),
                )
                for key, val in dict(
                    first_minus_second_east=x,
                    first_minus_second_north=y,
                    separation=length,
                    east_per_day=v[0],
                    north_per_day=v[1],
                    held_out_miss=miss,
                    quadratic_separation=quad_norm,
                    propagated_separation=norm,
                    sixty_seconds_earlier=trial,
                ).items():
                    result[key + "_arcsec"] = None if val is None else round(val, 5)
                rows.append(result)
    return rows


def elongation(row, days=0):
    """Solar separation for a circular year, with longitude zero March 20."""
    d = calendar(row)
    # Use a nominal tropical year and ignore fractions of a day in this coarse grouping.
    s = 2 * math.pi * ((d - date(d.year, 3, 20)).days + days) / 365.25
    tilt = math.radians(23.44)
    a = row[RA] * 2 * math.pi / FULL
    delta = math.radians(row[DEC] / 360000)
    dot = math.cos(delta) * (
        math.cos(a) * math.cos(s) + math.sin(a) * math.sin(s) * math.cos(tilt)
    ) + math.sin(delta) * math.sin(s) * math.sin(tilt)
    return math.degrees(math.acos(min(1, max(-1, dot))))


def bucket(values):
    valid = [v for v in values if v is not None]
    return median(valid) if valid else None


def photometry(data):
    groups = defaultdict(list)
    for src in (CL, CT):
        for r in data[src]:
            if not good(r):
                continue
            target = r["target"]
            # A separate identity for numbered minor planets regardless of spacing or alias.
            if target.startswith("("):
                target = target.split(")", 1)[0] + ")"

            def add(kind, key, offset=0, source=src, name=target, row=r):
                groups[source, name, row["origin"], kind, key, offset].append(row)

            for offset in (0, -5, 5):
                angle = elongation(r, offset)
                add("solar_separation_deg", min(150, int(angle // 30) * 30), offset)
            if src == CT:
                w = math.hypot(
                    15 * math.cos(math.radians(r[DEC] / 360000)) * r["phase_correction_ra"],
                    r["phase_correction_dec"],
                )
                add("phase_correction_arcsec", round(int(w / 0.25) * 0.25, 2))
    results = []
    for (src, target, origin, kind, lower, offset), rows in sorted(groups.items()):
        reported = [r for r in rows if r.get(MAG) is not None]
        clear = [r for r in rows if not r["quality"]]
        results.append(
            dict(
                program=src,
                target=target,
                origin=origin,
                grouping=kind,
                lower_edge=lower,
                model_shift_days=offset,
                epochs=len(rows),
                reported=len(reported),
                median_magnitude=bucket(r[MAG] for r in reported),
                median_magnitude_minus_computed=bucket(
                    r.get("observed_minus_computed_magnitude") for r in reported
                ),
                unmarked_epochs=len(clear),
                unmarked_reported=sum(r.get(MAG) is not None for r in clear),
                unmarked_median_magnitude=bucket(r.get(MAG) for r in clear),
            )
        )
    return results


def influence(db):
    def time(value):
        h, m, s = map(int, value.split(":"))
        return 3600 * h + 60 * m + s

    c = {
        k: (time(x) if k.endswith(":clock") else float(Fraction(v)))
        for k, x, v in db.execute("""SELECT source_entry_id,expression,value_exact
        FROM catalogue WHERE source_id='jjmo-2003'""")
    }
    sizes = {"calibration": 12, "early": 10, "late": 11, "motion": 10}

    def run(exclude="", index=0):
        d, t = {}, {}
        for name, n in sizes.items():
            keep = [f"{name}:{j}:" for j in range(1, n + 1) if name != exclude or j != index]
            d[name] = mean(c[k + "delta"] for k in keep)
            if name != "calibration":
                t[name] = mean(c[k + "clock"] for k in keep)
        scale = c["calibration:separation"] / d["calibration"]
        short = t["late"] + 86400 - t["early"]
        long = t["motion"] + 86400 - t["early"]
        change = scale * (d["late"] - d["early"])
        motion = scale * (d["motion"] - d["early"]) * short / long
        baseline = c["published:baseline_coefficient"] * math.sin(math.radians(short / 480))
        angle = change - motion
        return dict(
            exclude=exclude or "none",
            setting=index or None,
            inches=d["calibration"],
            baseline_miles=baseline,
            motion_arcsec=motion,
            parallax_arcsec=angle,
            distance_miles=baseline / math.radians(angle / 3600),
        )

    return [run()] + [run(name, j) for name, n in sizes.items() for j in range(1, n + 1)]


def generate(db):
    data = read(db)
    return dict(
        calibration=influence(db),
        publications=transmission(data, candidate_links(db)),
        duplicates=ambiguous_sets(data),
        washington=native(db, data),
        instruments=independent(data),
        photometry=photometry(data),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        data = generate(db)
    args.output.mkdir(parents=True, exist_ok=True)
    for k, rows in data.items():
        with (args.output / f"modern-followup-{k}.csv").open(
            "w", encoding="utf-8", newline=""
        ) as out:
            writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
