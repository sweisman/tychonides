"""Read the optical comparisons from the public SQLite release, without an ephemeris."""

import argparse
import csv
import json
import re
import sqlite3
from collections import defaultdict
from contextlib import closing
from fractions import Fraction
from pathlib import Path
from statistics import median

import longomontanus_mars as lm

HERE = Path(__file__).resolve().parent
HEV = "hevelius-machina-coelestis-vol2"
FLAM = "flamsteed-historia-coelestis-vol1"
OBS = {"TO", "O", "TE"}
FAMILIES = {"observed": OBS, "computed": {"C"}, "own": {"N"}}
# Deliberately literal. Do not infer any identification from the separation.
NAMES = {
    "Sirius",
    "Procyon",
    "Rigel",
    "Regulus",
    "Spica",
    "Castor",
    "Pollux",
    "Capella",
    "Arcturus",
    "Aldebaran",
    "Vindemiatrix",
    "Schedar",
    "the head of Pollux",
    "the Heart of Hydra",
}


def save(out, name, rows):
    rows = list(rows)
    out.mkdir(parents=True, exist_ok=True)
    with (out / (name + ".csv")).open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow(
                {k: round(float(v), 7) if isinstance(v, float) else v for k, v in row.items()}
            )
    print(name, len(rows), flush=True)


def catalog(db, source, condition):
    sql = (
        """select q.id,i.subject,q.locator,q.role,i.value_exact,q.printed_page,q.scientific_metadata_json
           from quantities q join interpretations i on q.id=i.quantity_id
           where q.source_id=? and """
        + condition
    )
    for key, sub, loc, role, value, page, raw in db.execute(sql, (source,)):
        m = json.loads(raw)
        line = int(re.search(r"line (\d+)", loc)[1])
        yield key, sub, line, role, value, page, m


def hevelius(db):
    for key, sub, line, _role, v, page, m in catalog(
        db, HEV, "json_extract(q.scientific_metadata_json,'$.register')='fixed_star_comparison'"
    ):
        code = re.sub("[ .]", "", m.get("printed_code") or "")
        block = (
            " ".join(map(str, m.get("endpoint_lines", [])))
            if m["endpoint_status"] == "partial_label"
            else ""
        )
        ref = m.get("reference_object")
        name = f"{sub} / {ref}" if sub in NAMES and ref in NAMES else ""
        yield dict(
            id=key,
            block=block,
            page=page,
            line=line,
            code=code,
            field=m["field"],
            named=name,
            value=Fraction(v) if v else None,
        )


def pairs(rows):
    blocks = defaultdict(list)
    for r in rows:
        if r["block"]:
            blocks[r["block"]].append(r)
    for block, group in blocks.items():
        h = [r["value"] for r in group if r["field"] == "Hevelius" and r["value"] is not None]
        others = [r for r in group if r["field"] == "other_author" and r["value"] is not None]
        if not h or not any(r["code"] in OBS | {"C", "N"} for r in others):
            continue
        names = {r["named"] for r in group}
        result = dict(
            block=block,
            page=group[0]["page"],
            named=group[0]["named"] if len(names) == 1 else "",
            n=len(h),
            hevelius=median(h),
            span=max(h) - min(h),
        )
        for prefix, codes in FAMILIES.items():
            values = [r["value"] for r in others if r["code"] in codes]
            result[prefix + "_count"] = len(values)
            result[prefix + "_gap"] = median(h) - median(values) if values else ""
        yield result


# Keyed to selected longitude identifiers and pages in the Ars Astronomica PDFs.
# These are worksheet readings. Passing the date screen never supplies a sign.
PRINTED_X_387 = {
    "f3b6df67": "From Aldebaran. The 7¼ hour in the comparison names the Regulus sight.",
    "608da93e": "Expected from the Regulus comparison. No explicit parallax step.",
}
WORKSHEETS = {
    "73eeb140": (
        454,
        "Right ascension reconsidered on the next page. The following 23″ is a separate change.",
    ),
    "84f0c799": (440, "Opposition calculation checked against the simple Sun."),
    "9df4ed35": (795, "Apparent at opposition by assumed daily motion."),
    "c5980f4e": (
        793,
        "Combined right ascensions at a chosen epoch of zero longitude parallax. One component adjusted.",
    ),
    "cfb0216c": (814, "Before longitude parallax."),
    "3f18ab6a": (814, "After adding 60 seconds of longitude."),
    "686f3e85": (816, "Before longitude parallax."),
    "a6d0426b": (816, "After adding 70 seconds of longitude."),
    "00b88914": (818, "Earlier limited value compared after a time transfer."),
    "aafe63fc": (819, "Limited true place following a 50 second addition and time transfer."),
    "9bdfd230": (818, "Different instant before time transfer."),
    "fe84b251": (949, "Apparent before combined correction."),
    "7b4c5fec": (948, "Different solution with refraction added to the stellar distance."),
    "dd6ad508": (949, "After combined correction of 315 seconds in longitude."),
    "a41a51ca": (950, "After combined correction of 143 seconds and rounding."),
    "a71c0f71": (950, "Before combined correction."),
    "9bc50269": (405, "Opposition by daily motion. The parallax entry below applies to latitude."),
    "cbc1f461": (397, "Opposition with a different stated clock."),
}


def mars_log(db, out):
    rows = [
        r
        for r in lm.observations()
        if r["time_basis"].startswith("printed") and "1580" <= r["julian_date"] < "1598"
    ]
    by_id = {}
    dates = defaultdict(list)
    log = []
    for vol in range(10, 14):
        for (raw,) in db.execute(
            "select original_json from quantities where source_id=? and (json_extract(original_json,'$.subject')='Mars' or json_extract(original_json,'$.quantity')='angular_separation')",
            ("tycho-oo-" + str(vol),),
        ):
            a = json.loads(raw)
            if a.get("quantity") == "angular_separation" and {
                a.get("subject"),
                a.get("reference"),
            } == {"heart of Leo", "Spica"}:
                log.append(
                    dict(
                        volume=vol,
                        page=a["printed_page"],
                        role=a["role"],
                        value=a["normalized"]["magnitude"],
                        id=a["id"],
                    )
                )
            if a.get("subject") == "Mars":
                by_id[a["id"]] = a
                for d in a.get("source_date_claim_ids", []):
                    dates[d].append(a)
    save(out, "regulus-spica", sorted(log, key=lambda r: (r["volume"], r["page"], r["id"])))
    with (HERE.parent / "docs/figures/mars-1595-measurement-trace.csv").open(encoding="utf8") as f:
        trace = {r["longitude_id"]: r for r in csv.DictReader(f)}
    audit = []
    for r in rows:
        key = r["longitude_id"]
        a = by_id[key]
        epoch = db.execute(
            "select epoch_quantity_id from groups where id=?", (a["event_id"],)
        ).fetchone()[0]
        if a["role"] != r["role"] or epoch != r["epoch_id"]:
            raise ValueError(key)
        related = {x["id"]: x for d in a.get("source_date_claim_ids", []) for x in dates[d]}

        def related_ids(items, predicate):
            return " ".join(sorted(i for i, x in items.items() if predicate(x)))

        def correction(x):
            return x["quantity"] in {
                "refraction_angle",
                "parallax_angle",
                "net_refraction_parallax",
            } or x["quantity"].endswith("_correction")

        corrections = {i: x for i, x in related.items() if correction(x)}
        t = trace.get(key, {})
        event_id = a.get("event_id")
        pdf_page, note = WORKSHEETS.get(key[-8:], ("", ""))
        printed = PRINTED_X_387.get(key[-8:], "")
        clock = db.execute(
            "select json_extract(original_json,'$.normalized.magnitude') from quantities where id=?",
            (epoch,),
        ).fetchone()[0]
        audit.append(
            dict(
                date=r["julian_date"],
                volume=a["volume"],
                page=a["printed_page"],
                id=key,
                role=a["role"],
                clock=r["epoch_id"],
                clock_seconds=clock,
                longitude_degrees_exact=r["longitude_degrees_exact"],
                direct_epoch=a.get("calculation_epoch_id", ""),
                flags=" ".join(a.get("flags", [])),
                linked_corrections=related_ids(
                    corrections,
                    lambda x, event=event_id: bool(event) and x.get("event_id") == event,
                ),
                same_date_corrections=" ".join(sorted(corrections)),
                same_date_sights=related_ids(
                    related,
                    lambda x: (
                        x["quantity"] == "angular_separation" and x["role"] == "recorded_reading"
                    ),
                ),
                trace=t.get("result_kind", ""),
                review=t.get("corrections", "") or note or printed,
                pdf_page=pdf_page,
                printed_witness="https://archive.org/details/operaomniaedidit10brahuoft/page/n428/mode/1up"
                if printed
                else "",
            )
        )
    if sum(bool(r["pdf_page"]) for r in audit) != len(WORKSHEETS):
        raise ValueError("Check the selected worksheet IDs")
    if sum(bool(r["printed_witness"]) for r in audit) != len(PRINTED_X_387):
        raise ValueError("Check the January 1585 worksheet IDs")
    save(out, "mars-audit", audit)


def elapsed(a, b):
    return (b - a + 43200) % 86400 - 43200


def clocks(db):
    lines = defaultdict(dict)
    for key, sub, line, _role, v, page, m in catalog(
        db,
        FLAM,
        "i.subject in ('Jupiter satellites','Sun') and json_extract(q.scientific_metadata_json,'$.field') in ('pendulum','corrected')",
    ):
        group = lines[sub, line]
        if m["field"] in group:
            raise ValueError(key)
        group[m["field"]] = (key, v, m, page)
    for (sub, line), group in sorted(lines.items()):
        if "corrected" not in group:
            continue
        key, v, m, p = group["corrected"]
        raw, u, source, _ = group.get("pendulum", ("", None, {}, None))
        ids = m.get("source_date_claim_ids", [])
        complete = all(z.get("printed_scale") == "hour_minute_second" for z in (source, m))
        delta = elapsed(Fraction(u), Fraction(v)) if complete and u and v else ""
        yield dict(
            body=sub,
            page=p,
            line=line,
            table=m.get("table_line", ""),
            date_context=" ".join(ids),
            clock=raw,
            corrected=key,
            raw_scale=source.get("printed_scale", ""),
            corrected_scale=m.get("printed_scale", ""),
            change_seconds=delta,
        )


def instrument_pairs(rows):
    """Screen the Danzig journal by instrument and printed order, without using agreement."""
    angles, times, groups = defaultdict(list), defaultdict(list), defaultdict(list)
    sextant, quadrant = "Great Brass Sextant", "Small Brass Quadrant"
    for key, sub, line, _, value, page, meta in rows:
        slot = line, meta["instrument"]
        if meta["field"] == "instrument_angle":
            angles[slot].append((key, sub, value, page, meta))
        elif meta["field"] == "portable_clock" and value:
            times[slot].append(key)
    for (line, instrument), readings in sorted(angles.items()):
        if instrument != sextant or len(readings) != 1:
            continue
        key, subject, value, page, meta = readings[0]
        date_line = meta.get("date_line")
        other = meta.get("reference_object")
        if not (date_line and other and value):
            continue
        for step in (0, 1):
            slot = line + step, quadrant
            nearby = angles.get(slot, ())
            if len(nearby) != 1:
                continue
            qkey, target, height, _, qmeta = nearby[0]
            if not height or qmeta.get("date_line") != date_line:
                continue
            groups[date_line, subject, other, target, step].append(
                dict(
                    page=page,
                    date_line=date_line,
                    line=line,
                    step=step,
                    subject=subject,
                    reference=other,
                    target=target,
                    sextant=key,
                    quadrant=qkey,
                    separation=value,
                    quadrant_reading=height,
                    sextant_clock=" ".join(sorted(times[line, sextant])),
                    quadrant_clock=" ".join(sorted(times[slot])),
                )
            )
    for number, group in enumerate(groups.values(), 1):
        for pair in group:
            yield dict(group=number, count=len(group), **pair)


def write(db, out):
    rows = sorted(hevelius(db), key=lambda r: (r["line"], r["id"]))
    save(out, "hevelius-blocks", pairs(rows))
    save(
        out,
        "hevelius-entries",
        (r for r in rows if r["field"] == "Hevelius" or r["code"] in OBS | {"C", "N"}),
    )
    mars_log(db, out)
    save(out, "greenwich-clocks", clocks(db))
    journal = catalog(
        db,
        HEV,
        "json_extract(q.scientific_metadata_json,'$.register')='journal' "
        "and json_extract(q.scientific_metadata_json,'$.instrument') "
        "in ('Great Brass Sextant','Small Brass Quadrant')",
    )
    save(out, "danzig-pairs", instrument_pairs(journal))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        write(db, args.output)
