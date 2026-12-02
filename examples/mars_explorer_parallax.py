"""Dated star-distance constraints and historical motion estimates for the Mars explorer."""

import math
from collections import defaultdict
from fractions import Fraction

import mars_parallax_1583 as early
import mars_parallax_1587 as late
from mars_parallax_1583_extension import extend_sky
from mars_select import clean
from refraction_tables import COLD


STAR_NAMES = {
    "21421": "Aldebaran",
    "25428": "Elnath (β Tauri)",
    "36850": "Castor",
    "37826": "Pollux",
    "49669": "Regulus",
    "32246": "ε Geminorum",
    "37740": "κ Geminorum",
    "57632": "Denebola",
    "60129": "η Virginis",
    "61941": "γ Virginis",  # noqa: RUF001 (Bayer designation)
    "65474": "Spica",
    "69673": "Arcturus",
}


def direction(vector, jd):
    x, y, z = late.of_date(vector, jd)
    return [round(math.degrees(math.atan2(y, x)) % 360, 7), round(math.degrees(math.asin(z)), 7)]


def citation(db, row, exact):
    found = db.execute(
        "SELECT source_id, printed_page, source_page_url, value_exact FROM catalogue WHERE id=?",
        (row["id"],),
    ).fetchone()
    if not found or str(found[1]) != row["printed_page"] or found[3] != exact or not found[2]:
        raise ValueError(f"Parallax input disagrees with the release: {row['id']}")
    return dict(id=row["id"], source=found[0], page=str(found[1]), url=found[2])


def worksheet_intervals(db, results):
    inputs = {(r["case"], r["field"]): r for r in late.read("mars-parallax-worksheet-inputs.csv")}
    intervals = defaultdict(list)
    for night, case, stars, cases, clocks in [
        (
            "1582-12-26",
            "dec_night",
            "Aldebaran and Castor / Regulus and Castor",
            ("dec26", "dec27"),
            ("8:30 p.m.", "7:15 a.m."),
        ),
        (
            "1583-01-17",
            "jan_foot_night",
            "Elnath (β Tauri)",
            ("jan_foot_pm", "jan_foot_am"),
            ("5:30 p.m.", "3:15 a.m."),
        ),
        (
            "1583-01-17",
            "jan_heart_night",
            "Regulus",
            ("jan_heart_pm", "jan_heart_am"),
            ("7:30 p.m.", "5:00 a.m."),
        ),
    ]:
        steps = {r["step"]: float(r["computed"]) for r in results if r["case"] == case}
        epochs = []
        for epoch, clock in zip(cases, clocks, strict=True):
            coords = {}
            for field in ("longitude", "latitude", "node_arc", "along_par"):
                r = inputs.get((epoch, field))
                if r:
                    coords[field] = citation(db, r, r["value_exact"]) | dict(
                        reading=clean(r["expression"]),
                        arcsec=r["value_exact"],
                    )
            epochs.append(dict(clock=clock, coords=coords))
        intervals[night].append(
            dict(
                stars=stars,
                epochs=epochs,
                apparent=steps["apparent westward motion"],
                printed_corrected=steps["westward motion with printed corrections"],
                rates={s: v for s, v in steps.items() if s.startswith("motion from ")},
            )
        )
    return intervals


def parallax_dataset(db, worksheet_results):
    nights = {}
    stellar_refraction = late.tycho_table()
    first = late.read("mars-parallax-1583-readings.csv") + late.read(
        "mars-parallax-1583-extension.csv"
    )
    for sky, evaluate, readings in [
        (extend_sky(), early.evaluate, first),
        (late.Sky(), late.evaluate, late.read("mars-parallax-readings.csv")),
    ]:
        by_night = defaultdict(list)
        for item in evaluate(sky, readings):
            by_night[item["key"][0]].append(item)
        for night, items in sorted(by_night.items()):
            items.sort(key=lambda i: (i["jd"], i["row"]["id"]))
            t0 = items[0]["jd"]
            field, rows = {}, []
            for item in items:
                r, jd = item["row"], item["jd"]
                hip, exact = r["hip"], r["separation_arcseconds_exact"]
                if hip not in field:
                    field[hip] = dict(
                        name=STAR_NAMES[hip],
                        direction=direction(late.star_direction(sky.stars[hip], t0), t0),
                        reference_arcsec=round(sky.distance(t0, hip, air=None), 4),
                    )
                geo = round(item["geocentric"], 4)
                motion = round(geo - field[hip]["reference_arcsec"], 4)
                bends, projections = {}, {}
                for name, air in (("none", None), ("cold", COLD), ("tycho", stellar_refraction)):
                    separation = sky.distance(jd, hip, air=air) if air else item["geocentric"]
                    bends[name] = round(separation - item["geocentric"], 3)
                    factor = sky.parallax_factor(jd, hip, air, separation)
                    projections[name] = dict(
                        historical=round(sky.tycho_parallax * factor, 3),
                        modern=round(sky.modern_parallax(jd) * factor, 3),
                    )
                rows.append(
                    citation(db, r, exact)
                    | dict(
                        night=night,
                        date=r["julian_date"],
                        session=item["key"][1],
                        star=STAR_NAMES[hip],
                        printed_star=r["star"],
                        hip=hip,
                        clock=clean(r["clock_expression"]),
                        origin=r["clock_origin"],
                        clock_basis=r["origin_basis"],
                        event_id=r["event_id"],
                        hours=round(early.into_night(r), 7),
                        jd_ut=round(jd, 8),
                        use=r.get("use", "parallax"),
                        reading=clean(r["expression"]),
                        observed_exact_arcsec=exact,
                        motion_arcsec=motion,
                        geocentric_arcsec=geo,
                        corrected_arcsec=round(float(Fraction(exact)) - motion, 4),
                        refraction_arcsec=round(item["refraction"], 3),
                        cold_refraction_arcsec=bends["cold"],
                        tycho_refraction_arcsec=bends["tycho"],
                        alternate_projections=projections,
                        modern_projected_arcsec=round(item["modern"], 3),
                        historical_projected_arcsec=round(item["tycho"], 3),
                        mars_direction=direction(sky.planet(jd)[0], jd),
                        star_direction=direction(late.star_direction(sky.stars[hip], jd), jd),
                    )
                )
            nights[night] = dict(
                jd_ut=round(t0, 8),
                historical_horizontal_arcsec=round(sky.tycho_parallax, 2),
                mars_direction=rows[0]["mars_direction"],
                stars=field,
                readings=rows,
            )
            if night == "1582-12-26":
                aldebaran = next(
                    s for s in late.read("mars-kassel-stars.csv") if s["hip"] == "21421"
                )
                for hip, star in (("21421", aldebaran), ("49669", sky.stars["49669"])):
                    field[hip] = dict(
                        name=STAR_NAMES[hip],
                        worksheet_only=True,
                        direction=direction(late.star_direction(star, t0), t0),
                    )
    for night, intervals in worksheet_intervals(db, worksheet_results).items():
        nights[night]["worksheets"] = intervals
    return nights
