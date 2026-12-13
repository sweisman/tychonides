"""Compare the complete Riccioli stellar table with the two ordered 1600 catalogs.

The historical identifications live in stellar_crosswalk_order.csv. No positions
or magnitude values enter the linkage. The script refuses duplicate resolutions.
"""

import argparse
import csv
import json
import math
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from fractions import Fraction
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parent / "docs/figures"
RICCIOLI = "riccioli-astronomia-reformata"
SIGNS = "♈♉♊♋♌♍♎♏♐♑♒♓"
KINDS = {"ecliptic_longitude": "lon", "ecliptic_latitude": "lat", "stellar_magnitude_class": "mag"}
AUTHORS = ["brahe", "longomontanus"]
NOTES = {
    "Ari": "Belly reading uncertain. Below and within the head differ.",
    "Tau": "Right shoulder repeats at two locations. Pleiades names do not resolve the remaining descriptive entries.",
    "Gem": "Upper and lower Twins are Castor and Pollux.",
    "Cnc": "Praesepe and the Aselli precede the square.",
    "Leo": "Neck directions and the two drace readings depend on interpretation. Another row cites a different manuscript.",
    "Vir": "The girdle and its neighbor have shortened descriptions.",
    "Sco": "Northern and topmost forehead stars might exchange places. Row 8 reads as a refinement.",
    "Sgr": "The point and shaft differ. Rows 3 and 4 give alternate authorities for the point.",
    "Cap": "Upper horn plausibly completes the ordered horn sequence.",
    "Aqr": "The third class begins after Fomalhaut.",
    "Psc": "The earlier southern head and spine qualifiers are abbreviated or changed.",
    "UMi": "Shoulder is inferred from the sole missing corner of the quadrilateral.",
    "UMa": "First four body names may stand for the quadrilateral. The haunch and the back are particularly uncertain.",
    "Dra": "First bend and last bend ordinals have changed wording.",
    "Boo": "Forearm versus elbow and the side of the lower leg remain less certain.",
    "Her": "The lower qualifier drops out of the calf sequence.",
    "Lyr": "Middle versus origin of the horns.",
    "Cyg": "The dated 1600 entry occurs only in Longomontanus. The two unformed stars have abbreviated descriptions.",
    "Cas": "The bend and projection of the chair are abbreviated. Row 18 cites Longomontanus.",
    "Per": "The left heel is qualified differently. The shared northern horn has no earlier Perseus counterpart.",
    "Aur": "The revised right arm reading cites Longomontanus.",
    "Com": "The upper adjoining star has abbreviated wording.",
    "Oph": "Right and left knee each recur in classes 1 and 2. Neither is unique. Keep both possibilities outside paired counts.",
    "Ser": "The neck coil may be the bright star singled out in class 1.",
    "Aql": "Two unformed qualifiers are abbreviated.",
    "Del": "The fourth and the four are ambiguous.",
    "Peg": "The navel refers to Andromeda. The final two entries qualify other readings.",
    "And": "Upper versus lower shoulder and arm qualifiers are omitted.",
    "Cet": "Breast and unformed jaw qualifiers differ.",
    "Ori": "Ordinals of the belt may reverse. The end of this block resumes the shoulder and back group.",
    "Eri": "The last entry gives a report from navigators.",
    "Lep": "The shoulder is also called a thigh.",
    "Hya": "Two unformed head stars compete for the same description.",
}
PAIRED = {"candidate", "strict"}


def read(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def layout():
    return read(HERE / "stellar_crosswalk_order.csv")


def identify(order, earlier):
    """Validate the manual concordance against earlier keys, before accessing the angles."""
    inverse = defaultdict(list)
    counts = Counter()
    rubrics = {}
    for r in order:
        a = r["abbr"]
        counts[a] += 1
        if int(r["rank"]) != counts[a] or rubrics.setdefault(a, r["rubric"]) != r["rubric"]:
            raise ValueError("Invalid sequence within a constellation")
        ids = r["earlier_ordinals"].split()
        grade = r["grade"]
        if grade in PAIRED and len(ids) != 1:
            raise ValueError("A pair requires one earlier entry")
        if grade == "ambiguous" and not ids:
            raise ValueError("Missing ambiguity set")
        if grade not in PAIRED | {"ambiguous"} and ids:
            raise ValueError("Unexpected earlier designation")
        for i in ids:
            key = a + " " + i
            if key not in earlier:
                raise ValueError(f"Unknown earlier entry {key}")
            inverse[key].append(r)
    for key, entries in inverse.items():
        if len(entries) > 1 and any(r["grade"] != "ambiguous" for r in entries):
            raise ValueError(f"Multiple uses of resolved entry {key}")
    if len(counts) != 62 or len(order) != 1470 or len(earlier) != 778:
        raise ValueError("Check historical coverage")
    return inverse


def early_rows(db, inverse, places):
    out = []
    for r in places:
        key = r["constellation"] + " " + r["ordinal"]
        context = db.execute(
            "SELECT value_json FROM contexts WHERE context_id=?", (r["context"],)
        ).fetchone()
        c = json.loads(context[0])
        name = c["name_as_stated"] if r["author"] == "brahe" else c["designation"]
        refs = inverse[key]
        out.append(
            dict(
                key=key,
                abbr=r["constellation"],
                ordinal=r["ordinal"],
                author=r["author"],
                designation=name,
                grade=refs[0]["grade"] if refs else "unmatched",
                riccioli_ranks=" ".join(ref["rank"] for ref in refs),
                lon=number(r["lon"]),
                lat=number(r["lat"]),
                mag=r["mag"],
                lon_expression=r["lon_expression"],
                lat_expression=r["lat_expression"],
                mag_expression=r["mag_expression"],
                lon_id=r["lon_id"],
                lat_id=r["lat_id"],
                mag_id=r["mag_id"],
            )
        )
    if Counter(r["author"] for r in out) != {"brahe": 777, "longomontanus": 778}:
        raise ValueError("Check 1600 catalog coverage")
    return out


def number(value):
    return float(Fraction(value)) if value else ""


def longitude(row):
    if row and row["value_exact"] and row["expression"][0] in SIGNS:
        return 30 * SIGNS.index(row["expression"][0]) + number(row["value_exact"]) / 3600
    return ""


def source_rows(db):
    groups = defaultdict(dict)
    for q in db.execute(
        """
        SELECT a.id, a.expression, a.value_exact, a.signed_value_exact, a.role,
               a.printed_page, a.quantity, l.locus_id, q.original_json
        FROM catalogue a JOIN locus_quantities l ON a.id=l.quantity_id JOIN quantities q ON a.id=q.id
        WHERE a.source_id=? AND a.printed_page BETWEEN 109 AND 122
          AND a.subject='fixed stars' AND a.role IN ('adopted_value','source_alternative','editorial_variant')
          AND a.quantity IN ('ecliptic_longitude','ecliptic_latitude','stellar_magnitude_class')
    """,
        (RICCIOLI,),
    ):
        g = groups[q["locus_id"]]
        name = "editorial" if q["role"] == "editorial_variant" else KINDS[q["quantity"]]
        if name in g:
            raise ValueError(f"Ambiguous locus {q['locus_id']}")
        g[name] = dict(q)
    rows = {}
    for g in groups.values():
        lat = g["lat"]
        uid = lat["id"]
        if uid in rows:
            raise ValueError(uid)
        meta = {}
        for rec in db.execute(
            """SELECT c.value_json FROM quantity_contexts b
                JOIN contexts c USING(context_id,scope_id) WHERE b.id=?""",
            (uid,),
        ):
            c = json.loads(rec[0])
            meta[c.get("record_type")] = c
        if meta["source_catalogue_epoch"]["year"] != 1700:
            raise ValueError("Unexpected epoch")
        t = meta["source_table_row"]
        label = t.get("english_gloss_as_printed") or t["designation_as_printed"]
        lon = g.get("lon", {})
        mag = g.get("mag", {})
        edit = g.get("editorial", {})
        flags = set()
        for q in g.values():
            flags.update(json.loads(q["original_json"])["flags"])
        extras = []
        x, y = longitude(lon), lat["signed_value_exact"]
        if x == "":
            extras.append("longitude unavailable")
        if not y:
            extras.append("latitude unavailable")
        if not mag.get("value_exact"):
            extras.append("no numerical magnitude")
        if "source_editorial_component_supply" in flags:
            extras.append("edition supplies sign")
        if edit:
            extras.append("editorial variant")
        if any("blank" in q["expression"] for q in g.values()):
            extras.append("blank component")
        certainty = meta.get("source_catalogue_certainty_class", {}).get("class_as_stated", "")
        if not certainty:
            extras.append("certainty unstated")
        record = dict(
            rubric=meta["source_constellation_rubric"]["designation"],
            designation=label,
            page=lat["printed_page"],
            role=lat["role"],
            certainty=certainty,
            lon=x,
            lat=number(y) / 3600 if y else "",
            mag=mag.get("value_exact") or "",
            lon_expression=lon.get("expression", ""),
            lat_expression=lat["expression"],
            mag_expression=mag.get("expression", ""),
            lon_id=lon.get("id", ""),
            lat_id=uid,
            mag_id=mag.get("id", ""),
            alternative_of=json.loads(lat["original_json"])["variant_of_id"] or "",
            editorial_id=edit.get("id", ""),
            editorial_component=edit.get("quantity", ""),
            editorial_value=edit.get("expression", ""),
            limits=", ".join(extras),
        )
        record["edition_lon"] = record["lon"]
        record["edition_lat"] = record["lat"]
        # The normalized quantities use two editorial replacements. Restore
        # the literal degree component for the primary printed comparisons.
        if edit:
            if "8 [recte: 18]" in record["lon_expression"]:
                record["lon"] = 240 + 8 + 17 / 60 + 7 / 3600
            elif "75 [recte: 70]" in record["lat_expression"]:
                record["lat"] = -(75 + 35 / 60)
            else:
                raise ValueError("Review editorial variant")
        rows[uid] = record
    return rows


def difference(a, b, wrap=False):
    if a == "" or b == "":
        return ""
    delta = a - b
    if wrap:
        delta = (delta + 180) % 360 - 180
    return round(delta * 60, 5)


def separation(p, q):
    """Great-circle separation in arcminutes, using the ecliptic frames as printed."""
    if any(r[k] == "" for k in ("lon", "lat") for r in (p, q)):
        return ""
    x, y = math.radians(p["lat"]), math.radians(q["lat"])
    d = math.radians(p["lon"] - q["lon"])
    s = math.sin((x - y) / 2) ** 2 + math.cos(x) * math.cos(y) * math.sin(d / 2) ** 2
    return round(120 * math.degrees(math.asin(math.sqrt(min(1, s)))), 5)


def comparison(p, q, prefix):
    return {
        prefix + "_lon_arcmin": difference(p["lon"], q.get("lon", ""), True),
        prefix + "_lat_arcmin": difference(p["lat"], q.get("lat", "")),
        prefix + "_distance_arcmin": separation(p, q) if q else "",
        prefix + "_mag": q.get("mag", ""),
        prefix + "_class_match": ("yes" if p["mag"] == q["mag"] else "no")
        if p["mag"] and q.get("mag")
        else "",
    }


def calibrate(rows, earlier):
    """Compare class 2 entries to class 1 anchors in the same constellation.

    Only strict identifications are used for calibration. Both earlier catalogs
    use exactly the same first-class stars. Latitude stays unchanged.
    """
    calibrators = defaultdict(list)
    for r in rows:
        if (
            r["grade"] == "strict"
            and r["certainty"] == 1
            and all(r[a + "_lon_arcmin"] != "" for a in AUTHORS)
        ):
            calibrators[r["abbr"]].append(r)
    for r in rows:
        a = r["abbr"]
        key = a + " " + r["earlier_ordinals"]
        anchors = calibrators[a] if r["grade"] in PAIRED and r["certainty"] == 2 else []
        r["anchors"] = " ".join(star["rank"] for star in anchors)
        for author in AUTHORS:
            field = author + "_lon_arcmin"
            shift = median(star[field] for star in anchors) if anchors else ""
            r[author + "_local_shift"] = shift
            r[author + "_local_residual"] = (
                round(r[field] - shift, 5) if shift != "" and r[field] != "" else ""
            )
            ref = earlier.get((author, key)) if r["grade"] in PAIRED else None
            r[author + "_shifted_distance"] = (
                separation(r, {**ref, "lon": ref["lon"] + 84.45 / 60})
                if ref and ref["lon"] != ""
                else ""
            )


def assemble(db):
    order = layout()
    places = read(HERE / "stellar-catalog-places.csv")
    inv = identify(order, {r["constellation"] + " " + r["ordinal"] for r in places})
    early = early_rows(db, inv, places)
    earlier = {(r["author"], r["key"]): r for r in early}
    later = source_rows(db)
    ranks = {r["latitude_id"]: r["abbr"] + " " + r["rank"] for r in order}
    if len(later) != len(order) or later.keys() != ranks.keys():
        raise ValueError("Review the Riccioli table order")
    out = []
    for ref in order:
        a = ref["abbr"]
        uid = ref["latitude_id"]
        row = later[uid]
        if row["rubric"] != ref["rubric"] or (row["role"] == "source_alternative") != (
            ref["grade"] == "alternative"
        ):
            raise ValueError("Source rubric or role changed")
        parent = row["alternative_of"]
        if parent and later[parent]["rubric"] != row["rubric"]:
            raise ValueError("Unexpected variant relationship")
        item = dict(
            key=ranks[uid],
            abbr=a,
            rank=ref["rank"],
            grade=ref["grade"],
            earlier_ordinals=ref["earlier_ordinals"],
            **row,
            parent=ranks[parent] if parent else "",
            note=NOTES.get(a, ""),
        )
        item["catalog_certainty"] = item["certainty"]
        # The continuation caption names both classes. The actual change
        # of heading occurs only after Fomalhaut, the 41st Aquarius entry.
        if a == "Aqr" and 18 <= int(item["rank"]) <= 41:
            item["certainty"] = 2
            item["note"] = (
                "The class 3 heading follows Fomalhaut. The edition continues class 2 here."
            )
            if item["catalog_certainty"] != 2:
                item["limits"] = (item["limits"] + ", catalog certainty differs").strip(", ")
        if ref["grade"] == "reference":
            item["note"] = {
                "Peg": "Compare And 1, the head of Andromeda.",
                "Per": "Compare Tau 21, the northern horn, also assigned to Auriga in 1600.",
            }[a]
        for author in AUTHORS:
            key = a + " " + ref["earlier_ordinals"]
            old = earlier.get((author, key), {}) if ref["grade"] in PAIRED else {}
            item.update(comparison(item, old, author))
        item.update(comparison(item, later.get(parent, {}), "adopted"))
        out.append(item)
    calibrate(out, earlier)
    return early, out


def summaries(rows):
    for author in AUTHORS:
        for scope, pool in [
            ("all pairs", PAIRED),
            ("strict", {"strict"}),
            ("candidate", {"candidate"}),
        ]:
            pairs = [r for r in rows if r["grade"] in pool]
            common = [r for r in pairs if all(r[a + "_local_residual"] != "" for a in AUTHORS)]
            extras = {
                "both local tests": common,
                "both with two anchors": [r for r in common if len(r["anchors"].split()) >= 2],
                "both using release certainty": [r for r in common if r["catalog_certainty"] == 2],
            }
            for cat in ("all", "no supplied sign", "1", "2", "3", "4", "unstated", *extras):
                series = [
                    r
                    for r in pairs
                    if cat == "all"
                    or (cat == "no supplied sign" and "edition supplies sign" not in r["limits"])
                    or cat == str(r["certainty"] or "unstated")
                ]

                series = extras.get(cat, series)

                def values(key, author=author, series=series):
                    return [r[author + "_" + key] for r in series if r[author + "_" + key] != ""]

                def mid(x):
                    return round(median(x), 5) if x else ""

                x, y, m, d = map(
                    values, ("lon_arcmin", "lat_arcmin", "class_match", "distance_arcmin")
                )
                residuals = values("local_residual")
                yield dict(
                    author=author,
                    scope=scope,
                    certainty_or_filter=cat,
                    descriptions=len(series),
                    lon_count=len(x),
                    median_lon_arcmin=mid(x),
                    lat_count=len(y),
                    median_lat_arcmin=mid(y),
                    both_count=len(d),
                    median_distance_arcmin=mid(d),
                    class_count=len(m),
                    class_agree=m.count("yes"),
                    within_ten_of_84_45=sum(abs(v - 84.45) <= 10 for v in x),
                    shifted_median_distance=mid(values("shifted_distance")),
                    local_tests=len(residuals),
                    local_median_absolute_residual=mid([abs(v) for v in residuals]),
                    uniform_median_absolute_residual=mid(
                        [
                            abs(r[author + "_lon_arcmin"] - 84.45)
                            for r in series
                            if r[author + "_local_residual"] != ""
                        ]
                    ),
                )


def export(db, out):
    early, later = assemble(db)
    out.mkdir(parents=True, exist_ok=True)
    for filename, rows in [
        ("earlier", early),
        ("stars", later),
        ("summary", list(summaries(later))),
    ]:
        with (out / f"crosswalk-{filename}.csv").open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    template = (HERE / "stellar_crosswalk_view.html").read_text(encoding="utf-8")
    payload = json.dumps([early, later], separators=(",", ":")).replace("<", "\\u003c")
    (out / "crosswalk-catalogs.html").write_text(
        template.replace("/*DATA*/", payload), encoding="utf-8"
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("catalog", type=Path)
    cli.add_argument("--output", type=Path, default=FIGURES)
    args = cli.parse_args()
    with closing(
        sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)
    ) as connection:
        connection.row_factory = sqlite3.Row
        export(connection, args.output)
