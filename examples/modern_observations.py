"""Measure observing, calibration and publication dependencies in the modern programs."""

import argparse
import csv
import json
import math
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path
from statistics import mean, median, stdev

OUT = Path(__file__).resolve().parents[1] / "docs" / "figures"
TOKYO = "cds-tokyo-planets"
CAMC = "cds-carlsberg-planets"
RA = "right_ascension"
DEC = "declination"
MAS = 3600 * 180 / math.pi


def write(root, name, rows):
    with (root / f"modern-{name}.csv").open("w", newline="", encoding="utf-8") as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        out.writeheader()
        for row in rows:
            out.writerow({k: round(v, 8) if isinstance(v, float) else v for k, v in row.items()})


def clock(hms):
    h, m, s = (hms + ":00").split(":")[:3]
    return 3600 * int(h) + 60 * int(m) + int(s)


def distance(chord, angle):
    if angle <= 0:
        raise ValueError("Nonpositive parallax")
    return chord * MAS / angle


def sensitivity(chord, change, motion, shared):
    # Perturb each input by 1% independently. A shared scale multiplies the inferred rate too.
    d = distance(chord, change - motion)
    return dict(
        distance_miles=d,
        scale_up_pct=100
        * (distance(chord, change * 1.01 - motion * (1.01 if shared else 1)) / d - 1),
        chord_up_pct=100 * (distance(chord * 1.01, change - motion) / d - 1),
        rate_up_pct=100 * (distance(chord, change - motion * 1.01) / d - 1),
    )


def jjmo(db):
    def data(source):
        return {
            key: expr if key.endswith(":clock") else Fraction(v)
            for key, expr, v in db.execute(
                "SELECT source_entry_id,expression,value_exact FROM catalogue WHERE source_id=?",
                (source,),
            )
        }

    first = data("jjmo-2001")
    rows = []
    for i in range(1, 6):
        p = f"pair{i}:"
        early = first[p + "early:mars"] - first[p + "early:star"]
        late = first[p + "late:star"] - first[p + "late:mars"]
        change = (early - late) * first["calibration:scale"]
        dt = (clock(first[p + "late:clock"]) - clock(first[p + "early:clock"])) % 86400 / 3600
        motion = 46 * dt
        a = {
            k.removeprefix("published:" + p): float(v)
            for k, v in first.items()
            if k.startswith("published:" + p)
        }
        rows.append(
            dict(
                sequence=p[:-1],
                hours=dt,
                change_arcsec=float(change),
                motion_arcsec=motion,
                parallax_arcsec=float(change) - motion,
                chord_miles=a["chord_miles"],
                reported_parallax_arcsec=a["parallax_arcsec"],
                reported_distance_miles=a["distance_miles"],
                simulation_arcsec=a["simulation_parallax"],
                **sensitivity(a["chord_miles"], float(change), motion, False),
            )
        )

    second = data("jjmo-2003")

    def differences(name, n, left, right):
        offsets = []
        times = []
        for j in range(1, n + 1):
            k = f"{name}:{j}:"
            off = second[k + left] - second[k + right]
            if off != second[k + "delta"]:
                raise ValueError("Check the printed difference " + k)
            offsets.append(off)
            if k + "clock" in second:
                times.append(clock(second[k + "clock"]))
        return offsets, times

    cal, _ = differences("calibration", 12, "star1", "star2")
    scale = second["calibration:separation"] / mean(cal)
    results = {}
    audit = []
    for name, n in [("early", 10), ("late", 11), ("motion", 10)]:
        offsets, times = differences(name, n, "star", "mars")
        results[name] = float(scale * mean(offsets)), mean(times)
        audit.append(
            dict(
                series=name,
                n=n,
                mean_inch=float(mean(offsets)),
                sd_inch=stdev(offsets),
                mean_arcsec=results[name][0],
                reported_mean_arcsec=float(second["published:" + name + "_mean"]),
            )
        )
    audit.append(
        dict(
            series="calibration",
            n=len(cal),
            mean_inch=float(mean(cal)),
            sd_inch=stdev(cal),
            mean_arcsec=float(scale * mean(cal)),
            reported_mean_arcsec=float(second["calibration:separation"]),
        )
    )
    early, t1 = results["early"]
    late, t2 = results["late"]
    repeat, t3 = results["motion"]
    dt = (t2 + 86400 - t1) / 3600
    motion = (repeat - early) * dt / ((t3 + 86400 - t1) / 3600)
    chord = float(second["published:baseline_coefficient"]) * math.sin(math.radians(7.5 * dt))
    rows.append(
        dict(
            sequence="2003",
            hours=dt,
            change_arcsec=late - early,
            motion_arcsec=motion,
            parallax_arcsec=late - early - motion,
            chord_miles=chord,
            reported_parallax_arcsec=float(second["published:parallax"]),
            reported_distance_miles=float(second["published:distance"]),
            simulation_arcsec="",
            **sensitivity(chord, late - early, motion, True),
        )
    )
    return rows, audit


def load(db):
    out = {}
    for (src,) in db.execute(
        """SELECT id FROM sources WHERE id LIKE 'usno-%' OR id LIKE 'jpl-%' OR id IN (?,?) ORDER BY id""",
        (CAMC, TOKYO),
    ):
        groups = out[src] = {}
        for event, target, k, v, flags, metadata in db.execute(
            """
        SELECT a.event_id,a.subject,a.quantity,a.derived_signed_value_exact,i.flags_json,
          CASE WHEN a.quantity IN ('recorded_epoch','right_ascension','declination')
               THEN q.scientific_metadata_json END
        FROM catalogue a JOIN quantities q USING(id)
        JOIN interpretations i ON i.quantity_id=a.id AND i.version=a.version
        WHERE a.source_id=?""",
            (src,),
        ):
            r = groups.setdefault(event, {"event": event, "target": target})
            if target != r["target"] or k in r:
                raise ValueError(event)
            if k == "recorded_epoch":
                info = json.loads(metadata)
                r.update(
                    instrument=info.get("observatory_telescope_code", "").strip(),
                    origin=info["coordinate_origin"],
                    scale=info["time_scale"],
                    quality=info.get("source_quality_flag", "").strip(),
                )
            elif k in (RA, DEC):
                info = json.loads(metadata)
                axis = "ra" if k == RA else "dec"
                r[axis + "_code"] = info.get(axis + "_equinox_code", info.get("equinox_code", ""))
                r[axis + "_limb"] = info.get(axis + "_limb", "").strip()
            r[k] = float(Fraction(v)) if v is not None else None
            if k in (RA, DEC):
                r[k + "_flags"] = json.loads(flags)
    return out


def calendar_label(jd):
    # Calendar label of the recorded day only. No conversion between UT, UT1 and TT.
    return date(2000, 1, 1) + timedelta(days=math.floor(jd + 0.5) - 2451545)


def frame_rows(groups):
    rows = []
    for e, r in sorted(groups.items()):
        a, b = r.get("absolute_minus_HIP_ra"), r.get("absolute_minus_HIP_dec")
        projected = (
            None if a is None or r[DEC] is None else 15 * a * math.cos(math.radians(r[DEC] / 3600))
        )
        rows.append(
            dict(
                event=e,
                target=r["target"],
                ra_limb=r["ra_limb"],
                dec_limb=r["dec_limb"],
                ra_time_s=a,
                dec_arcsec=b,
                east_arcsec=projected,
                length_arcsec=math.hypot(projected, b)
                if projected is not None and b is not None
                else None,
            )
        )
    return rows


def phase_rows(groups, days):
    out = []
    for e, r in sorted(groups.items()):
        a = r["phase_correction_ra"]
        b = r["phase_correction_dec"]
        out.append(
            dict(
                event=e,
                target=r["target"],
                date=daykey(r)[1],
                same_jpl_day=daykey(r) in days,
                phase_ra_time_s=a,
                phase_dec_arcsec=b,
                residual_ra_time_s=r["observed_minus_computed_ra"],
                residual_dec_arcsec=r["observed_minus_computed_dec"],
                residual_magnitude=r.get("observed_minus_computed_magnitude"),
            )
        )
    return out


def daykey(r):
    return r["target"], calendar_label(r["recorded_epoch"])


def coincidences(sources):
    out = []
    for left, right in [
        ("jpl-tokyo", TOKYO),
        ("jpl-lapalma", CAMC),
        ("jpl-wash6a", "jpl-wash9"),
        ("jpl-wash6a", "jpl-herst"),
        ("jpl-wash9", "jpl-herst"),
        ("jpl-bordeaux", "jpl-lapalma"),
    ]:
        a, b = (Counter(daykey(r) for r in sources[s].values()) for s in (left, right))
        for target in sorted({k[0] for k in a} & {k[0] for k in b}):
            keys = {k for k in a.keys() & b.keys() if k[0] == target}
            out.append(
                dict(
                    left=left,
                    right=right,
                    target=target,
                    left_rows=sum(v for k, v in a.items() if k[0] == target),
                    right_rows=sum(v for k, v in b.items() if k[0] == target),
                    shared_day_labels=len(keys),
                    left_on_shared_days=sum(a[k] for k in keys),
                    right_on_shared_days=sum(b[k] for k in keys),
                )
            )
    return out


def overlaps(db, sources):
    links = {}
    for (raw,) in db.execute(
        "SELECT value_json FROM contexts WHERE kind='candidate_same_observation'"
    ):
        c = json.loads(raw)
        l, r = c["left_source"], c["right_source"]
        if l not in ("jpl-wash6b", "jpl-wash6c"):
            continue
        x, y = c["group_ids"]
        if x not in sources[l]:
            x, y = y, x
        if x in links:
            raise ValueError("Multiple USNO candidates " + x)
        links[x] = (r, y)
    rows = []
    for src in ("jpl-wash6b", "jpl-wash6c"):
        partner = {"jpl-wash6b": "usno-w1", "jpl-wash6c": "usno-w2"}[src]
        # Screen the whole-minute fields separately from the reviewed Mars links.
        by_epoch = defaultdict(list)
        by_day = defaultdict(list)
        for e, r in sources[partner].items():
            by_epoch[r["target"], r["recorded_epoch"]].append(e)
            by_day[daykey(r)].append(e)
        for event, a in sorted(sources[src].items()):
            right, other = links.get(event, ("", ""))
            b = sources[right][other] if right else {}
            candidates = by_epoch[a["target"], a["recorded_epoch"]]
            day_candidates = by_day[daykey(a)]
            if b and other not in candidates:
                raise ValueError(event)
            for k in (RA, DEC):
                flags = a[k + "_flags"]
                incomplete = "jpl_zero_seconds_placeholder" in flags
                uncertain = "jpl_declination_sign_indeterminate" in flags
                if not b and not (incomplete or uncertain or a[k] is None):
                    continue
                rows.append(
                    dict(
                        jpl_source=src,
                        event=event,
                        field=k,
                        target=a["target"],
                        usno_source=right,
                        usno_event=other,
                        usno_target=b.get("target", ""),
                        seconds_placeholder=incomplete,
                        sign_uncertain=uncertain,
                        same_target_epoch_events=" ".join(sorted(candidates)),
                        same_epoch_missing_component=sum(
                            sources[partner][e][k] is None for e in candidates
                        ),
                        same_target_day_events=" ".join(sorted(day_candidates)),
                        same_day_missing_component=sum(
                            sources[partner][e][k] is None for e in day_candidates
                        ),
                        nominal_gap_seconds=(
                            sources[partner][day_candidates[0]]["recorded_epoch"]
                            - a["recorded_epoch"]
                        )
                        * 86400
                        if len(day_candidates) == 1
                        else None,
                        jpl_value_available=a[k] is not None,
                        usno_value_available=(b.get(k) is not None) if b else "",
                    )
                )
    return rows


def meridian(sources):
    out = defaultdict(list)
    for src, groups in sources.items():
        if not src.startswith("jpl-"):
            continue
        for r in groups.values():
            k = (
                src,
                r["target"],
                r["instrument"],
                r["ra_limb"],
                r["dec_limb"],
                r["ra_code"],
                r["dec_code"],
                daykey(r)[1].year,
            )
            out[k].append(r)
    for key, rs in sorted(out.items()):
        dates = [daykey(r)[1] for r in rs]
        yield dict(
            zip(
                (
                    "source",
                    "target",
                    "station_code",
                    "ra_limb",
                    "dec_limb",
                    "ra_equinox",
                    "dec_equinox",
                    "year",
                ),
                key,
                strict=True,
            ),
            first=min(dates),
            last=max(dates),
            epochs=len(rs),
            both_coordinates=sum(r[RA] is not None and r[DEC] is not None for r in rs),
        )


def magnitudes(sources):
    buckets = defaultdict(list)
    for src in (CAMC, TOKYO):
        for r in sources[src].values():
            target, day = daykey(r)
            buckets[
                src, target, r["origin"], r["scale"], day.year, (day.month - 1) // 3 + 1
            ].append(r)
    for (src, target, origin, scale, year, quarter), rs in sorted(buckets.items()):
        mags = [r["observed_magnitude"] for r in rs if r.get("observed_magnitude") is not None]
        yield dict(
            source=src,
            target=target,
            origin=origin,
            time_scale=scale,
            year=year,
            quarter=quarter,
            epochs=len(rs),
            reported=len(mags),
            missing=len(rs) - len(mags),
            median_mag=median(mags) if mags else "",
            marked_quality=sum(bool(r["quality"]) for r in rs),
        )


def exposures(db):
    exposures = defaultdict(list)
    for frame, raw in db.execute(
        "SELECT frame_id,metadata_json FROM images WHERE source_id='lco-archive'"
    ):
        m = json.loads(raw)
        key = tuple(m[k] for k in ("SITEID", "TELID", "INSTRUME", "DATE_OBS", "FILTER", "EXPTIME"))
        exposures[key].append((frame, m["RLEVEL"]))
    for key, versions in sorted(exposures.items()):
        yield dict(
            zip(
                ("site", "telescope", "instrument", "date_obs", "band", "seconds"), key, strict=True
            ),
            versions=len(versions),
            frames=len(set(f for f, _ in versions)),
            levels="/".join(str(x) for x in sorted({v for _, v in versions})),
            frame_ids=" ".join(str(x) for x in sorted({f for f, _ in versions})),
        )


def study(db, root):
    root.mkdir(parents=True, exist_ok=True)
    pairs, audit = jjmo(db)
    write(root, "mars", pairs)
    write(root, "calibration", audit)
    sources = load(db)
    days = {daykey(r) for r in sources["jpl-tokyo"].values()}
    write(root, "frames", frame_rows(sources["usno-w1"]))
    write(root, "phase", phase_rows(sources[TOKYO], days))
    write(root, "coincidences", coincidences(sources))
    write(root, "overlaps", overlaps(db, sources))
    write(root, "instruments", list(meridian(sources)))
    write(root, "brightness", list(magnitudes(sources)))
    write(root, "exposures", list(exposures(db)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        study(db, args.output)
