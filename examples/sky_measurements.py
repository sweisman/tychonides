"""Reconstruct the lunar and stellar comparisons in sky-research.md."""

import argparse
import calendar
import csv
import json
import math
import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from datetime import date
from fractions import Fraction
from pathlib import Path

if __package__:
    from .danica_readings import reading, revisions
else:
    from danica_readings import reading, revisions

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parent / "docs/figures"
T, U, B, L, A, R = (
    "tycho-oo-10",
    "tycho-oo-11",
    "brahe-progymnasmata-erara",
    "longomontanus-astronomia-danica",
    "riccioli-almagestum-novum-t1",
    "riccioli-astronomia-reformata",
)


def read(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(directory, name, rows):
    with (directory / f"sky-{name}.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def records(db, source, start, end, kind):
    for row in db.execute(
        """
        SELECT a.*, (SELECT json_group_array(json(c.value_json)) FROM quantity_contexts b
        JOIN contexts c USING(context_id,scope_id) WHERE b.id=a.id) AS ctx
        FROM catalogue a WHERE a.source_id=? AND a.printed_page BETWEEN ? AND ? AND a.quantity=?
        ORDER BY a.printed_page,a.id""",
        (source, start, end, kind),
    ):
        yield row, {c.get("record_type"): c for c in json.loads(row["ctx"]) if isinstance(c, dict)}


def parallax(h, d):
    angle = math.radians(h)
    return 3600 * math.degrees(math.atan2(math.cos(angle), d - math.sin(angle)))


def parallax_rows(db):
    # Panel and distance alone do not recover the ordering of the individual rows.
    # Retain the printed layout, and check the multiset in each panel and column.
    catalog = Counter()
    reviewed = {k: r for k, r in revisions().items() if r["page"] == "281"}
    printed_cells = {}
    alternate = {}
    for row, ctx in records(db, L, 279, 281, "parallax_angle"):
        column = ctx["source_table_column"]["distance_as_printed"] or "Sun"
        if row["id"] in reviewed:
            cell = reviewed.pop(row["id"])
            distance = 1288 if column == "Sun" else int(column)
            altitude = int(cell["argument"].removesuffix("°"))
            if cell["subject"] != row["subject"] or cell["heading"] != (
                "Mean parallax of the Sun" if column == "Sun" else f"{column} semidiameters"
            ):
                raise ValueError("Danica parallax column changed")
            _, seconds = reading(
                row["id"],
                row["expression"],
                row["value_exact"],
                row["printed_page"],
                f"{altitude}°",
                row["role"],
            )
            if row["role"] == "editorial_variant":
                alternate[altitude, distance] = int(seconds)
                continue
            value = int(seconds)
            printed_cells[altitude, distance] = value
        elif row["role"] == "historical_input":
            minutes, seconds = row["expression"].replace("|", " ").split()[:2]
            value = int(minutes) * 60 + int(seconds)
        else:
            raise ValueError("Unreviewed Danica parallax entry")
        catalog[row["printed_page"], column, value] += 1
    if reviewed or set(alternate) != {(85, 52), (86, 1288), (89, 52)}:
        raise ValueError("Recheck the Danica parallax revisions")
    result = []
    for panel in read(HERE / "sky_parallax_cells.csv"):
        p = int(panel.pop("page"))
        h = int(panel.pop("altitude"))
        for key, s in panel.items():
            d = 1288 if key == "Sun" else int(key)
            if (h, d) in printed_cells and int(s) != printed_cells.pop((h, d)):
                raise ValueError("Printed Danica parallax moved to a different row")
            catalog[p, key, int(s)] -= 1
            theory = parallax(h, d)
            result.append(
                dict(
                    page=p,
                    altitude_deg=h,
                    distance_earth_radii=d,
                    printed_arcsec=int(s),
                    model_arcsec=round(theory, 4),
                    printed_minus_model_arcsec=round(int(s) - theory, 4),
                    editorial_arcsec=alternate.get((h, d), ""),
                    # The editor qualifies only the last alternative as approximate.
                    conjectural=(h, d) == (89, 52),
                )
            )
    if printed_cells or any(catalog.values()) or len(result) != 930:
        raise ValueError(
            f"Unreconciled parallax entries {[(k, v) for k, v in catalog.items() if v][:6]}"
        )
    return result


def eclipse_rows(db):
    # Include predictions even where the only entry is a visibility description.
    events = {}
    for cid, raw in db.execute(
        """SELECT context_id,value_json FROM contexts WHERE source_id=?
        AND json_extract(value_json,'$.record_type')='source_ephemeris_eclipse_prediction'""",
        (A,),
    ):
        c = json.loads(raw)
        key = c["date_expression"], c["subject"]
        if key in events:
            raise ValueError(key)
        events[key] = dict(
            year=c["year"],
            month=list(calendar.month_name).index(c["month_name"]),
            day=c["day"],
            body=c["subject"],
            calendar=c["calendar"] or "unspecified",
            context_id=cid,
            date_as_printed=c["date_expression"],
            classification=c.get("extent_or_classification_as_printed"),
            time_or_visibility=c.get("time_or_visibility_as_printed"),
            extent_id="",
            digits="",
            clock_id="",
            since_previous_days="",
        )
    for kind in ("calculation_epoch", "eclipse_extent"):
        for row, ctx in records(db, A, 389, 392, kind):
            if row["role"] != "historical_prediction":
                continue
            c = ctx["source_ephemeris_eclipse_prediction"]
            event = events[c["date_expression"], c["subject"]]
            if kind == "eclipse_extent":
                event.update(extent_id=row["id"], digits=row["value_exact"])
            else:
                event.update(clock_id=row["id"])
    result = sorted(events.values(), key=lambda r: (r["year"], r["month"], r["day"] or 0))
    previous = {}
    for row in result:
        if row["year"] > 1700:
            continue
        body = row["body"]
        # Suppress intervals ending or starting on a doubtful day.
        if row["day"] is None or row["calendar"] != "Gregorian":
            previous.pop(body, None)
            continue
        d = date(row["year"], row["month"], row["day"])
        if body in previous:
            row["since_previous_days"] = (d - previous[body]).days
        previous[body] = d
    if len(result) != 502 or sum(bool(r["extent_id"]) for r in result) != 364:
        raise ValueError("Check the ephemeris canon")
    return result


def disk(digits):
    """Equal apparent radii and uniform brightness, as a geometric illustration."""
    z = 1 - digits / 12
    return math.acos(z) / math.pi, (2 / math.pi) * (math.acos(z) - z * math.sqrt(1 - z * z))


def latitude_balance():
    """XI p. 157, following the author's own subtractions in arcminutes."""
    center = ((15 * 60 + 20) + (14 * 60 + 47)) / 2
    for name, latitude, refraction, predicted in [
        ("recorded", 298, 5, 61.5),
        ("parallax alone", 298, 5, 47),
        ("latitude alone", 312.5, 5, 61.5),
        ("refraction alone", 298, 19.5, 61.5),
    ]:
        south = 34 * 60 + 5.5 - (center - refraction)
        apparent = 23 * 60 + 18 - south
        measured = latitude - apparent
        yield dict(
            case=name,
            refraction_arcmin=refraction,
            true_latitude_arcmin=latitude,
            south_declination_arcmin=south,
            apparent_latitude_arcmin=apparent,
            inferred_parallax_arcmin=measured,
            predicted_parallax_arcmin=predicted,
            residual_arcmin=predicted - measured,
        )


def occultation():
    rad = math.radians
    lat, dec = map(rad, [48.25, 13 + 46 / 60])
    # In the author's approximation the right ascension of the Sun is fixed.
    for h in (7.25, 9 + 25 / 60, 17.5):
        cosh = (math.sin(rad(h)) - math.sin(lat) * math.sin(dec)) / (math.cos(lat) * math.cos(dec))
        H = math.degrees(math.acos(cosh))
        for branch, sign in (("rising", -1), ("setting", 1)):
            arc = (146 + 11 / 60 + sign * H - (308 + 34 / 60)) % 360
            yield dict(regulus_deg=h, branch=branch, minutes_after_noon=round(arc * 4, 3))


# Hevelius's predicted day(s), and Riccioli's assessment of Grimaldi's observations.
# A single '=' records agreement/favor, not a separately timed extremum.
LIMITS = {
    1651: "10:29=~29 11:25=26 12:23=",
    1652: "1:19= 2:16= 5:9= 6:5= 7:3= 7:30=? 8:26= 9:23= 11:17= 12:15=>15",
    1653: "1:12=>=13 2:8-9=>10 3:8=11 4:4-5=>7 5:2=>4 6:26=later 7:23= 8:20=>20 12:8=>8",
    1654: "1:5=~6 3:28=>29 4:25=>26 5:22=>24 6:19=>20 8:13= 11:4=",
    1655: "2:22= 4:18=later 5:16=17 6:12=>=13 7:10= 8:7=8",
    1656: "5:8=later 6:5= 7:29=>Aug1",
}


def limits(db):
    monthly = {}
    for row, ctx in records(db, R, 173, 176, "ecliptic_longitude"):
        if row["subject"] != "maximum libration of Palus Maeotis":
            continue
        arg = ctx["source_calculation_argument"]
        key = arg["year"], list(calendar.month_name).index(arg["month_name"])
        if key in monthly:
            raise ValueError(key)
        monthly[key] = row["id"]
    if len(monthly) != 1212:
        raise ValueError("Check monthly table")
    for y, items in LIMITS.items():
        for item in items.split():
            month, data = item.split(":")
            m = int(month)
            forecast, report = data.split("=", 1)
            category = (
                "unpaired" if report == "?" else "supports" if report in ("", "~29") else "later"
            )
            yield dict(
                year=y,
                month=m,
                forecast=forecast,
                report=report or "supports",
                assessment=category,
                forecast_time={
                    (1651, 10): "just before noon",
                    (1653, 3): "before noon",
                    (1653, 5): "midday",
                    (1655, 8): "before noon",
                }.get((y, m), ""),
                stated_indicator={
                    (1652, 7, "3"): "Grimaldus stationary",
                    (1652, 8, "26"): "Grimaldus nearest limb",
                    (1652, 9, "23"): "Grimaldus nearest limb",
                    (1652, 11, "17"): "Grimaldus nearest limb",
                    (1652, 12, "15"): "Crisium withdrawing on 13, Grimaldus stationary 16-19",
                    (1653, 2, "8-9"): "Crisium withdrawing on 10",
                    (1653, 6, "26"): "Crisium unchanged through July 1",
                    (1653, 8, "20"): "Grimaldus approaching on 19",
                    (1653, 12, "8"): "Grimaldus approaching on 8",
                    (1654, 1, "5"): "Grimaldus",
                    (1654, 3, "28"): "Crisium withdrawing on 29, then stationary four days",
                    (1654, 4, "25"): "Crisium withdrawing on 26",
                    (1654, 11, "4"): "Grimaldus nearest limb",
                    (1655, 2, "22"): "Grimaldus stationary",
                    (1655, 4, "18"): "Crisium stationary on 19",
                }.get((y, m, forecast), ""),
                month_argument_id=monthly[y, m],
            )


def lunar_examples():
    # Convert everything to arcseconds from Aries before adding corrections.
    first = (90 * 3600 + 54 * 60 + 22) - (4 * 3600 + 40 * 60 + 16) + (7 * 60 + 13)
    second = 91 * 3600 + 60 + 35 - ((4 * 3600 + 10 * 60 + 41) + (29 * 60 + 36))
    copenhagen = (57 * 3600 + 10 * 60 + 20) + (8 * 60 + 9) + (7 * 3600 + 25 * 60 + 28)
    return [
        dict(
            case="1587 first", calculated_arcsec=first, comparison_arcsec=86 * 3600 + 21 * 60 + 30
        ),
        dict(
            case="1587 second", calculated_arcsec=second, comparison_arcsec=86 * 3600 + 21 * 60 + 30
        ),
        dict(
            case="1608 orbit",
            calculated_arcsec=copenhagen,
            comparison_arcsec=64 * 3600 + 16 * 60 + 20,
        ),
        dict(
            case="1608 ecliptic",
            calculated_arcsec=copenhagen + 158,
            comparison_arcsec=64 * 3600 + 16 * 60 + 20,
        ),
    ]


# Identify objects by explicit historical names and descriptions, before inspecting coordinates.
LABELS = {
    ("Leo", 8): "The Lion's heart, Regulus",
    ("Vir", 14): "Spica",
    ("Boo", 15): "Arcturus in fimbria",
    ("CMa", 1): "The most brilliant, in the mouth: Sirius",
    ("CMi", 2): "Procyon, on the thigh",
    ("Cnc", 6): "In the southern arm",
    ("Hya", 1): "The preceding one in the head",
    ("Cnc", 0): "Above the bend of the southern claw",
    ("Cnc", -1): "Following the tip of the southern claw",
}


def coordinates(db):
    labels = LABELS.copy()
    rubrics = {
        "Leo": "LEO",
        "Vir": "VIRGO",
        "Boo": "BOOTES",
        "CMa": "CANIS MAIOR",
        "CMi": "CANIS MINOR",
        "Cnc": "CANCER",
        "Hya": "HYDRA",
    }
    for r in read(HERE / "sky_star_candidates.csv"):
        labels[r["abbr"], int(r["ordinal"])] = r["label"]
        rubrics[r["abbr"]] = r["rubric"]
    chosen = {(rubrics[abbr], label): (abbr, i) for (abbr, i), label in labels.items()}
    places = []
    for r in read(HERE / "stellar-catalog-places.csv"):
        key = (r["constellation"], int(r["ordinal"]))
        if key in labels:
            places.append(
                dict(
                    author=r["author"],
                    constellation=key[0],
                    earlier_ordinal=key[1],
                    label=labels[key],
                    lon=float(Fraction(r["lon"])) if r["lon"] else "",
                    lat=float(Fraction(r["lat"])) if r["lat"] else "",
                    mag=r["mag"],
                    lon_id=r["lon_id"],
                    lat_id=r["lat_id"],
                    mag_id=r["mag_id"],
                )
            )
    counts = Counter()
    for r, c in records(db, R, 109, 122, "stellar_magnitude_class"):
        if r["subject"] != "fixed stars":
            continue
        counts[r["role"]] += 1
        if r["role"] != "adopted_value":
            continue
        label = c.get("source_table_row", {}).get("designation_as_printed")
        key = chosen.get((c["source_constellation_rubric"]["designation"], label))
        if key is None:
            continue
        if c["source_catalogue_epoch"]["year"] != 1700:
            raise ValueError(label)
        a, b = sorted(
            db.execute(
                """SELECT a.id, a.quantity, a.expression, a.value_exact,
            a.signed_value_exact FROM catalogue a JOIN locus_quantities l ON a.id=l.quantity_id
            WHERE l.locus_id=(SELECT locus_id FROM locus_quantities WHERE quantity_id=?)
            AND a.quantity IN ('ecliptic_longitude','ecliptic_latitude')""",
                (r["id"],),
            ),
            key=lambda q: q["quantity"],
        )
        sign = "♈♉♊♋♌♍♎♏♐♑♒♓".index(b["expression"][0])
        places.append(
            dict(
                author="riccioli",
                constellation=key[0],
                earlier_ordinal=key[1] if key[1] > 0 else "",
                label=label,
                lon=30 * sign + float(Fraction(b["value_exact"])) / 3600,
                lat=float(Fraction(a["signed_value_exact"])) / 3600,
                mag=r["expression"],
                lon_id=b["id"],
                lat_id=a["id"],
                mag_id=r["id"],
            )
        )
    if counts["adopted_value"] != 1451 or counts["source_alternative"] != 18:
        raise ValueError(counts)
    by_key = {(r["author"], r["constellation"], r["label"]): r for r in places}
    if len(by_key) != len(places) or len(places) != 263:
        raise ValueError(f"Missing or duplicate identification {len(places)}")
    for r in places:
        baseline = by_key.get(("brahe", r["constellation"], r["label"]))
        r["delta_lon_arcmin"] = (
            round(60 * ((r["lon"] - baseline["lon"] + 180) % 360 - 180), 4)
            if baseline and "" not in (r["lon"], baseline["lon"])
            else ""
        )
        r["delta_lat_arcmin"] = (
            round(60 * (r["lat"] - baseline["lat"]), 4)
            if baseline and "" not in (r["lat"], baseline["lat"])
            else ""
        )
        r["same_class"] = (
            r["mag"] == baseline["mag"] if baseline and baseline["mag"] and r["mag"] else ""
        )

    return places


def cross_track(start, stop, point):
    def unit(row):
        x, y = map(math.radians, [row["lon"], row["lat"]])
        return math.cos(x) * math.cos(y), math.sin(x) * math.cos(y), math.sin(y)

    a, b, c = unit(start), unit(stop), unit(point)
    n = [a[i - 2] * b[i - 1] - a[i - 1] * b[i - 2] for i in range(3)]
    return math.degrees(math.asin(sum(x * y for x, y in zip(n, c, strict=True)) / math.hypot(*n)))


def alignment(places, hydra_ordinal=1):
    rows = []
    for author in ("brahe", "longomontanus", "riccioli"):
        lookup = {r["label"]: r for r in places if r["author"] == author}
        for idx in [6, 0, -1] if author == "riccioli" else [6]:
            first = LABELS["Cnc", idx]
            second = LABELS["CMi", 2]
            target = next(
                r["label"]
                for r in places
                if r["author"] == author
                and r["constellation"] == "Hya"
                and r["earlier_ordinal"] == hydra_ordinal
            )
            x = cross_track(lookup[first], lookup[second], lookup[target])
            rows.append(
                dict(
                    author=author,
                    cancer_candidate=first,
                    procyon=second,
                    hydra_candidate=target,
                    hydra_class=lookup[target]["mag"],
                    signed_offset_deg=round(x, 5),
                )
            )
    return rows


def nova():
    places = read(HERE / "new-star-places.csv")
    adopted = next(p for p in places if p["kind"] == "adopted")

    def delta(p, key):
        return float(Fraction(p[key]) - Fraction(adopted[key]))

    for r in places:
        if r["kind"] == "determination":
            east = delta(r, "longitude_arcseconds_exact") * math.cos(
                math.radians(float(adopted["latitude_arcseconds_exact"]) / 3600)
            )
            north = delta(r, "latitude_arcseconds_exact")
            yield dict(
                number=r["number"],
                page=r["printed_page"],
                lon_id=r["longitude_id"],
                lat_id=r["latitude_id"],
                east_arcsec=round(east, 3),
                north_arcsec=north,
                separation_arcsec=round(math.hypot(east, north), 3),
            )


def precision_meaning(page, expression):
    if page == 456:
        return (
            "coarseness of pole distances"
            if "degree" in expression
            else "Schedar distance discrepancy"
        )
    if page == 657:
        return (
            "agreement of solutions" if expression == "same minute" else "hypothetical radius error"
        )
    if page == 614:
        if expression in ("half a minute", "a quarter of that"):
            return "precision claimed after changing sights and subdivisions"
        return "limits of earlier Kassel instruments"
    return {
        384: "difference between solutions",
        388: "position accuracy claim",
        396: "position accuracy claim",
        425: "hypothetical parallax against apparent diameter",
        442: "claimed instrumental sensitivity to displacement",
        443: "constancy of separation",
        450: "claimed detectability with large quadrant",
        453: "upper altitude approximation",
        457: "agreement of star distances across sites",
        507: "claimed accuracy of distances in the Hajek and Munoz comparison",
        524: "desired positional accuracy in time reduction",
        545: "constancy of Mastlin's repeated thread alignments",
        587: "earlier claim of no detectable motion",
        588: "constancy of repeated star distance",
        590: "earlier claim of no detectable motion",
        598: "possible error in distance measurement",
        603: "possible deviation due to sight alignment",
        613: "constancy in longitude or latitude",
        615: "limits of early instrument in parallax discussion",
        631: "estimated residual error of refraction correction",
        634: "uncertainty of observed altitudes or pole",
        635: "proposed upper limit for Kassel errors",
        636: "confidence limit in altitude measurement",
        686: "sensitivity of parallax to distance errors",
        689: "loss of precision in calculation",
        707: "claimed constancy of place",
    }[page]


def qualifications(db):
    for r, c in records(db, B, 380, 710, "stated_angular_precision"):
        if r["subject"] != "New Star of 1572":
            continue
        context = next((k for k in c if k and k != "source_numerical_qualification"), None)
        yield dict(
            page=r["printed_page"],
            id=r["id"],
            expression=r["expression"],
            arcsec=r["value_exact"],
            context=context or "see printed discussion",
            meaning=precision_meaning(r["printed_page"], r["expression"]),
        )
    uid, expr = db.execute(
        "SELECT id,expression FROM catalogue WHERE source_id=? AND quantity='stated_angular_precision' AND subject='New Star of 1572' AND printed_page IS NULL",
        (B,),
    ).fetchone()
    yield dict(
        page="",
        id=uid,
        expression=expr,
        arcsec="",
        context="printed_erratum",
        meaning="not an observation",
    )


def comet():
    log = read(HERE / "comet-1577-distances.csv")
    # Almagestum Novum II, seventh argument, nos. 1-6. Printed half minutes preserved.
    for day, star, t, g in [
        ("11-16", "Aquila", 1080, 1070.5),
        ("11-21", "Aquila", 634, 640),
        ("11-28", "Pegasus", 760, 765),
        ("11-30", "Pegasus", 620, 625),
        ("12-01", "Pegasus", 554, 555),
        ("12-31", "Pegasus", 828, 840),
    ]:
        when = "1577-" + day
        candidates = [
            r
            for r in log
            if r["julian_date"] == when
            and (("Pegasus" in r["star"]) if star == "Pegasus" else "Vulture" in r["star"])
        ]
        yield dict(
            date=when,
            star_group=star,
            tycho_arcmin=t,
            gemma_arcmin=g,
            gemma_minus_tycho_arcmin=g - t,
            log_candidates=" ".join(r["id"] for r in candidates),
            candidate_arcmin=" ".join(
                str(Fraction(r["separation_arcsec"]) / 60) for r in candidates
            ),
        )


def altitude_pair(upper, lower, pole):
    return (
        60
        * (2 * pole - upper - lower)
        / (math.cos(math.radians(upper)) + math.cos(math.radians(lower)))
    )


def kassel():
    for change in (0, 2, 3):
        for lower in (2.5, 3):
            yield dict(
                lower_minutes=lower,
                latitude_change_minutes=change,
                horizontal_parallax_arcmin=round(
                    altitude_pair(79.5, 23 + lower / 60, 51 + (16 + change) / 60), 4
                ),
            )


def horizons():
    for r in read(HERE / "maestlin-eclipse-ephemeris.csv"):
        total = float(r["sun_airless_deg"]) + float(r["moon_airless_deg"])
        # An illustrative limb displaced 16 arcmin from center and a tilted skyline.
        for limb in (-16, 0, 16):
            for skyline in (0, 30):
                yield dict(
                    ut=r["ut_gregorian"],
                    combined_skyline_arcmin=skyline,
                    limb_above_center_arcmin=limb,
                    combined_lift_arcmin=round(120 + skyline - limb - 60 * total, 4),
                )


def spica():
    for adopted in (0, 32 / 52, 46 / 52, 48 / 52, 51 / 60):
        for years in (0, 10):
            yield dict(
                rate_arcmin_per_year=round(adopted, 6),
                years=years,
                hesse_minus_log_arcmin=round(57 + years * adopted - 67, 4),
                hesse_minus_note_arcmin=round(57 + years * adopted - 52, 4),
            )


def results(db):
    places = coordinates(db)
    return dict(
        triangles=triangles(),
        fading=fade(db),
        parallax=parallax_rows(db),
        eclipses=eclipse_rows(db),
        limits=list(limits(db)),
        occultation=list(occultation()),
        latitude=list(latitude_balance()),
        examples=lunar_examples(),
        digits=[
            dict(
                digits=d,
                obscured_arc_fraction=round(disk(d)[0], 6),
                obscured_area_fraction=round(disk(d)[1], 6),
            )
            for d in range(13)
        ],
        stars=places,
        alignment=[r for i in (1, 2, 3) for r in alignment(places, i)],
        nova=list(nova()),
        precision=list(qualifications(db)),
        comet=list(comet()),
        kassel=list(kassel()),
        horizons=list(horizons()),
        spica=list(spica()),
    )


def triangles():
    result = []
    for name, a, b, h, printed in [
        ("KDE", 5800, 2900, 91 + 14 / 60 + 42 / 3600, 26 * 3600 + 18 * 60 + 43),
        ("DCE", 100000, 6541, 108 + 3 / 60 + 56 / 3600, 3 * 3600 + 29 * 60 + 16),
        ("ABC", 2174, 2174, 133 + 4 / 60 + 48 / 3600, None),
        ("BEC", 102217, 3988, 161 + 19 / 60 + 31 / 3600, 41 * 60 + 25),
    ]:
        x = a - b * math.cos(math.radians(h))
        y = b * math.sin(math.radians(h))
        angle = math.degrees(math.atan2(y, x)) * 3600
        result.append(
            dict(
                angle=name if printed else "base of ABC",
                first_side=a,
                second_side=b,
                included_degrees=h,
                opposite_side=round(math.hypot(x, y), 4),
                derived_arcsec=round(angle, 3),
                stated_arcsec=printed,
                difference_arcsec=round(angle - printed, 3) if printed else "",
            )
        )
    return result


def fade(db):
    ids = defaultdict(list)
    for row, _ in records(db, B, 300, 693, "stellar_magnitude_class"):
        if row["subject"] == "New Star of 1572" and row["role"] == "recorded_reading":
            ids[int(row["value_exact"])].append((row["printed_page"], row["id"]))
    if sum(map(len, ids.values())) != 15:
        raise ValueError("Check magnitude reports")
    return [
        dict(
            first_month=a,
            last_month=b,
            comparison=c,
            early_ids=" ".join(i for p, i in ids[c] if p in (300, 301)),
            retrospective_ids=" ".join(i for p, i in ids[c] if p in (486, 487)),
        )
        for a, b, c in [
            ("1572-11", "1572-11", "Venus"),
            ("1572-12", "1572-12", "Jupiter"),
            ("1573-01", "1573-01", "between Jupiter and first class"),
            ("1573-02", "1573-03", 1),
            ("1573-04", "1573-05", 2),
            ("1573-07", "1573-08", 3),
            ("1573-10", "1573-11", 4),
            ("1573-12", "1574-01", 5),
            ("1574-02", "1574-02", 6),
            ("1574-03", "1574-03", "disappeared"),
        ]
    ]


def atlas(data, out):
    content = (HERE / "sky_atlas_template.html").read_text(encoding="utf-8")
    raw = json.dumps(data["stars"], separators=(",", ":")).replace("<", "\\u003c")
    (out / "sky-atlas.html").write_text(content.replace("/*DATA*/", raw), encoding="utf-8")


def plot(data, out):
    import matplotlib.pyplot as plt
    import numpy as np

    blue = "#195478"
    rust = "#a23d18"
    teal = "#007567"

    def start(title):
        f, axs = plt.subplots(2, 1, figsize=(10, 7.6), layout="constrained")
        f.suptitle(title, fontsize=17, fontweight="bold", color="#183144")
        for ax in axs:
            ax.spines[:].set_visible(False)
            ax.grid(axis="y", alpha=0.25)
            ax.set_axisbelow(True)
            ax.tick_params(length=0)
        return f, *axs

    def finish(f, name):
        f.savefig(out / f"sky-{name}.png", dpi=130)
        plt.close(f)

    f, ax, bx = start("Lunar parallax in the Astronomia Danica")
    for d in range(52, 61):
        vals = [r for r in data["parallax"] if r["distance_earth_radii"] == d]
        ax.plot(
            [r["altitude_deg"] for r in vals],
            [r["printed_arcsec"] / 60 for r in vals],
            color=blue if d == 52 else rust if d == 60 else "#a1b7c2",
            lw=1.6 if d in (52, 60) else 0.85,
        )
    ax.text(0, 68, "52 Earth radii", color=blue)
    ax.text(0, 51, "60 Earth radii", color=rust)
    last = next(
        r for r in data["parallax"] if r["distance_earth_radii"] == 52 and r["altitude_deg"] == 89
    )
    minutes, seconds = divmod(last["printed_arcsec"], 60)
    ax.annotate(
        f"Printed at 89°\n{minutes}′{seconds:02d}″ at 52 Earth radii",
        xy=(89, last["printed_arcsec"] / 60),
        xytext=(88, 36),
        ha="right",
        color=blue,
        arrowprops={"arrowstyle": "->", "color": blue},
    )
    ax.set(ylim=(0, 75), xlim=(0, 90), ylabel="Printed angle (arcmin)", xlabel="Altitude (degrees)")
    grid = np.array(
        [
            [
                r["printed_minus_model_arcsec"]
                for r in data["parallax"]
                if r["distance_earth_radii"] == d
            ]
            for d in [1288, *range(52, 61)]
        ]
    )
    im = bx.imshow(grid, vmin=-3, vmax=3, cmap="RdBu_r", aspect="auto", interpolation="nearest")
    bx.grid(False)
    bx.set_yticks(range(10), ["Sun", *range(52, 61)])
    bx.set_xticks([0, 15, 30, 46, 61, 77, 92], ["0", "15", "30", "45", "60", "75", "90"])
    bx.set(
        xlabel="Altitude (degrees), including repeated panel boundaries",
        ylabel="Distance (Earth radii)",
    )
    bx.set_title(
        "Printed minus geometric parallax  ·  color saturates at ±3 arcseconds",
        loc="left",
        fontsize=11,
    )
    for k in (30.5, 61.5):
        bx.axvline(k, color="black", lw=0.5)
    f.colorbar(im, ax=bx, label="Arcseconds", extend="both")
    finish(f, "geometry")

    f, ax, bx = start("Two kinds of recurrence in Riccioli")
    years = list(range(1485, 1701))
    moon = Counter(r["year"] for r in data["eclipses"] if r["body"] == "Moon")
    sun = Counter(r["year"] for r in data["eclipses"] if r["body"] == "Sun")
    ax.bar(years, [moon[y] for y in years], width=1, color=blue, label="Lunar")
    ax.bar(
        years,
        [sun[y] for y in years],
        width=1,
        bottom=[moon[y] for y in years],
        color=rust,
        label="Solar",
    )
    ax.set(
        xlim=(1484, 1701),
        xlabel="Year as printed  ·  a blank indicates no listed event",
        ylabel="Predictions",
        ylim=(0, 6.6),
    )
    ax.legend(frameon=False, ncol=2, loc="upper left")
    for k, (name, label, color) in enumerate(
        [
            ("supports", "Supports date", blue),
            ("later", "Later limit", rust),
            ("unpaired", "No comparison", teal),
        ]
    ):
        a = [r for r in data["limits"] if r["assessment"] == name]
        bx.scatter(
            [r["month"] + (int(r["forecast"].split("-")[0]) - 15) / 36 for r in a],
            [r["year"] for r in a],
            marker=["o", ">", "x"][k],
            s=65,
            label=label,
            color=color,
        )
    bx.set_xticks(range(1, 13), calendar.month_abbr[1:])
    bx.set_yticks(range(1651, 1657))
    bx.set(
        xlim=(0.5, 12.5),
        ylim=(1656.5, 1650),
        xlabel="Month of predicted maximum withdrawal of Mare Crisium",
    )
    bx.legend(loc="upper left", ncol=3, frameon=False)
    finish(f, "returns")

    f, ax, bx = start("The star of 1572 and the comet of 1577")
    for r in data["fading"]:
        if isinstance(r["comparison"], int):
            a, b = [date.fromisoformat(r[k] + "-01") for k in ("first_month", "last_month")]
            start_month = (a.year - 1573) * 12 + a.month
            end_month = (b.year - 1573) * 12 + b.month
            ax.plot(
                [start_month - 0.45, end_month + 0.45],
                [r["comparison"]] * 2,
                lw=6,
                color=blue,
                solid_capstyle="butt",
            )
    ax.set_xticks(
        [1, 3, 5, 7, 9, 11, 13, 15],
        ["Jan 1573", "Mar", "May", "Jul", "Sep", "Nov", "Jan 1574", "Mar"],
    )
    ax.set_yticks(range(1, 7))
    ax.set(xlim=(0.5, 15.5), ylim=(6.5, 0.5), ylabel="Visual class")
    ax.set_title("Tycho's comparisons  ·  gaps indicate transitions", loc="left", fontsize=11)
    ax.text(15.3, 5.7, "disappeared", ha="right", fontsize=9)
    bx.axhline(0, color="0.5", lw=0.9)
    for k, r in enumerate(data["comet"]):
        y = r["gemma_minus_tycho_arcmin"]
        bx.vlines(k, 0, y, color=rust, lw=2)
        bx.plot(k, y, "o", color=rust)
    bx.set_xticks(range(6), [f"{r['star_group']}\n{r['date'][5:]}" for r in data["comet"]])
    bx.set(
        ylabel="Gemma minus Tycho (arcmin)",
        ylim=(-12, 14),
        xlim=(-0.5, 5.5),
        xlabel="Month and day in 1577  ·  unequal intervals",
    )
    bx.set_title("Comet distances as compared in Almagestum Novum II", loc="left", fontsize=11)
    finish(f, "stars")
    # Read each drawing in its own units. The occultation is a strip of
    # illuminated width, without an assumed lunar phase, radius or position angle.
    from matplotlib.patches import Circle, Arc, Rectangle

    f, axs = plt.subplots(
        3, 1, figsize=(10, 9.8), layout="constrained", height_ratios=[1, 0.83, 1.05]
    )
    f.suptitle(
        "Three different ways to measure an eclipse",
        fontsize=17,
        fontweight="bold",
        color="#183144",
    )
    ax, bx, cx = axs
    ax.set_title("Equal disks  ·  the red arc is the covered part of the solar rim", loc="left")
    ax.set(xlim=(-1.3, 9.5), ylim=(-1.7, 1.34), aspect="equal")
    ax.axis("off")
    for x, d in zip([0, 4, 8], [3, 6, 9], strict=True):
        ax.add_patch(Circle((x, 0), 1, facecolor="#ffd790", edgecolor="#a77318"))
        z = 1 - d / 12
        moon = Circle((x + 2 * z, 0), 1, facecolor=blue, edgecolor="none")
        moon.set_clip_path(ax.patches[-1])
        ax.add_patch(moon)
        arc, area = disk(d)
        ax.add_patch(Arc((x, 0), 2, 2, theta1=-180 * arc, theta2=180 * arc, lw=4, color=rust))
        ax.plot([x + 2 * z - 1, x + 1], [0, 0], color="white", lw=3, marker="|")
        ax.text(
            x,
            -1.15,
            f"{d} digits  ·  {d / 12:.0%} diameter\n{arc:.1%} of rim  ·  {area:.1%} of area",
            va="top",
            ha="center",
        )
    bx.set_title("Aldebaran  ·  the yellow strip spans one illuminated width", loc="left")
    bx.axis("off")
    bx.set(xlim=(-2.2, 2.25), ylim=(-0.65, 2.55))
    for i, (offset, label) in enumerate([(None, "glare"), (1 / 3, "third"), (1, "whole")]):
        y = 2 - i
        r = data["occultation"][2 * i]
        h, m = divmod(r["minutes_after_noon"], 60)
        bx.text(-2.18, y, f"{h:.0f}h {m:04.1f}m after noon", va="center")
        bx.add_patch(Rectangle((-1, y - 0.28), 1, 0.56, color="#ffd790"))
        if offset is not None:
            bx.plot([0, offset], [y, y], color=blue, ls=":")
            bx.scatter([offset], [y], marker="*", s=190, color=blue)
        bx.text(
            1.24,
            y,
            "Star unseen" if not offset else f"Gap of {label} width",
            va="center",
            color=blue,
        )
    cx.set_title(
        "Tübingen  ·  combined lift required for a two-degree sum of apparent heights", loc="left"
    )
    for skyline, color in [(0, blue), (30, rust)]:
        curves = []
        for limb in (-16, 0, 16):
            a = [
                r
                for r in data["horizons"]
                if r["combined_skyline_arcmin"] == skyline and r["limb_above_center_arcmin"] == limb
            ]
            curves.append([r["combined_lift_arcmin"] for r in a])
        xs = range(len(a))
        cx.fill_between(xs, curves[0], curves[2], alpha=0.16, color=color)
        cx.plot(xs, curves[1], color=color, label=f"Skyline +{skyline} arcmin")
    cx.set_xticks(xs[::2], [r["ut"][-5:] for r in a[::2]])
    cx.set(
        ylabel="Required lift (arcmin)",
        xlabel="UT on July 17, 1590 Gregorian  ·  bands vary one limb by ±16 arcmin",
    )
    cx.legend(frameon=False)
    finish(f, "contacts")

    f, axs = plt.subplots(2, 2, figsize=(11, 9), layout="constrained")
    f.suptitle(
        "Which comparisons survive a change of assumption?",
        fontsize=17,
        fontweight="bold",
        color="#183144",
    )
    (ax, bx), (cx, ex) = axs
    for item in axs.flat:
        item.spines[:].set_visible(False)
        item.grid(alpha=0.2)
        item.tick_params(length=0)
    ax.set_title("Six positions relative to the adopted place", loc="left")
    ax.set(
        xlim=(-36, 36),
        ylim=(-36, 36),
        aspect="equal",
        xlabel="East (arcsec)",
        ylabel="North (arcsec)",
    )
    ax.add_patch(Circle((0, 0), 30, facecolor="none", edgecolor=rust, ls="--", lw=1.5))
    ax.text(21, 25, "30 arcsec", color=rust, ha="center")
    ax.plot(0, 0, "+", color=rust)
    for r in data["nova"]:
        x, y = r["east_arcsec"], r["north_arcsec"]
        ax.plot(x, y, "o", color=blue)
        ax.text(x - 2, y + 2, str(r["number"]), ha="right")
    bx.set_title("Kassel  ·  change the assumed pole height", loc="left")
    for lower, color in [(2.5, blue), (3, rust)]:
        a = [r for r in data["kassel"] if r["lower_minutes"] == lower]
        bx.plot(
            [r["latitude_change_minutes"] + 16 for r in a],
            [r["horizontal_parallax_arcmin"] for r in a],
            "o-",
            color=color,
            label=f"Lower height 23° {lower:g}′",
        )
    bx.axhline(0, color=".4", lw=1)
    bx.set(
        xlabel="Pole height (arcmin beyond 51 degrees)",
        ylabel="Implied horizontal parallax (arcmin)",
        xticks=[16, 17, 18, 19],
    )
    bx.legend(frameon=False)
    cx.set_title("Spica  ·  shift the Hesse epoch by ten years", loc="left")
    a = sorted(
        [r for r in data["spica"] if r["years"] == 10], key=lambda r: r["rate_arcmin_per_year"]
    )
    for tag, label, color in [("log", "18°07′", blue), ("note", "17°52′", rust)]:
        cx.plot(
            [r["rate_arcmin_per_year"] * 60 for r in a],
            [r[f"hesse_minus_{tag}_arcmin"] for r in a],
            "o-",
            label=f"Against {label}",
            color=color,
        )
    cx.set(xlabel="Assumed rate (arcsec per year)", ylabel="Hesse minus place in Libra (arcmin)")
    cx.axhline(0, color=".4", lw=1)
    cx.legend(frameon=False)
    ex.set_title("Cancer to Procyon  ·  direction of Hydra", loc="left")
    for i, r in enumerate(data["alignment"][:5]):
        color = [blue, teal, rust, rust, rust][i]
        x = r["signed_offset_deg"]
        ex.hlines(i, 0, x, color=color)
        ex.plot(x, i, "o", color=color)
        ex.text(x + 0.12, i, f"{x:.2f}°", color=color, va="center")
    ex.set_yticks(
        range(5),
        [
            "Tycho · arm",
            "Longomontanus · arm",
            "Riccioli · arm",
            "Riccioli · bend",
            "Riccioli · tip",
        ],
    )
    ex.set(xlim=(0, 8.5), ylim=(4.5, -0.5), xlabel="Signed cross-track distance (degrees)")
    finish(f, "comparisons")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("--output", type=Path, default=FIGURES)
    parser.add_argument("--plot", action="store_true")
    args = parser.parse_args()
    with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        data = results(db)
    args.output.mkdir(parents=True, exist_ok=True)
    for key, rows in data.items():
        write(args.output, key, rows)
    if args.plot:
        atlas(data, args.output)
        plot(data, args.output)
