"""Printed orbital rates and disk estimates in Riccioli's Astronomia Reformata."""

from collections import Counter
from fractions import Fraction
from math import pi, sqrt

if __package__:
    from .reading_series import by, records, run
else:
    from reading_series import by, records, run


TURN = 360 * 3600
PLANETS = ["Jupiter", "Venus", "Saturn", "Mars", "Mercury"]
AUTHORS = ["Galilæo", "Mario", "Hodiernæ", "Heuelio", "Rheitensi", "Vuendelino"]


def rate_test(period, period_step, rate, step, unit):
    """Nominal period and a separate last-place sensitivity, preserving rationals."""
    scale = TURN * unit
    predicted = Fraction(scale, period)
    lo = Fraction(scale, period + period_step / 2)
    hi = Fraction(scale, period - period_step / 2)
    return dict(
        from_period=predicted,
        printed_minus_calculated=rate - predicted,
        last_place=step,
        difference_in_places=(rate - predicted) / step,
        within_half_place=abs(rate - predicted) <= step / 2,
        period_half_place_overlap=max(lo, rate - step / 2) <= min(hi, rate + step / 2),
    )


def sources(db):
    for r in records(db, "R", 371, "a.subject LIKE 'satellite % of Jupiter'"):
        c = r["c"]
        if r["role"] != "historical_input":
            raise ValueError("Unexpected role")
        spelling = c["authority_label"]
        author = {"Sim. Mario": "Mario", "Vuēdelino": "Vuendelino"}.get(spelling, spelling)
        yield dict(
            satellite=r["subject"].split()[1],
            authority=author,
            attribution=spelling,
            quantity=r["kind"],
            expression=r["x"],
            value=r["value"],
            unit=r["unit"],
            role=r["role"],
            id=r["id"],
        )


def motions(db):
    raw = list(sources(db))
    groups = by(raw, lambda r: (r["satellite"], r["authority"]))
    periods = []
    tests = []
    for (moon, author), rr in sorted(groups.items()):
        values = {r["quantity"]: r for r in rr}
        if len(values) != len(rr):
            raise ValueError("Duplicate authority cell")
        period = values["clock_elapsed_time"]
        t = period["value"]
        distance = values.get("distance_in_semidiameters", {})
        day = values.get("angular_daily_motion", {})
        hour = values.get("angular_hourly_motion", {})
        step = Fraction(60 if author == "Galilæo" else 1)
        row = dict(
            satellite=moon,
            authority=author,
            period_expression=period["expression"],
            period_s=t,
            period_last_place_s=step if t else None,
            approximate_period=author == "Galilæo",
            elongation=distance.get("value"),
            daily_arcsec=day.get("value"),
            hourly_arcsec=hour.get("value"),
            period_id=period["id"],
            elongation_id=distance.get("id"),
            daily_id=day.get("id"),
            hourly_id=hour.get("id"),
        )
        if t is None:
            if author != "Vuendelino" or day or hour:
                raise ValueError("Unexpected unresolved period")
            days, fraction = map(Fraction, period["expression"].split(" | "))
            row.update(
                fraction_as_day_s=days * 86400 + fraction * 86400,
                fraction_as_hour_s=days * 86400 + fraction * 3600,
            )
        else:
            row["derived_hourly_arcsec"] = TURN * 3600 / t
            if distance:
                row["conditional_projected_max_per_hour"] = round(
                    float(distance["value"]) * 2 * pi * 3600 / float(t), 7
                )
            for name, unit, cell in [("hour", 3600, hour), ("day", 86400, day)]:
                if not cell:
                    continue
                parts = cell["expression"].split(" | ")
                q = (
                    Fraction(60)
                    if len(parts) == 2
                    else Fraction(1, 2)
                    if "½" in parts[-1]
                    else Fraction(1)
                )
                tests.append(
                    dict(
                        satellite=moon,
                        authority=author,
                        unit=name,
                        period_s=t,
                        printed=cell["value"],
                        approximate_rate=len(parts) == 2,
                        **rate_test(t, step, cell["value"], q, unit),
                        period_id=period["id"],
                        rate_id=cell["id"],
                    )
                )
            if day and hour:
                row["daily_minus_24_hourly"] = day["value"] - 24 * hour["value"]
        periods.append(row)
    # Compare the two readings of Wendelin's duration separately, against his own I.
    scale = []
    for author, rr in by(periods, lambda r: r["authority"]).items():
        if any(r["elongation"] is None for r in rr):
            continue
        for field in (
            ["fraction_as_day_s", "fraction_as_hour_s"] if author == "Vuendelino" else ["period_s"]
        ):
            inner = next(r for r in rr if r["satellite"] == "I")
            for r in rr:
                ratio = r[field] / inner[field]
                expected = float(inner["elongation"]) * float(ratio) ** (2 / 3)
                scale.append(
                    dict(
                        authority=author,
                        period_column=field,
                        satellite=r["satellite"],
                        period_ratio=ratio,
                        elongation=r["elongation"],
                        scaled_from_inner=round(expected, 6),
                        difference=round(float(r["elongation"]) - expected, 6),
                        ids=" ".join(
                            dict.fromkeys(
                                v[k] for v in [inner, r] for k in ("period_id", "elongation_id")
                            )
                        ),
                    )
                )
    return raw, periods, tests, scale


def flatten(value):
    return ", ".join(value) if isinstance(value, list) else value


def disk_reading(r):
    c = r["c"]
    observer = flatten(c.get("observer") or c.get("observers"))
    source = flatten(c.get("authority") or c.get("author") or c.get("authorities"))
    year, month, day = [c.get(k) for k in ("year", "month_name", "day")]
    span = ""
    if c.get("native_observing_dates"):
        span = ", ".join(d["month"] + " " + str(d["day"]) for d in c["native_observing_dates"])
    if c.get("native_observing_period"):
        span = "–".join(c["native_observing_period"]["months"])
    if observer and observer.startswith("Jesuit"):
        observer = "Jesuit observers, site unstated"
    phase = c.get("phase")
    method = c.get("method")
    if (
        r["role"] == "recorded_reading"
        and r["subject"] == "Venus"
        and (source == "Scheiner" or observer == "Scheiner")
    ):
        method = "Projected image on paper"
    if r["subject"] == "Jupiter" and r["page"] == 357 and r["role"] == "reduction":
        method = "Passage by a star"
        source = "Riccioli and Grimaldi"
    if r["subject"] == "Venus" and r["page"] == 358 and r["role"] == "reduction" and not source:
        source = "Riccioli and Grimaldi"
        method = "Horn interval and comparison with Jupiter"
    feature = c.get("body_feature") or c.get("measurement_feature")
    if r["role"] == "recorded_reading" and r["subject"] == "Saturn":
        feature = "with appendages" if r["x"] == "a whole minute" else "globe"
    label = c.get("description", "").lower()
    qualifier = c.get("source_qualifier", "")
    if "lower bound" in label:
        qualifier = "at least"
    if "upper bound" in label:
        qualifier = "at most"
    if "scarcely-one-minute" in label:
        source, qualifier = "Gassendi", "scarcely, conditional"
    if "grimaldi's suggested" in label:
        source = "Grimaldi"
        qualifier = "approaches" if r["x"] == "3′" else "exceeds"
    if "huygens's upper bound" in label:
        source = "Huygens"
    if r["subject"] == "Jupiter":
        if method == "Comparison with Mount Cragus":
            qualifier = "scarcely"
        if source == "Johannes Hevelius" and r["role"] == "reduction":
            qualifier = "at most"
        if source == "Gassendi" and r["x"] == "one minute":
            qualifier = "at most"
    return dict(
        planet=r["subject"],
        page=r["page"],
        source_role=r["role"],
        expression=r["x"],
        arcsec=r["value"],
        observer=observer,
        authority=source,
        method=method,
        phase=phase,
        distance_state=c.get("distance_state"),
        feature=feature,
        year=year,
        month=month,
        day=day,
        grouped_dates=span,
        qualifier=qualifier,
        alternative_to=c.get("variant_of_id"),
        id=r["id"],
    )


def geometry(db):
    """Several angular scales on pp. 356–357, without inferring a physical radius."""
    rr = list(records(db, "R", (356, 357)))

    def cell(page, body, x):
        (r,) = [r for r in rr if r["page"] == page and r["subject"] == body and r["x"] == x]
        return r

    def jovian(x, page=356):
        return cell(page, "Jupiter", x)

    def pack(name, value, inputs):
        return dict(
            method=name,
            diameter_arcsec=round(float(value), 6),
            ids=" ".join(r["id"] for r in inputs),
        )

    out = []
    span = cell(356, "fixed stars", "5′ 15″")
    fraction = jovian("a fifth part")
    out.append(
        pack("Hortensius · stellar gap", span["value"] * fraction["value"], [span, fraction])
    )
    sun = cell(356, "Sun", "34 minutes")
    for i, (num, den) in enumerate([("4 parts", "130"), ("6 parts", "195")], 1):
        a, b = jovian(num), cell(356, "Sun", den)
        out.append(
            pack(
                f"Hortensius · projection {i}", sun["value"] * a["value"] / b["value"], [sun, a, b]
            )
        )
    ab, ac, ad, alternative = map(jovian, ["9", "eight", "4⅓", "four"])
    motion = jovian("2′ 40″", 357)
    printed = next(
        r
        for r in rr
        if r["subject"] == "Jupiter calculation"
        and r["x"] == "14"
        and r["role"] == "calculation_intermediate"
    )
    out.append(
        pack("Riccioli · printed path", motion["value"] * 4 / printed["value"], [motion, printed])
    )
    for c, factor, label in [
        (ac, 1, "eight quarters"),
        (alternative, 4, "four diameters, conditional"),
    ]:
        bd = sqrt(ab["value"] ** 2 - ad["value"] ** 2)
        cd = sqrt((c["value"] * factor) ** 2 - ad["value"] ** 2)
        row = pack(
            "Riccioli · " + label, 4 * float(motion["value"]) / (bd + cd), [motion, ab, c, ad]
        )
        row.update(BD_quarters=round(bd, 6), CD_quarters=round(cd, 6))
        out.append(row)
    mut = jovian("three diameters", 357)
    duration = jovian("24", 357)
    out.append(
        pack(
            "Mut · conditional shared motion",
            motion["value"] / mut["value"],
            [motion, mut, duration],
        )
    )
    return out


def study(db):
    """What precision did the authors give a rate or a telescope reading?"""
    raw, periods, tests, scale = motions(db)
    disks = [
        disk_reading(r)
        for r in records(db, "R", (355, 359), "a.quantity='angular_diameter'")
        if r["subject"] in PLANETS
    ]
    if Counter(r["source_role"] for r in disks)["recorded_reading"] != 40:
        raise ValueError("Unexpected disk selection")
    return {
        "satellite-rates-" + name: value
        for name, value in dict(
            cells=raw,
            periods=periods,
            precision=tests,
            scaling=scale,
            disks=disks,
            geometry=geometry(db),
        ).items()
    }


def plot(tables, output):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import ScalarFormatter
    from math import sin, cos, radians

    ink, blue, red, green, purple, gold = (
        "#172d41",
        "#006276",
        "#b43d1a",
        "#346632",
        "#744487",
        "#7e570e",
    )
    colors = [blue, red, green, purple, gold, ink]
    markers = ["o", "D", "^", "s", "P", "x"]
    plt.rcParams.update(
        {
            "font.size": 10,
            "text.color": ink,
            "axes.labelcolor": ink,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.spines.bottom": False,
        }
    )

    def grid(ax, title, xlabel, ylabel):
        ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
        ax.set_axisbelow(True)
        ax.grid(color="#dce5e5", linewidth=0.65)

    def table(name):
        return tables["satellite-rates-" + name]

    def save(fig, name):
        fig.savefig(output / ("satellite-rates-" + name + ".png"), dpi=155)
        plt.close(fig)

    fig, axes = plt.subplots(3, 2, figsize=(12.4, 11.5), layout="constrained")
    (a, b), (c, d), (e, f) = axes
    fig.suptitle("Four satellites of Jupiter · six sets of periods", fontsize=17, fontweight="bold")
    grid(
        a,
        "Displayed period relative to Hodiernæ",
        "Satellite in the printed order",
        "Difference (seconds of time)",
    )
    grid(
        b,
        "Hourly motion compared with one full turn",
        "Elongation (Jovian semidiameters)",
        "Printed minus computed (″ per hour)",
    )
    grid(
        c,
        "Is the rate within half its last printed place?",
        "Satellite · H for hourly, D for daily",
        "Difference in units of last place",
    )
    grid(
        d,
        "Projected displacement and speed · Hodiernæ I",
        "Orbital phase from conjunction (°)",
        "Jovian semidiameters or units per hour",
    )
    roman = ["I", "II", "III", "IV"]
    a.set_xticks(range(4), roman)
    a.set_xlim(-0.45, 3.45)
    c.set_xticks(range(8), [m + " " + u for u in ("H", "D") for m in roman])
    c.set_yscale("symlog", linthresh=1)
    c.set_yticks([-10, -1, 0, 1, 10, 50], ["−10", "−1", "0", "1", "10", "50"])
    c.axhspan(-0.5, 0.5, color="#f4e4b2")
    b.axhline(0, color=ink, lw=0.8)
    for i, author in enumerate(AUTHORS):
        style = dict(marker=markers[i], color=colors[i], s=46)
        rows = [r for r in table("periods") if r["authority"] == author]
        guide = {r["satellite"]: r for r in table("periods") if r["authority"] == "Hodiernæ"}
        for r in rows:
            if r["period_s"] is None:
                continue
            v = r["period_s"] - guide[r["satellite"]]["period_s"]
            a.scatter(
                roman.index(r["satellite"]) + (i - 2) * 0.077,
                float(v),
                label=author if r["satellite"] == "I" else None,
                **style,
            )
        for r in table("precision"):
            if r["authority"] != author:
                continue
            pos = roman.index(r["satellite"]) + (0 if r["unit"] == "hour" else 4) + (i - 1) * 0.15
            c.scatter(pos, float(r["difference_in_places"]), **style)
            if r["unit"] == "hour":
                elong = next(x["elongation"] for x in rows if x["satellite"] == r["satellite"])
                b.scatter(
                    float(elong),
                    float(r["printed_minus_calculated"]),
                    label=author if r["satellite"] == "I" else None,
                    **style,
                )
    a.legend(frameon=False, ncols=3, fontsize=9, loc="lower left")
    a.set_ylim(-950, 160)
    b.legend(frameon=False, ncols=3, fontsize=9, loc="upper center")
    b.set_ylim(-18, 70)
    c.axvline(3.5, lw=0.8, color=ink)
    x = list(range(181))
    speed = guide["I"]["conditional_projected_max_per_hour"]
    dist = float(guide["I"]["elongation"])
    d.plot(x, [dist * sin(radians(t)) for t in x], color=blue, label="Projected position")
    d.plot(x, [speed * cos(radians(t)) for t in x], color=red, ls="--", label="Signed speed")
    d.set_xticks([0, 45, 90, 135, 180])
    d.legend(frameon=False, loc="upper center", ncols=2, fontsize=9)
    d.set_ylim(-1, 4.5)
    grid(
        e,
        "Five sets of greatest elongations",
        "Satellite in the printed order",
        "Jovian semidiameters",
    )
    grid(
        f,
        "Wendelin · two possible units",
        "Satellite in the printed order",
        "Elongation (Jovian semidiameters)",
    )
    for i, author in enumerate(AUTHORS):
        rows = [
            r for r in table("periods") if r["authority"] == author and r["elongation"] is not None
        ]
        if not rows:
            continue
        e.scatter(
            [roman.index(r["satellite"]) + (i - 2.5) * 0.09 for r in rows],
            [float(r["elongation"]) for r in rows],
            color=colors[i],
            marker=markers[i],
            label=author,
        )
    e.set_xticks(range(4), roman)
    e.legend(frameon=False, ncols=2, fontsize=9)
    for key, text, color, marker in [
        ("fraction_as_day_s", "Day fraction", blue, "o"),
        ("fraction_as_hour_s", "Hour fraction", red, "^"),
    ]:
        rows = [r for r in table("scaling") if r["period_column"] == key]
        f.plot(
            range(4), [r["scaled_from_inner"] for r in rows], label=text, color=color, marker=marker
        )
    f.scatter(
        range(4),
        [float(r["elongation"]) for r in rows],
        label="Printed",
        marker="x",
        color=ink,
        zorder=3,
    )
    f.set_xticks(range(4), roman)
    f.legend(frameon=False)
    save(fig, "orbits")

    disks = table("disks")
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(14, 10.4), layout="constrained", gridspec_kw={"width_ratios": [1.15, 1]}
    )
    fig.suptitle(
        "Apparent disks · one row for each recorded reading", fontsize=17, fontweight="bold"
    )
    months = [
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December",
    ]

    def label(r):
        name = r["observer"] or r["authority"] or "Unnamed"
        return {
            "Fathers at Innsbruck": "Innsbruck · field",
            "Fathers of the Society of Jesus at Innsbruck": "Innsbruck · tube",
            "Cornelio Malvasia": "Malvasia",
            "Jesuit observers, site unstated": "Jesuit tube",
            "Gassendi as reported by Hortensius": "Gassendi · Hyades",
            "Johannes Hevelius": "Hevelius",
        }.get(name, name)

    def case(r):
        if r["grouped_dates"]:
            return "three dates" if r["planet"] == "Venus" else "May–Jun"
        if r["month"]:
            return str(r["month"])[:3] + " " + str(r["day"] or "")
        return ""

    def report_label(r):
        suffix = {
            "Comparison with lunar Etna": "Etna",
            "Comparison with Mount Cragus": "Cragus",
            "Compared with solar spots": "sunspots",
            "Projected image on paper": "paper",
            "Visual comparison as stated": "comparison",
            "Intervals measured with telescope": "interval",
        }.get(r["method"], r["feature"] or "")
        phase = {
            "About morning quadrature": "near quadrature",
            "Perigee of epicycle": "perigee",
            "Approaching apogee conjunction": "near conjunction",
        }.get(r["phase"], "")
        return " ".join(
            v for v in [label(r), suffix, phase, str(r["year"] or "—"), case(r)] if v
        ).strip()

    def sort_key(r):
        return (
            PLANETS.index(r["planet"]),
            label(r),
            r["year"] or 9999,
            months.index(r["month"]) if r["month"] else 0,
            r["day"] or 0,
        )

    grid(a, "Readings and their printed alternatives", "Apparent diameter (arcseconds)", "")
    grid(b, "Numerical entries in the five sections", "Arcseconds · logarithmic scale", "")
    used = set()
    readings = sorted([r for r in disks if r["source_role"] == "recorded_reading"], key=sort_key)
    ylabels = []
    for j, r in enumerate(readings):
        k = PLANETS.index(r["planet"])
        if k not in used:
            used.add(k)
            a.axhline(j - 0.5, color=ink, lw=0.7)
        x = float(r["arcsec"])
        a.scatter(x, j, color=colors[k], marker=markers[k], s=42)
        ylabels.append(r["planet"][:2] + "   " + report_label(r))
        for alt in disks:
            if alt["alternative_to"] == r["id"] and alt["arcsec"] is not None:
                a.scatter(
                    float(alt["arcsec"]), j, s=60, facecolors="none", edgecolors=ink, marker="D"
                )
    a.set_yticks(range(len(readings)), ylabels, fontsize=8.4)
    a.set_ylim(len(readings) - 0.4, -1)
    a.set_xlim(0, 190)
    roles = [
        "recorded_reading",
        "historical_input",
        "reduction",
        "adopted_value",
        "calibration",
        "source_alternative",
    ]
    rows = []
    for k, planet in enumerate(PLANETS):
        b.axhline(len(rows) - 0.5, color=ink, lw=0.8)
        for role in roles:
            group = [r for r in disks if r["planet"] == planet and r["source_role"] == role]
            if not group:
                continue
            vals = [float(r["arcsec"]) for r in group if r["arcsec"] is not None]
            rank = Counter()
            counts = Counter(vals)
            for v in vals:
                j = rank[v] - (counts[v] - 1) / 2
                rank[v] += 1
                b.scatter(
                    v,
                    len(rows) + j * min(0.12, 0.65 / counts[v]),
                    color=colors[k],
                    marker=markers[k],
                    s=27,
                    alpha=0.8,
                )
            rows.append(planet + " · " + role.replace("_", " ") + " (" + str(len(vals)) + ")")
    b.set_xscale("log")
    b.set_xticks([10, 20, 40, 80, 160, 320, 640])
    b.xaxis.set_major_formatter(ScalarFormatter())
    b.set_yticks(range(len(rows)), rows, fontsize=9)
    b.set_ylim(len(rows) - 0.4, -1)
    save(fig, "disks")

    fig, (a, b) = plt.subplots(
        1, 2, figsize=(12, 4.8), layout="constrained", gridspec_kw={"width_ratios": [1.3, 1]}
    )
    fig.suptitle("Jupiter passing a star · June 9–10, 1649", fontsize=16, fontweight="bold")
    rows = table("geometry")
    grid(
        a,
        "The two right triangles",
        "Along the path (quarters of a diameter)",
        "Cross-track distance (quarters)",
    )
    path = rows[4]
    u, v = path["BD_quarters"], path["CD_quarters"]
    height = 13 / 3
    a.plot([-u, v], [height, height], color=blue)
    a.plot([-u, 0, v], [height, 0, height], color=blue)
    a.plot([0, 0], [0, height], ls=":", color=red)
    for x, y, name in [(-u, height, "B"), (v, height, "C"), (0, 0, "A"), (0, height, "D")]:
        a.scatter(x, y, color=ink)
        a.text(x, y + 0.42, name, ha="center")
    for x in [-u, v]:
        a.add_patch(plt.Circle((x, height), 2, fill=False, ec=blue))
    a.text(0.35, 2.25, "4⅓", color=red)
    a.text(-4.4, 1.6, "9")
    a.text(3.8, 1.6, "8")
    a.set(xlim=(-10.7, 9.5), ylim=(-0.5, 7.6), aspect="equal")
    grid(b, "What changes with the scale?", "Implied diameter (arcseconds)", "")
    b.set_yticks(range(4), ["Printed path", "Eight quarters", "Four diameters*", "Mut*"])
    for j, r in enumerate(rows[3:]):
        b.scatter(
            r["diameter_arcsec"], j, color=red if j > 1 else blue, marker="D" if j > 1 else "o"
        )
        b.text(r["diameter_arcsec"] + 1, j, f"{r['diameter_arcsec']:.2f}", va="center")
    b.set(xlim=(25, 60), ylim=(3.6, -0.6))
    b.set_xlabel("Implied diameter (arcseconds)    * conditional")
    save(fig, "triangles")


if __name__ == "__main__":
    run(study, plot)
