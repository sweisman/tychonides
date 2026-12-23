"""Dated star-distance constraints and historical motion estimates for the Mars explorer."""

import math
from collections import defaultdict
from fractions import Fraction

import mars_parallax_1583 as early
import mars_parallax_1587 as late
from mars_parallax_1583_extension import extend_sky
from mars_opposition_reductions import ecliptic
from mars_select import clean
from refraction_tables import COLD, STANDARD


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


def observer_geometry(sky, jd, hip, atmospheres):
    """Finite-distance sight lines on the study's spherical Earth and equator of date."""
    planet, modern = sky.planet(jd)
    center = late.of_date(planet, jd)
    observer = late.zenith(jd)
    radii = dict(historical=1 / math.sin(sky.tycho_parallax / late.ARCSECONDS), modern=modern)
    directions = dict(center=center, star=late.of_date(late.star_direction(sky.stars[hip], jd), jd))
    for model, distance in radii.items():
        ray = distance * center - observer
        directions[model] = ray / math.hypot(*ray)
    frames = {}
    for name, air in atmospheres:
        frame = {}
        for key, ray in directions.items():
            x, y, z = late.raised(ray, observer, air) if air is not None else ray
            frame[key] = [
                round(math.degrees(math.atan2(y, x)) % 360, 9),
                round(math.degrees(math.atan2(z, math.hypot(x, y))), 9),
            ]
        frames[name] = frame
    return dict(
        observer=[round(float(v), 10) for v in observer],
        radii={model: round(float(value), 6) for model, value in radii.items()},
        frames=frames,
    )


def citation(db, row, exact):
    found = db.execute(
        "SELECT source_id, printed_page, source_page_url, value_exact FROM catalogue WHERE id=?",
        (row["id"],),
    ).fetchone()
    if not found or str(found[1]) != row["printed_page"] or found[3] != exact or not found[2]:
        raise ValueError(f"Parallax input disagrees with the release: {row['id']}")
    return dict(id=row["id"], source=found[0], page=str(found[1]), url=found[2])


def worksheet_epoch(sky, night, seconds, morning, hip, radii):
    """Signed westward coordinate, at the local apparent time carried by the worksheet."""
    jd = late.instant(
        dict(
            julian_date=night, clock_seconds=seconds, clock_origin="midnight" if morning else "noon"
        )
    )
    if hip:
        # The worksheet adds the Regulus distance to its node arc and subtracts Elnath's.
        sign = -1 if hip == "25428" else 1
        coordinates = [
            sign * sky.distance(jd, hip, parallax, air=None)
            for parallax in (0, math.asin(1 / radii) * late.ARCSECONDS, None)
        ]
    else:
        planet, distance = sky.planet(jd)
        center = late.of_date(planet, jd)
        up = late.zenith(jd)
        tilt = late.mean_elements(jd)[2]
        coordinates = []
        for ray in (center, radii * center - up, distance * center - up):
            x, y, z = ray
            ra = math.degrees(math.atan2(y, x))
            dec = math.degrees(math.atan2(z, math.hypot(x, y)))
            coordinates.append(-3600 * ecliptic(ra, dec, tilt)[0])
    return jd, coordinates


def worksheet_intervals(db, results):
    inputs = {(r["case"], r["field"]): r for r in late.read("mars-parallax-worksheet-inputs.csv")}
    sky = early.Sky()
    computed = {(r["case"], r["step"]): float(r["computed"]) for r in results}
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
        december = case == "dec_night"
        hip = None if december else ("25428" if case == "jan_foot_night" else "49669")
        orbit = "dec_orbit" if december else "jan_orbit"
        radii = int(inputs[orbit, "radii"]["value_exact"])
        rates = {s: v for s, v in steps.items() if s.startswith("motion from ")}
        pm_clock, am_clock = (inputs[k, "clock"] for k in cases)
        am_seconds = int(am_clock["value_exact"])
        worksheet_seconds = int(pm_clock["value_exact"])
        am_jd, dawn = worksheet_epoch(sky, night, am_seconds, True, hip, radii)
        clock_cases = [("worksheet", pm_clock)]
        if hip == "49669":
            clock_cases.append(("observing log", inputs["jan_other", "log_heart_clock"]))
        scenarios = []
        for basis, start in clock_cases:
            pm_seconds = int(start["value_exact"])
            pm_jd, evening = worksheet_epoch(sky, night, pm_seconds, False, hip, radii)
            geo, historical, modern = [
                end - begin for begin, end in zip(evening, dawn, strict=True)
            ]
            elapsed = 43200 + am_seconds - pm_seconds
            worksheet_elapsed = 43200 + am_seconds - worksheet_seconds
            scenarios.append(
                dict(
                    clock=basis,
                    evening_seconds=pm_seconds,
                    morning_seconds=am_seconds,
                    elapsed_seconds=elapsed,
                    start_jd=round(pm_jd, 8),
                    end_jd=round(am_jd, 8),
                    geocentric_motion=round(geo, 4),
                    historical_signal=round(historical - geo, 4),
                    de441_signal=round(modern - geo, 4),
                    log_motion={
                        s: round(v * elapsed / worksheet_elapsed, 4) for s, v in rates.items()
                    },
                    start_clock=citation(db, start, start["value_exact"]),
                    end_clock=citation(db, am_clock, am_clock["value_exact"]),
                )
            )
        along = "along ecliptic parallel" if december else "along star circle"
        position = "longitude within Cancer" if december else "equator to Mars"
        pm, am = (computed[k, position] for k in cases)
        intervals[night].append(
            dict(
                id=case,
                night=night,
                radii=radii,
                axis="Ecliptic longitude"
                if december
                else "Star-circle arc from "
                + ("Elnath" if hip == "25428" else "Regulus")
                + " distance",
                recomputed_apparent=round(pm - am if december else am - pm, 4),
                recomputed_components=[computed[k, along] for k in cases],
                scenarios=scenarios,
                stars=stars,
                epochs=epochs,
                apparent=steps["apparent westward motion"],
                printed_corrected=steps["westward motion with printed corrections"],
                rates=rates,
            )
        )
    return intervals


def session_terms(sky, jd, hip, stellar_refraction, printed=None):
    """Terms for one actual computation epoch, in arcseconds."""
    geo = sky.distance(jd, hip, air=None) if printed is None else printed["geocentric"]
    bends, projections = {}, {}
    atmospheres = (
        ("none", None),
        ("cold", COLD),
        ("tycho", stellar_refraction),
        ("standard", STANDARD),
    )
    for name, air in atmospheres:
        if name == "standard" and printed is not None:
            bend, modern, historical = printed["refraction"], printed["modern"], printed["tycho"]
        else:
            separation = sky.distance(jd, hip, air=air) if air else geo
            bend = separation - geo
            factor = sky.parallax_factor(jd, hip, air, separation)
            modern, historical = sky.modern_parallax(jd) * factor, sky.tycho_parallax * factor
        bends[name] = round(bend, 3)
        projections[name] = dict(modern=round(modern, 3), historical=round(historical, 3))
    standard = projections.pop("standard")
    return dict(
        geocentric_arcsec=round(geo, 4),
        refraction_arcsec=bends["standard"],
        cold_refraction_arcsec=bends["cold"],
        tycho_refraction_arcsec=bends["tycho"],
        modern_projected_arcsec=standard["modern"],
        historical_projected_arcsec=standard["historical"],
        alternate_projections=projections,
        geometry=observer_geometry(sky, jd, hip, atmospheres),
    )


def attach_log_alone(nights, readings, blocks, summary):
    """Add the published estimate that takes the motion of Mars from the log itself."""
    campaigns = {
        row["campaign"]: dict(
            implied_arcsec=float(row["implied_parallax_arcsec"]),
            session_error_arcsec=float(row["session_error_arcsec"]),
            readings=int(row["readings"]),
            blocks=int(row["blocks"]),
        )
        for row in summary
        if row["estimate"] == "readings alone"
        and row["case"].startswith("refractions from the log")
    }
    named = {(row["campaign"], row["star"], row["first_night"]): row for row in blocks}
    fitted = {row["id"]: row for row in readings if row["block"]}
    hips = {row["id"]: row["hip"] for row in late.read("mars-parallax-log-neighbors.csv")}
    hips |= {r["id"]: r["hip"] for night in nights.values() for r in night["readings"]}
    by_star = {}
    for row in fitted.values():
        key = (row["campaign"], row["star"], row["block"])
        if key in named:
            by_star[row["campaign"], hips[row["id"]], row["block"]] = named[key]
    for key, night in nights.items():
        night["log_alone"] = campaigns["1587" if key.startswith("1587") else "1582-83"]
        for reading in night["readings"]:
            row = fitted.get(reading["id"])
            if not row:
                continue
            block = by_star[row["campaign"], reading["hip"], row["block"]]
            reading["log_alone"] = dict(
                left_arcsec=float(row["left_after_fit_arcsec"]),
                parallax_factor=float(row["parallax_factor"]),
                first_night=row["block"],
                nights=int(block["nights"]),
                trend=block["trend"],
                parallax_arcsec=float(block["implied_parallax_arcsec"]),
                standard_error_arcsec=float(block["standard_error_arcsec"]),
            )


def parallax_dataset(db, worksheet_results, log_alone=None):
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
        records = evaluate(sky, readings)
        evidence = defaultdict(list)
        if evaluate is early.evaluate:
            checks, lines = early.clock_checks(sky, late.read("mars-parallax-1583-altitudes.csv"))
            shift = early.clock_shift(lines)
            offsets = {
                v["row"]["id"]: shift(v["row"], v["key"]) for v in records if v["key"][0] in lines
            }
            adjusted_sky = sky
            for c in checks:
                start, end = map(float, c["hours_after_noon"].split(" to "))
                evidence[c["night"]].append(
                    dict(
                        start=start,
                        end=end,
                        count=c["altitudes"],
                        minutes=float(c["clock_offset_minutes"]),
                    )
                )
        else:
            checks, session_offsets = late.clock_check(sky, records)
            offsets = {
                v["row"]["id"]: session_offsets[v["key"]]
                for v in records
                if v["key"] in session_offsets
            }
            adjusted_sky = late.Sky(ephemeris="mars-parallax-clock-ephemeris.csv")
            for c in checks:
                evidence[c["julian_date"]].append(
                    dict(
                        session=c["session"],
                        count=c["altitudes"],
                        minutes=float(c["clock_offset_minutes"]),
                    )
                )
        for item in records:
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
                terms = session_terms(sky, jd, hip, stellar_refraction, item)
                motion = round(terms["geocentric_arcsec"] - field[hip]["reference_arcsec"], 4)
                adjusted = None
                if r["id"] in offsets:
                    minutes = offsets[r["id"]]
                    epoch = jd + minutes / 1440
                    adjusted = session_terms(adjusted_sky, epoch, hip, stellar_refraction) | dict(
                        minutes=round(minutes, 6),
                        jd_ut=round(epoch, 8),
                        hours=round(early.into_night(r) + minutes / 60, 7),
                    )
                rows.append(
                    citation(db, r, exact)
                    | terms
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
                        clock_adjusted=adjusted,
                        corrected_arcsec=round(float(Fraction(exact)) - motion, 4),
                        mars_direction=direction(sky.planet(jd)[0], jd),
                        star_direction=direction(late.star_direction(sky.stars[hip], jd), jd),
                    )
                )
            nights[night] = dict(
                clock_evidence=evidence[night],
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
    if log_alone:
        attach_log_alone(nights, *log_alone)
    return nights
