"""Checks of planetary reductions, reported diameters and satellite motion."""

import csv
from collections import Counter
import math
from fractions import Fraction
from pathlib import Path

if __package__:
    from .reading_series import by, records, run
else:
    from reading_series import by, records, run


def moons(db):
    rows = records(db, "R", 371, "a.subject LIKE 'satellite % of Jupiter'")
    result = []
    for (moon, author), group in by(
        rows,
        lambda r: (
            r["subject"].split()[1],
            r["c"]["authority_label"]
            .replace("Sim. Mario", "Mario")
            .replace("Vuēdelino", "Vuendelino"),
        ),
    ).items():
        values = {r["kind"]: r["value"] for r in group}
        if len(values) != len(group):
            raise ValueError("Duplicate satellite cell")
        seconds = values.get("clock_elapsed_time")
        angular = values.get("angular_hourly_motion")
        calculated = 360 * 3600 * 3600 / seconds if seconds else None
        result.append(
            dict(
                satellite=moon,
                authority=author,
                period_seconds=seconds,
                distance_in_semidiameters=values.get("distance_in_semidiameters"),
                hourly_arcsec=angular,
                from_period_arcsec_per_hour=calculated,
                printed_minus_derived_arcsec_per_hour=round(float(angular - calculated), 4)
                if angular and calculated
                else None,
                ids=" ".join(r["id"] for r in group),
            )
        )
    return sorted(result, key=lambda r: (r["satellite"], r["authority"]))


def diameters(db):
    out = []
    for r in records(
        db,
        "R",
        (355, 359),
        "a.subject IN ('Jupiter','Venus','Mercury','Mars','Saturn') AND a.quantity='angular_diameter'",
    ):
        c = r["c"]
        out.append(
            dict(
                planet=r["subject"],
                page=r["page"],
                role=r["role"],
                angle_arcsec=r["value"],
                observer=c.get("observer") or c.get("observers"),
                authority=c.get("authority") or c.get("author"),
                method=c.get("method"),
                distance_state=c.get("distance_state"),
                site=c.get("site") or c.get("observing_site"),
                year=c.get("year"),
                month=c.get("month_name"),
                day=c.get("day"),
                instrument=c.get("instrument"),
                phase=c.get("phase"),
                id=r["id"],
            )
        )
    return out


def transmission(db):
    rr = records(
        db,
        "R",
        (307, 310),
        "a.subject='Jupiter' AND a.quantity='angular_separation' AND a.role='recorded_reading' AND a.reference_object='Aldebaran'",
    )
    source = list(
        records(
            db,
            "K",
            (64, 66),
            "a.subject='Jupiter' AND a.quantity='angular_separation' AND a.reference_object='eye of Taurus'",
        )
    )
    places = by(
        records(
            db,
            "R",
            (307, 308),
            "a.subject='Jupiter' AND a.role='reduction' AND a.quantity IN ('ecliptic_longitude','ecliptic_latitude')",
        ),
        lambda r: r["locus"],
    )
    out = []
    for r in rr:
        c = r["c"]
        # The linked passage identifies the year, planet and reference. Never use the
        # angle to decide which reports are related. October remains a candidate.
        reduction = {v["kind"]: v for v in places.get(r["locus"], ())} if r["locus"] else {}
        item = c.get("native_item")
        target = {"7": (9, 13), "8": (10, 2)}.get(item) if r["page"] == 307 else None
        matches = [
            i
            for i in source
            if target and i["c"].get("year") == 1597 and (i["c"]["month"], i["c"]["day"]) == target
        ]
        out.append(
            dict(
                page=r["page"],
                observer=c.get("observer"),
                site=c.get("site"),
                source_item=item,
                date_scope={"7": "1597 September 13", "8": "1597 October 1"}.get(item)
                if target
                else c.get("date") or c.get("dates"),
                clock_after_noon=c.get("native_hour") + ":" + c.get("native_minute")
                if target
                else None,
                separation_arcsec=r["value"],
                longitude_within_sign_arcsec=reduction.get("ecliptic_longitude", {}).get("value"),
                latitude_arcsec=reduction.get("ecliptic_latitude", {}).get("signed"),
                reduction_ids=" ".join(sorted(v["id"] for v in reduction.values())),
                id=r["id"],
                locus=r["locus"],
                comparison="September pair"
                if target == (9, 13)
                else "October candidate"
                if target
                else None,
                earlier_ids=" ".join(i["id"] for i in matches),
                earlier_arcsec=" ".join(str(i["value"]) for i in matches),
            )
        )
    return out


def bologna_distances(reports):
    # Reformata p. 310, items 8–19. Index by journal entry, not individual
    # assertion. Three entries have no locus, and several times recur in print.
    days = [
        ("07-15", [(41, 21, 0)]),
        ("07-30", [(40, 15, 0)]),
        ("08-03", [(40, 2, 30)]),
        ("08-08", [(39, 51, 0)]),
        ("08-09", [(39, 51, 0), (39, 50, 40)]),
        ("08-11", [(39, 51, 0)]),
        ("08-12", [(39, 51, 0)]),
        ("08-13", [(39, 51, 0), (39, 50, 30)]),
        ("08-14", [(39, 52, 0)]),
        ("08-15", [(39, 53, 15), (39, 53, 20)]),
        ("08-21", [(39, 52, 36)]),
        ("08-31", [(40, 18, 30)]),
    ]
    result = []
    for number, (day, angles) in enumerate(days, 8):
        for i, (d, m, s) in enumerate(angles, 1):
            angle = 3600 * d + 60 * m + s
            result.append(
                dict(
                    page=310,
                    item=number,
                    date="1643-" + day,
                    reading=i,
                    separation_arcsec=angle,
                    from_39_51_arcsec=angle - (39 * 3600 + 51 * 60),
                    post_unit_fraction=number in {10, 18, 19} or (number in {12, 15} and i == 2),
                )
            )
    expected = Counter(None if r["post_unit_fraction"] else r["separation_arcsec"] for r in result)
    if expected != Counter(r["separation_arcsec"] for r in reports if r["page"] == 310):
        raise ValueError("Check the p. 310 number and precision of readings")
    return result


def ra_offset(distance, planet_dec, star_dec):
    d, p, s = [math.radians(x / 3600) for x in (distance, planet_dec, star_dec)]
    return (
        math.degrees(
            math.acos((math.cos(d) - math.sin(p) * math.sin(s)) / (math.cos(p) * math.cos(s)))
        )
        * 3600
    )


def jupiter_angles():
    # XII p. 43, the two branches and signs are those of the worksheet.
    result = []
    for star, distance, dec, ra, sign, printed in [
        ("Regulus", 174750, 50190, 527770, 1, 164415),
        ("Navel of Virgo", 28730, 5520, 714270, -1, 22217),
    ]:
        delta = ra_offset(distance, -12710, dec)
        result.append(
            dict(
                star=star,
                distance_arcsec=distance,
                star_declination_arcsec=dec,
                star_ra_arcsec=ra,
                printed_offset_arcsec=printed,
                computed_offset_arcsec=round(delta, 3),
                ra_from_stated_offset_arcsec=ra + sign * printed,
                ra_from_geometry_arcsec=round(ra + sign * delta, 3),
                adopted_ra_arcsec=692160,
            )
        )
    return result


def timing():
    # Saturn is already past opposition, Jupiter has yet to reach it.
    rows = []
    for body, page, gap, rate, start, printed, printed_elapsed, direction in [
        ("Saturn", 29, 1660, 315, 16300, 16430, 10 * 3600 + 1200, -1),
        ("Jupiter", 43, 5952, 495, 22010, 21280, 35 * 3600 + 1200, 1),
    ]:
        days = Fraction(gap, 3548 + rate)
        rows.append(
            dict(
                planet=body,
                page=page,
                gap_arcsec=gap,
                relative_arcsec_day=3548 + rate,
                elapsed_seconds=round(float(days * 86400), 3),
                printed_elapsed_seconds=printed_elapsed,
                starting_arcsec_in_sign=start,
                interpolated_arcsec_in_sign=round(float(start - direction * days * rate), 3),
                comparison_arcsec_in_sign=printed,
            )
        )
    return rows


def orbital(db):
    # Reuse the published Longomontanus selection with its own time conventions.
    import four_planets as theory

    candidates = {
        r["id"]: r
        for r in records(
            db,
            12,
            (1, 500),
            "a.subject='Jupiter' AND a.quantity='ecliptic_longitude' AND a.role='reduction'",
        )
    }
    with (Path(__file__).parent / "four-planet-log.csv").open(encoding="utf8") as f:
        selected = {
            r["id"]: r
            for r in csv.DictReader(f)
            if r["planet"] == "Jupiter" and r["quantity"] == "ecliptic_longitude"
        }
    motions, table, _, _ = theory.canon()
    model = theory.mars.sun()

    def evaluate(row):
        jd = float(row["jd_ut"])
        t = theory.mars.table_days(jd)

        def mean(k):
            a, b = motions["Jupiter", k]
            return (a + t * b) % 360

        def lookup(v, key):
            return theory.lookup(table, "Jupiter", v, key)

        a = mean("eccentric anomaly")
        eccentric = mean("longitude") + lookup(a, "first_equation") * (-1 if a < 180 else 1)
        scale = lookup(a, "proportion")
        sun, anomaly = model.mean(t)

        def correction(solar):
            theta = (solar - eccentric) % 360
            eq = lookup(theta, "orb_equation") + scale * lookup(theta, "excess")
            return eq * (-1 if theta > 180 else 1)

        true_sun = sun + model.center(anomaly)
        full = correction(true_sun)
        simple = correction(sun)
        predicted = (eccentric + full + model.equinox(t)) % 360
        if not math.isclose(predicted, theory.place("Jupiter", jd)[0], abs_tol=1e-8):
            raise ValueError("Orb projection disagrees with the published model")
        return dict(
            julian_date=row["julian_date"],
            time_basis=row["time_basis"],
            sun_anomaly_deg=round(anomaly, 5),
            orb_argument_deg=round((true_sun - eccentric) % 360, 5),
            annual_equation_deg=round(full, 6),
            true_minus_mean_sun_effect_arcsec=round((full - simple) * 3600, 3),
            model_minus_log_arcmin=round(
                ((predicted - float(Fraction(row["degrees_exact"])) + 180) % 360 - 180) * 60, 3
            ),
        )

    out = []
    for uid, r in candidates.items():
        out.append(
            dict(
                page=r["page"],
                id=uid,
                selected=uid in selected,
                **(evaluate(selected[uid]) if uid in selected else {}),
            )
        )
    for uid, row in selected.items():
        if row["julian_date"] == "1596-12-05":
            out.append(dict(page=row["page"], id=uid, selected=True, **evaluate(row)))
    return out


def study(db):
    """Use only the printed reductions and the existing historical theory."""
    distances = list(
        records(
            db,
            "R",
            349,
            "a.subject='Mercury' AND a.reference_object='Jupiter' AND a.quantity='angular_separation'",
        )
    )
    reports = transmission(db)
    return {
        "jovian-periods": moons(db),
        "planet-disks": diameters(db),
        "jupiter-reports": reports,
        "jupiter-bologna": bologna_distances(reports),
        "jupiter-opposition-angles": jupiter_angles(),
        "outer-opposition-times": timing(),
        "jupiter-orb": orbital(db),
        "mercury-jupiter": [
            dict(role=r["role"], angle_arcsec=r["value"], id=r["id"]) for r in distances
        ],
    }


def plot(tables, output):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 2, figsize=(12, 7.6), layout="constrained")
    blue, red, green = "#17527a", "#ad4018", "#177365"
    ax = axes[0, 0]
    by_role = {r["role"]: r for r in tables["mercury-jupiter"]}
    rows = [by_role["recorded_reading"], by_role["historical_input"]]
    for i, r in enumerate(rows):
        v = float(r["angle_arcsec"]) / 60
        ax.barh(i, v, 0.34, color=(blue, red)[i])
        minutes, seconds = divmod(r["angle_arcsec"], 60)
        ax.text(v + 1, i, f"{minutes}′" + (f"{seconds}″" if seconds else ""), va="center")
    ax.set(
        xlim=(0, 116),
        ylim=(-0.65, 1.65),
        yticks=[0, 1],
        yticklabels=["Sight", "Calculation"],
        xlabel="Angular distance (arcminutes)",
        title="Mercury and Jupiter  ·  March 3, 1643",
    )
    ax = axes[0, 1]
    rows = tables["jovian-periods"]
    for a, color, marker in [("Galilæo", blue, "o"), ("Mario", red, "s"), ("Hodiernæ", green, "^")]:
        sample = [r for r in rows if r["authority"] == a]
        ax.scatter(
            [float(r["distance_in_semidiameters"]) for r in sample],
            [r["printed_minus_derived_arcsec_per_hour"] for r in sample],
            label=a,
            color=color,
            marker=marker,
            s=47,
        )
    ax.axhline(0, color="0.6", zorder=0, lw=0.8)
    ax.set(
        title="Four satellites  ·  motion around Jupiter",
        xlabel="Elongation (Jovian semidiameters)",
        ylabel="Hourly rate minus 360° / period (″/h)",
    )
    ax.legend(fontsize=8)
    ax = axes[1, 0]
    for planet, color, marker in [("Venus", blue, "o"), ("Jupiter", red, "s")]:
        sample = [
            r
            for r in tables["planet-disks"]
            if r["role"] == "recorded_reading" and r["planet"] == planet and r["year"]
        ]
        ax.scatter(
            [int(r["year"]) for r in sample],
            [float(r["angle_arcsec"]) for r in sample],
            c=color,
            marker=marker,
            label=planet,
        )
    ax.set(
        title="Reported disks  ·  readings with a year",
        xlabel="Printed year",
        ylabel="Apparent diameter (arcseconds)",
    )
    ax.legend()
    ax = axes[1, 1]
    for anchor, c, label in [(False, blue, "Volume XII"), (True, red, "December 5, 1596")]:
        sample = [
            r
            for r in tables["jupiter-orb"]
            if r["selected"] and (r["julian_date"] == "1596-12-05") == anchor
        ]
        ax.scatter(
            [r["orb_argument_deg"] for r in sample],
            [r["annual_equation_deg"] for r in sample],
            c=c,
            label=label,
            marker="D" if anchor else "o",
        )
    ax.set(
        title="Jupiter in the tables of Longomontanus",
        xlabel="Orb argument (degrees)",
        ylabel="Annual equation (degrees)",
    )
    ax.axvline(180, color="0.6", ls=":", zorder=0)
    ax.legend(fontsize=8)
    for ax in axes.flat:
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.18)
    fig.savefig(output / "planetary-checks.png", dpi=145)
    plt.close(fig)

    fig, (ax, orb) = plt.subplots(1, 2, figsize=(11.8, 4.3), layout="constrained")
    roles = [
        "source_alternative",
        "calibration",
        "adopted_value",
        "reduction",
        "historical_input",
        "recorded_reading",
    ]
    for planet, offset, color, marker in [("Venus", 0.13, blue, "o"), ("Jupiter", -0.13, red, "s")]:
        sample = [
            r
            for r in tables["planet-disks"]
            if r["planet"] == planet and r["angle_arcsec"] is not None
        ]
        ax.scatter(
            [float(r["angle_arcsec"]) for r in sample],
            [roles.index(r["role"]) + offset for r in sample],
            c=color,
            marker=marker,
            label=planet,
            alpha=0.68,
            s=32,
        )
    ax.set_xscale("log")
    ax.set_xticks(
        [10, 20, 40, 80, 160, 320, 640], labels=["10", "20", "40", "80", "160", "320", "640"]
    )
    ax.set_yticks(
        range(len(roles)),
        ["Alternative", "Calibration", "Adopted", "Reduction", "Input", "Reading"],
    )
    ax.set(title="Apparent diameters by source role", xlabel="Arcseconds on a logarithmic scale")
    ax.legend(fontsize=8, loc="lower right")
    for anchor, color, label in [(False, blue, "Volume XII"), (True, red, "December 5, 1596")]:
        rr = [
            r
            for r in tables["jupiter-orb"]
            if r["selected"] and (r["julian_date"] == "1596-12-05") == anchor
        ]
        orb.scatter(
            [r["orb_argument_deg"] for r in rr],
            [r["true_minus_mean_sun_effect_arcsec"] / 60 for r in rr],
            color=color,
            marker="D" if anchor else "o",
            label=label,
        )
    orb.axhline(0, color="0.5", lw=0.7)
    orb.set(
        title="Changing the solar argument for Jupiter",
        xlabel="Orb argument (degrees)",
        ylabel="True Sun minus mean Sun effect (arcminutes)",
    )
    orb.legend(fontsize=8)
    for axis in (ax, orb):
        axis.spines[["top", "right"]].set_visible(False)
        axis.grid(axis="y", alpha=0.18)
        axis.set_axisbelow(True)
    fig.savefig(output / "planetary-inputs.png", dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    run(study, plot)
