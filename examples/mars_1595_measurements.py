"""Trace the 1595 Mars longitudes to the timed distances and compare the distances at Hven."""

import argparse
import csv
from collections import defaultdict
from contextlib import closing
from datetime import date
from fractions import Fraction
import math
from pathlib import Path
import sqlite3

import numpy as np

import mars_kassel as kassel
import mars_opposition_reductions as opposition
from mars_parallax_ephemeris import fetch
from mars_parallax_select import clock
from mars_select import clean, date_claim
from printed_predictions import write_csv

HERE = Path(__file__).resolve().parent
PREFIX = "mars-1595-measurement"
STARS = {
    "bright star of Aries": ("Ari", 9884),
    "first of Aries": ("I", 8832),
    "Aldebaran": ("Tau", 21421),
    "eye of Taurus": ("Tau", 21421),
    "bright foot of Gemini": ("Gem", 31681),
    "bright shoulder of Orion": ("Ori", 27989),
    "bright side of Perseus": ("Per", 15863),
    "Capella": ("Cap", 24608),
    "first star in wing of Pegasus": ("Peg", 113963),
    "bright star of jaw of Cetus": ("Cet", 14135),
    "head of Medusa": ("Med", 14576),
    "northern horn of Taurus": ("Horn", 25428),
}
SEPT30 = date(1595, 9, 30)


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def cases():
    source = {
        r["longitude_id"]: r for r in read(HERE.parent / "docs/figures/mars-1595-results.csv")
    }
    rows = []
    for case in read(HERE / f"{PREFIX}-cases.csv"):
        r = source.pop(case["longitude_id"])
        rows.append(
            {
                **{
                    k: r[k]
                    for k in (
                        "julian_date",
                        "printed_page",
                        "longitude_expression",
                        "longitude_degrees_exact",
                    )
                },
                **case,
            }
        )
    if source:
        raise ValueError("The case review omits selected 1595 longitudes")
    return rows


def select(db):
    """Select the recorded distances on the study nights, including neighboring control series."""
    dates = {r["julian_date"] for r in cases()}
    found = []
    sql = """SELECT q.id,q.printed_page,q.reference_object,q.expression,q.value_exact,q.event_id,
                  g.clock_quantity_id, q.role
           FROM catalogue q JOIN groups g ON g.id=q.event_id
           WHERE q.volume=12 AND q.printed_page BETWEEN 442 AND 460
             AND q.subject='Mars' AND q.quantity='angular_separation' AND q.status='exact'
             AND q.unit='arcsecond'
             AND q.role IN ('recorded_reading','repeated_reading','cancelled_reading')"""
    for id_, page, star, expr, value, event, clock_id, role in db.execute(sql):
        day, part, _, why = date_claim(db, id_)
        if why:
            # The heading on p. 445 specifies the last day of September, morning.
            if page != 445 or star not in ("bright star of Aries", "bright shoulder of Orion"):
                continue
            day, part = SEPT30, "morning"
        if day.isoformat() not in dates:
            continue
        printed, seconds = clock(db, event)
        if not seconds:
            raise ValueError(f"Unreviewed missing clock for {id_}")
        corrected = db.execute(
            """SELECT id,expression,value_exact FROM catalogue
            WHERE event_id=? AND quantity='recorded_clock' AND role='printed_correction'
            AND status='exact' AND unit='second_of_time'""",
            (event,),
        ).fetchall()
        if len(corrected) > 1:
            raise ValueError(f"Multiple corrected clocks for {id_}")
        corrected_id, corrected_label, corrected_seconds = (
            corrected[0] if corrected else ("", "", "")
        )
        h = Fraction(corrected_seconds or seconds)
        am = part == "morning" or day == SEPT30
        offset = h - 43200 if am else h
        if not am and h < 3 * 3600:
            # The October 27 evening table continues past 12 hours on the dial.
            if day != date(1595, 10, 27):
                raise ValueError(f"Unreviewed clock rollover for {id_}")
            offset += 43200
        instrument = "distance instrument unspecified"
        flag = "struck in the source" if role == "cancelled_reading" else ""
        if "doubtful" in expr or "among clouds" in expr:
            flag = (
                "source marks distance doubtful"
                if "doubtful" in expr
                else "distance marked among clouds"
            )
        if day == date(1595, 10, 16):
            instrument = "sextant"
            if h == 20110:
                flag = "5:35 1/6 in the 3 o'clock sequence; epoch uncertain"
        if day == date(1595, 10, 27) and not am:
            instrument = "new sextant"
        if day == date(1595, 12, 18):
            if h >= 8.8 * 3600:
                instrument = "new sextant"
            elif h >= 7.5 * 3600:
                instrument = "old sextant"
        code, hip = STARS[star]
        found.append(
            dict(
                id=id_,
                julian_date=day.isoformat(),
                printed_page=page,
                daypart=part,
                reference=star,
                star_code=code,
                hip=hip,
                expression=clean(expr),
                arcseconds=value,
                clock_id=clock_id,
                clock_expression=printed,
                clock_seconds=seconds,
                corrected_clock_id=corrected_id,
                corrected_clock_expression=clean(corrected_label),
                corrected_clock_seconds=corrected_seconds,
                seconds_from_noon=str(offset),
                instrument=instrument,
                qualification=flag,
            )
        )
    return sorted(
        found, key=lambda r: (r["julian_date"], Fraction(r["seconds_from_noon"]), r["id"])
    )


def jd(row):
    return kassel.instant({**row, "site": "Uraniborg"})


def refresh_ephemeris(raw):
    epochs = sorted({f"{jd(r):.6f}" for r in raw if not r["qualification"]})
    known = {r["jd_ut"]: r for r in kassel.read("mars-kassel-ephemeris.csv")}
    local = HERE / f"{PREFIX}-ephemeris.csv"
    if local.exists():
        known.update({r["jd_ut"]: r for r in read(local)})
    missing = [e for e in epochs if e not in known]
    for e, (a, d, r) in zip(missing, fetch(missing) if missing else [], strict=True):
        known[e] = dict(
            jd_ut=e, ra_degrees=f"{a:.7f}", dec_degrees=f"{d:.7f}", distance_au=f"{r:.10f}"
        )
    rows = [known[e] for e in epochs]
    write_csv(HERE / f"{PREFIX}-ephemeris.csv", rows[0].keys(), rows)


def sky_model():
    sky = kassel.Sky()
    for r in read(HERE / f"{PREFIX}-ephemeris.csv"):
        sky.mars[r["jd_ut"]] = (
            kassel.unit(np.deg2rad(float(r["ra_degrees"])), np.deg2rad(float(r["dec_degrees"]))),
            float(r["distance_au"]) * kassel.AU_IN_EARTH_RADII,
        )
    for r in read(HERE / "stellar-catalog-hipparcos.csv"):
        # Hipparcos tangent-plane proper motions, positions at epoch J1991.25.
        dec = float(r["dec_1991"])
        sky.stars[r["hip"]] = dict(
            ra_degrees=float(r["ra_1991"])
            + 8.75 * float(r["pm_ra"]) / (3600000 * math.cos(math.radians(dec))),
            dec_degrees=dec + 8.75 * float(r["pm_dec"]) / 3600000,
            pm_ra_mas_per_year=r["pm_ra"],
            pm_dec_mas_per_year=r["pm_dec"],
        )
    return sky


def associated(row, case):
    if row["julian_date"] != case["julian_date"] or row["star_code"] not in case[
        "stellar_series"
    ].split(","):
        return False
    if row["julian_date"] == "1595-10-25" and row["daypart"] != "morning":
        return False
    if row["julian_date"] == "1595-10-27" and row["daypart"] == "morning":
        return False
    # First reading in the later tables named in the longitude calculations.
    first_seconds = {
        "1595-10-26": 10 * 3600 + 53 * 60,
        "1595-10-27": 11 * 3600 + 29 * 60,
        "1595-10-28": 10 * 3600 + 35 * 60 + 30,
        "1595-12-18": 7 * 3600 + 34 * 60,
    }
    return Fraction(row["seconds_from_noon"]) >= first_seconds.get(row["julian_date"], -43200)


def plot_residuals(output, readings):
    """Plot each comparable reading in a linked stellar series once."""
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    nights = defaultdict(list)
    for r in readings:
        if r["longitude_series_ids"] and r["measured_minus_computed_arcmin"] != "":
            nights[r["julian_date"]].append(r)
    fig, ax = plt.subplots(figsize=(9, 3.8), layout="constrained")
    days = sorted(nights)
    for i, day in enumerate(days):
        group = sorted(nights[day], key=lambda r: (float(r["jd_ut"]), r["id"]))
        values = np.array([float(r["measured_minus_computed_arcmin"]) for r in group])
        x = np.linspace(-0.29, 0.29, len(values)) if len(values) > 1 else np.zeros(1)
        ax.scatter(i + x, values, s=14, color="#00777a", alpha=0.72, linewidths=0)
        ax.hlines(np.median(values), i - 0.34, i + 0.34, color="#743621", lw=2)
    ax.axhline(0, color="0.4", lw=0.8, ls="--", zorder=0)
    ax.set_xticks(
        range(len(days)),
        [date.fromisoformat(d).strftime("%b %d") for d in days],
        rotation=45,
        ha="right",
    )
    ax.set_ylabel("Observed minus computed distance (arcminutes)")
    ax.set_title(f"Mars to the reference stars on {len(days)} observing dates in 1595")
    ax.legend(
        handles=[
            Line2D([], [], lw=0, marker="o", markersize=5, color="#00777a", label="Star distance"),
            Line2D([], [], color="#743621", lw=2, label="Median on that date"),
        ],
        loc="lower right",
        frameon=False,
    )
    fig.savefig(output / f"{PREFIX}-residuals.png", dpi=160)
    plt.close(fig)


def measurements(raw, reviews):
    sky = sky_model()
    readings = []
    for r in raw:
        links = [case["longitude_id"] for case in reviews if associated(r, case)]
        reason = r["qualification"]
        computed = bare = None
        if not reason:
            t = jd(r)
            computed, _, _ = sky.view("Uraniborg", t, str(r["hip"]))
            bare, _, _ = sky.view("Uraniborg", t, str(r["hip"]), air=None)
        measured = float(Fraction(r["arcseconds"]))
        readings.append(
            dict(
                **r,
                longitude_series_ids=" ".join(links),
                jd_ut="" if reason else f"{t:.6f}",
                computed_refracted_arcsec="" if reason else f"{computed:.3f}",
                measured_minus_computed_arcmin=""
                if reason
                else f"{(measured - computed) / 60:.4f}",
                refracted_minus_airless_arcsec="" if reason else f"{computed - bare:.3f}",
            )
        )
    return readings


def trace(reviews, readings):
    by_id = defaultdict(list)
    for r in readings:
        for k in r["longitude_series_ids"].split():
            by_id[k].append(r)
    out = []
    for case in reviews:
        selected = by_id[case["longitude_id"]]
        residuals = [
            float(r["measured_minus_computed_arcmin"]) for r in selected if not r["qualification"]
        ]
        out.append(
            dict(
                **case,
                site="Copenhagen"
                if case["result_kind"] == "Copenhagen alignment"
                else "derived epoch"
                if case["result_kind"] == "computed opposition"
                else "Uraniborg",
                distances_in_cited_series=len(selected),
                compared_distances=len(residuals),
                median_reading_minus_computed_arcmin=f"{np.median(residuals):.3f}"
                if residuals
                else "",
                median_absolute_difference_arcmin=f"{np.median(np.abs(residuals)):.3f}"
                if residuals
                else "",
            )
        )
    return out


def worksheets(db=None):
    """Load the cited historical premises, retaining signed direction in the source expression."""
    rows = read(HERE / f"{PREFIX}-worksheet.csv")
    groups = defaultdict(dict)
    for r in rows:
        if db is not None:
            actual = db.execute(
                """SELECT printed_page,quantity,subject,reference_object,role,
                 expression,value_exact,unit FROM catalogue WHERE id=? AND volume=12""",
                (r["quantity_id"],),
            ).fetchone()
            keys = (
                "printed_page",
                "quantity",
                "subject",
                "reference_object",
                "role",
                "expression",
                "value_exact",
                "unit",
            )
            if not actual or [str(x or "").replace("\xa0", " ") for x in actual] != [
                r[k] for k in keys
            ]:
                raise ValueError(f"Catalog worksheet mismatch for {r['quantity_id']}")
        group = groups[r["longitude_id"]]
        if r["field"] in group or r["unit"] != "arcsecond":
            raise ValueError(f"Unexpected field {r['field']}")
        group[r["field"]] = r
    return groups


def vector(longitude, latitude):
    return kassel.unit(*np.radians([longitude, latitude]))


def two_distances(v):
    """Intersect two small circles on the celestial sphere. The diagram places Mars west of Aldebaran."""
    stars = np.array(
        [vector(60 + v["Tau.lon"], -v["Tau.lat"]), vector(30 + v["Per.lon"], v["Per.lat"])]
    )
    foot = stars.T @ np.linalg.solve(
        stars @ stars.T, np.cos(np.radians([v["Tau.distance"], v["Per.distance"]]))
    )
    normal = np.cross(*stars)
    normal *= math.sqrt(1 - foot @ foot) / np.linalg.norm(normal)
    points = (foot + normal, foot - normal)
    longitudes = [math.degrees(math.atan2(y, x)) % 360 for x, y, _ in points]
    west = [lon for lon in longitudes if (lon - 60 - v["Tau.lon"] + 180) % 360 - 180 < 0]
    if len(west) != 1:
        raise ValueError("The two intersections do not identify one westward branch")
    return west[0]


def reconstructions(reviews, readings, groups):
    out = []
    for case in reviews:
        key = case["longitude_id"]
        if key not in groups:
            continue
        source = groups[key]
        v = {name: float(Fraction(r["value_exact"])) / 3600 for name, r in source.items()}
        target = float(Fraction(case["longitude_degrees_exact"]))
        day = case["julian_date"]

        def record(step, computed, expected, quantity, fields, basis, *, ref=case, src=source):
            out.append(
                dict(
                    julian_date=ref["julian_date"],
                    longitude_id=ref["longitude_id"],
                    step=step,
                    quantity=quantity,
                    comparison_basis=basis,
                    computed_degrees=f"{computed:.9f}",
                    printed_degrees=f"{expected:.9f}",
                    computed_minus_printed_arcsec=f"{(computed - expected) * 3600:.3f}",
                    input_ids=" ".join(src[name]["quantity_id"] for name in fields),
                )
            )

        def lon(ra, dec):
            return opposition.ecliptic(ra, dec, opposition.TYCHO_OBLIQUITY)[0]

        if "Per.lon" in v:
            record(
                "Two distances in ecliptic coordinates",
                two_distances(v),
                target,
                "longitude",
                list(v),
                "westward branch of the printed construction",
            )
            continue
        if "ra" not in v and "dec_low" in v:
            # The entry gives measurements but no adopted distances or star coordinates.
            # Show the envelope of single-star results for the documented declination range.
            for star in case["stellar_series"].split(","):
                series = [
                    r
                    for r in readings
                    if key in r["longitude_series_ids"].split() and r["star_code"] == star
                ]
                results = []
                for r in series:
                    for bound in ("dec_low", "dec_high"):
                        d = v[bound]
                        angle = opposition.ra_offset(
                            float(Fraction(r["arcseconds"])) / 3600, v[star + ".dec"], d
                        )
                        results.append(
                            (
                                lon(v[star + ".ra"] + (1 if star == "Ari" else -1) * angle, d),
                                r["id"],
                                bound,
                            )
                        )
                for label, (value, angle_id, bound) in (
                    ("low", min(results)),
                    ("high", max(results)),
                ):
                    record(
                        star + " single-distance longitude, " + label,
                        value,
                        target,
                        "longitude",
                        [star + ".ra", star + ".dec", bound],
                        "recorded declination bounds and star coordinates from another dated worksheet",
                    )
                    out[-1]["input_ids"] += " " + angle_id
            continue
        if "parallax" in v:
            record(
                "Apply printed parallax addition",
                30 + v["apparent"] + v["parallax"],
                target,
                "longitude",
                ["apparent", "parallax"],
                "apparent to true longitude",
            )
            continue
        if "ra" in v and "dec" in v:
            basis = {
                "1595-10-28": "last of two component solutions against adopted longitude",
                "1595-10-30": "20:20 component solution against about 20:00 recap",
                "1595-11-03": "final Gemini solution against adopted longitude",
            }.get(day, "printed equatorial coordinates")
            record(
                "Rotate printed right ascension and declination",
                lon(v["ra"], v["dec"]),
                target,
                "longitude",
                ["ra", "dec"],
                basis,
            )
        if "old1.ra" in v:
            for part in ("old1", "new"):
                record(
                    "Rotate " + part + " equatorial coordinates",
                    lon(v[part + ".ra"], v[part + ".dec"]),
                    target,
                    "longitude",
                    [part + ".ra", part + ".dec"],
                    "component solution against final adoption",
                )
            record(
                "Old minus new sextant limited right ascensions",
                v["old1.ra"] - v["new.ra"],
                20 / 3600,
                "right ascension difference",
                ["old1.ra", "new.ra"],
                "20 arcseconds stated on p. 460",
            )
        if "Tau.delta" in v:
            record(
                "Aldebaran right ascension minus resulting Mars right ascension",
                v["Tau.ra"] - v["Tau.result"],
                v["Tau.delta"],
                "right ascension difference",
                ["Tau.ra", "Tau.result", "Tau.delta"],
                "Aldebaran coordinates on p. 459",
            )
            for k in ("dec_low", "dec_high"):
                record(
                    "Rotate using recorded declination, " + k,
                    lon(v["ra"], v[k]),
                    target,
                    "longitude",
                    ["ra", k],
                    "measured declination bound",
                )
        if "cap_calculated" in v:
            record(
                "Capella independent distance check",
                v["cap_calculated"],
                v["cap_measured"],
                "angular separation",
                ["cap_calculated", "cap_measured"],
                "two source values, calculated minus measured",
            )
        for star in (
            "Ori",
            "Ari",
            "Tau",
            "Peg",
            "I",
            "Gem",
            "old1.Peg",
            "old1.Tau",
            "new.Ari",
            "new.Tau",
        ):
            dist = star + ".distance"
            result = star + ".result"
            if result not in v or dist not in v or "Tau.delta" in v:
                continue
            polar = "co_mars" in v
            dec_field = (
                "co_mars" if polar else star.split(".")[0] + ".dec" if "." in star else "dec"
            )
            star_dec = star + (".co" if polar else ".dec")
            d, s = (90 - v[dec_field], 90 - v[star_dec]) if polar else (v[dec_field], v[star_dec])
            offset = opposition.ra_offset(v[dist], s, d)
            computed = (
                v[star + ".ra"] + (1 if star.split(".")[-1] in ("Ari", "Peg", "I") else -1) * offset
            ) % 360
            basis = "printed triangle"
            if day in ("1595-10-28", "1595-10-30", "1595-11-03", "1595-11-23"):
                basis = "October 27 star coordinates carried forward"
                if day == "1595-11-23":
                    basis += "; compared with the single adopted Mars right ascension"
            record(
                "Right ascension from " + star,
                computed,
                v[result],
                "right ascension",
                [star + ".ra", star_dec, dist, dec_field, result],
                basis,
            )
    return out


def write_tables(output, db=None, figure=False, ephemeris=False):
    reviews = cases()
    raw = read(HERE / f"{PREFIX}-readings.csv")
    if db is not None:
        actual = select(db)
        if [{k: str(v) for k, v in r.items()} for r in actual] != raw:
            raise ValueError("Recorded distances or clocks differ from the released catalog")
        for case in reviews:
            found = db.execute(
                "SELECT printed_page,expression,value_exact FROM catalogue WHERE id=? AND volume=12",
                (case["longitude_id"],),
            ).fetchone()
            if (
                not found
                or str(found[0]) != case["printed_page"]
                or clean(found[1]) != case["longitude_expression"]
                or Fraction(found[2]) / 3600 + 30 != Fraction(case["longitude_degrees_exact"])
            ):
                raise ValueError(f"Catalog longitude mismatch for {case['longitude_id']}")
    if ephemeris:
        refresh_ephemeris(raw)
    groups = worksheets(db)
    rows = measurements(raw, reviews)
    table = trace(reviews, rows)
    for r in table:
        fields = groups.get(r["longitude_id"], {})
        r["worksheet_distance_ids"] = " ".join(
            x["quantity_id"] for k, x in fields.items() if k.endswith(".distance")
        )
        r["independent_check_ids"] = " ".join(
            x["quantity_id"] for k, x in fields.items() if k.startswith("cap_")
        )
        # Two worksheets repeat a specific instrument reading with the same named star, clock,
        # and distance. Repeated angles elsewhere in the same series can have different clocks.
        r["explicit_repeated_reading_id"] = {
            "assertion-v12-e12465198fe70aae5c47": "assertion-v12-d46c3f2d4b5cd14d33b6",
            "assertion-v12-f97d7c000c8cfd6baaee": "assertion-v12-0c2a81f68a1f00afa479",
        }.get(r["longitude_id"], "")
    for name, values in (
        ("comparisons", rows),
        ("trace", table),
        ("reconstructions", reconstructions(reviews, rows, groups)),
    ):
        write_csv(output / f"{PREFIX}-{name}.csv", values[0].keys(), values)
    if figure:
        plot_residuals(output, rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--catalog", type=Path, help="verify source quantities and dated selections in a release"
    )
    parser.add_argument(
        "--ephemeris", action="store_true", help="fetch any missing DE441 positions"
    )
    parser.add_argument("--figure", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.catalog:
        with closing(
            sqlite3.connect(f"{args.catalog.resolve().as_uri()}?mode=ro", uri=True)
        ) as connection:
            write_tables(args.output, connection, args.figure, args.ephemeris)
    else:
        write_tables(args.output, figure=args.figure, ephemeris=args.ephemeris)
