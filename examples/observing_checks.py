"""Reconstruct historical tests on instruments, the air and observing clocks."""

from collections import defaultdict
from statistics import median

if __package__:
    from .reading_series import by, records, run
else:
    from reading_series import by, records, run


def ids(rr):
    return " ".join(sorted(r["id"] for r in rr))


def solstices(db):
    data = list(
        records(
            db,
            "K",
            (86, 87),
            "a.subject IN ('Sun','equator') AND a.quantity IN ('obliquity','altitude')",
        )
    )
    out = []
    for case, context in [
        ("reported", "kassel-uncorrected"),
        ("corrected", "kassel-tycho-correction"),
    ]:
        rr = [r for r in data if r["c"].get("source_context") == context]

        def values(kind, subject="Sun", group=rr):
            return sorted(
                r["value"]
                for r in group
                if r["kind"] == kind
                and r["subject"] == subject
                and r["role"] in ("contextual_coordinate", "reduction")
            )

        winter, summer = values("altitude")
        tilt, equator = (summer - winter) / 2, (summer + winter) / 2
        if values("obliquity") != [tilt] or values("altitude", "equator") != [equator]:
            raise ValueError("Snellius comparison differs")
        out.append(
            dict(
                case=case,
                winter_arcsec=winter,
                summer_arcsec=summer,
                tilt_arcsec=tilt,
                equator_arcsec=equator,
                pole_arcsec=90 * 3600 - equator,
                ids=ids(rr),
            )
        )
    return out


def kassel(db, reference):
    series = []
    for r in records(
        db, "K", (1, 115), "a.quantity='altitude' AND a.subject='Sun' AND a.role='recorded_reading'"
    ):
        c = r["c"]
        if c.get("clock_scope") != "series_midday_statement":
            continue
        month = c.get("month_name")
        day = c.get("day")
        keep = bool(
            month in ("June", "December") and day and 5 <= day <= 17 and r["value"] is not None
        )
        series.append(
            dict(
                year=c["year"],
                month=month,
                day=day,
                page=r["page"],
                selected=keep,
                altitude_arcsec=r["value"],
                id=r["id"],
            )
        )
    groups = by([r for r in series if r["selected"]], lambda r: (r["year"], r["month"]))
    pairs = []
    correction = reference[1]["tilt_arcsec"] - reference[0]["tilt_arcsec"]
    for year in sorted({r["year"] for r in series}):
        highs = groups[year, "June"]
        lows = groups[year, "December"]
        tilt = None
        if highs and lows:
            tilt = (
                max(r["altitude_arcsec"] for r in highs) - min(r["altitude_arcsec"] for r in lows)
            ) / 2
        pairs.append(
            dict(
                year=year,
                june=len(highs),
                december=len(lows),
                half_range_arcsec=tilt,
                with_fixed_offsets_arcsec=tilt + correction if tilt is not None else None,
                ids=ids(highs + lows),
            )
        )
    return series, pairs


def augsburg(db):
    # A derivation records each individual argument plus the shared 48 degree anchor.
    inputs = defaultdict(list)
    for output, uid in db.execute("""SELECT d.output_quantity_id,i.quantity_id FROM derivations d
           JOIN derivation_inputs i ON i.derivation_id=d.id WHERE d.output_quantity_id LIKE 'assertion-v10-%'"""):
        inputs[output].append(uid)
    rows = {
        r["id"]: r for r in records(db, 10, (19, 20), "a.subject='Augsburg instrument separations'")
    }
    result = []
    for uid, r in rows.items():
        if r["page"] != 19 or r["kind"] != "instrument_separation_bias":
            continue
        linked = [rows[k] for k in inputs[uid]]
        (arg,) = [v for v in linked if v["page"] == 19]
        (anchor,) = [v for v in linked if v["page"] == 20 and v["kind"] == "calculation_angle"]
        (bias,) = [
            v for v in linked if v["page"] == 20 and v["kind"] == "instrument_separation_bias"
        ]
        expected = arg["value"] * bias["value"] / anchor["value"]
        result.append(
            dict(
                degrees=arg["value"] / 3600,
                subtract_arcsec=r["value"],
                proportional_arcsec=expected,
                printed_minus_proportional_arcsec=r["value"] - expected,
                ids=ids([r, *linked]),
            )
        )
    if {r["degrees"] for r in result} != set(range(1, 61)):
        raise ValueError("Incomplete instrument table")
    return sorted(result, key=lambda r: r["degrees"])


def sextant(db):
    rr = [
        r
        for r in records(
            db,
            "K",
            (13, 94),
            "a.subject='Saturn' AND a.quantity='angular_separation' AND a.role IN ('recorded_reading','repeated_reading')",
        )
        if r["c"].get("instrument") == "sextant"
        and r["c"].get("site") == "Kassel"
        and r["event"]
        and r["ref"]
    ]
    out = []
    for (event, ref), group in by(rr, lambda r: (r["event"], r["ref"])).items():
        if len(group) < 2:
            continue
        c = group[0]["c"]
        values = [r["value"] for r in group if r["value"] is not None]
        complete = len(values) == len(group)
        out.append(
            dict(
                event=event,
                star=ref,
                year=c.get("year"),
                month=c.get("month"),
                day=c.get("day"),
                n=len(group),
                exact=len(values),
                median_arcsec=median(values) if complete else None,
                range_arcsec=max(values) - min(values) if complete else None,
                ids=ids(group),
            )
        )
    return out


def saturn(db):
    rr = list(records(db, 11, 50, "a.subject IN ('Saturn','observing clock')"))
    out = []
    for event, group in by(rr, lambda r: r["event"]).items():
        if not event or not any(
            r["c"].get("source_column_label") == "♄ was distant from Aldebaran" for r in group
        ):
            continue
        values = {r["kind"]: r["value"] for r in group}
        out.append(
            dict(
                clock_seconds=values["recorded_clock"],
                height_arcsec=values["altitude"],
                declination_arcsec=values["declination"],
                distance_arcsec=values["unclassified_angle"],
                ids=ids(group),
            )
        )
    if len(out) != 3:
        raise ValueError("Saturn clock grouping")
    return sorted(out, key=lambda r: r["clock_seconds"])


def arcturus(db):
    rr = list(records(db, 12, 157, "a.subject IN ('Mercury','Arcturus','observing clock')"))
    altitudes = [
        r
        for r in rr
        if r["subject"] == "Mercury" and r["kind"] == "altitude" and r["c"].get("day") == 18
    ]
    out = []
    for event, group in by(rr, lambda r: r["event"]).items():
        if not event or not any(
            r["subject"] == "Arcturus" and r["kind"] == "declination" for r in group
        ):
            continue
        v = {r["kind"]: r["value"] for r in group}
        out.append(
            dict(
                clock_seconds=v.get("recorded_clock"),
                height_arcsec=v.get("altitude"),
                first_arcsec=v["declination"],
                next_column_arcsec=v["unclassified_angle"],
                first_minus_next_arcsec=v["declination"] - v["unclassified_angle"],
                ids=ids(group),
            )
        )
    heights = [r["height_arcsec"] for r in out if r["height_arcsec"]]
    coverage = [
        dict(
            altitude_arcsec=r["value"],
            bracketed=min(heights) <= r["value"] <= max(heights),
            id=r["id"],
        )
        for r in altitudes
    ]
    return sorted(out, key=lambda r: r["height_arcsec"] or 0), coverage


def clocks(db):
    result = []
    for volume in (10, 11):
        for r in records(db, volume, (1, 400), "a.quantity='clock_drift'"):
            c = r["c"]
            same = (
                volume == 11
                and r["page"] in (16, 17)
                and c.get("day") == 2
                and "six separate" in c.get("source_evidence_summary", "")
            )
            result.append(
                dict(
                    volume=volume,
                    page=r["page"],
                    unit=r["unit"],
                    magnitude=r["value"],
                    same_transit=same,
                    id=r["id"],
                )
            )
    subset = [r for r in result if r["same_transit"]]
    for r in subset:
        rest = [s["magnitude"] for s in subset if s is not r]
        r["left_out_minus_median_seconds"] = r["magnitude"] - median(rest)
    return result


def study(db):
    """Rebuild comparisons from the reviewed quantities and recorded contexts."""
    ref = solstices(db)
    series, pairs = kassel(db, ref)
    stars, heights = arcturus(db)
    return {
        "kassel-solstices": ref,
        "kassel-noons": series,
        "kassel-seasons": pairs,
        "augsburg-scale": augsburg(db),
        "burgi-saturn": sextant(db),
        "saturn-setting": saturn(db),
        "arcturus-check": stars,
        "mercury-heights": heights,
        "clock-comparisons": clocks(db),
    }


def plot(tables, output):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 2, figsize=(11.6, 7.7), layout="constrained")
    blue, red = "#18587d", "#a54218"
    ax = axes[0, 0]
    for i, r in enumerate(tables["kassel-seasons"]):
        if r["half_range_arcsec"] is None:
            continue
        a, b = [
            float(r[k] - 84600) / 60 for k in ("half_range_arcsec", "with_fixed_offsets_arcsec")
        ]
        ax.plot([r["year"]] * 2, [a, b], color="0.65")
        for y, color, marker, label in [
            (a, blue, "o", "Half the range"),
            (b, red, "D", "With fixed offsets"),
        ]:
            ax.scatter(
                r["year"], y, c=color, marker=marker, label=label if not i else None, zorder=5
            )
    ax.axhline(1.5, ls=":", color="0.3", label="Tycho")
    ax.legend(fontsize=8, loc="lower left")
    ax.set_xticks(range(1561, 1582, 4))
    ax.set(
        title="Kassel  ·  June and December",
        ylabel="Arcminutes from 23°30′",
        xlabel="Year with both seasons",
    )
    ax = axes[0, 1]
    rr = tables["augsburg-scale"]
    ax.scatter(
        [float(r["degrees"]) for r in rr],
        [float(r["printed_minus_proportional_arcsec"]) for r in rr],
        s=14,
        c=blue,
    )
    ax.set(
        title="Augsburg  ·  correction table",
        xlabel="Tabulated angle (degrees)",
        ylabel="Printed minus proportional (arcseconds)",
    )
    ax = axes[1, 0]
    rr = [r for r in tables["burgi-saturn"] if r["exact"] == r["n"]]
    for reg, label, color in [(False, "Other stars", blue), (True, "Regulus", red)]:
        v = [r for r in rr if (r["star"] == "heart of Leo") == reg]
        ax.scatter(
            [float(r["median_arcsec"]) / 3600 for r in v],
            [float(r["range_arcsec"]) for r in v],
            c=color,
            label=label,
            alpha=0.8,
        )
    ax.set(
        title="Kassel  ·  repeated Saturn distances",
        xlabel="Median separation (degrees)",
        ylabel="Range in one group (arcseconds)",
    )
    ax.legend(fontsize=8)
    ax = axes[1, 1]
    rr = tables["arcturus-check"]
    ax.scatter(
        [float(r["height_arcsec"]) / 3600 for r in rr if r["height_arcsec"]],
        [float(r["first_minus_next_arcsec"]) for r in rr if r["height_arcsec"]],
        color=blue,
        label="Arcturus",
    )
    ax.scatter(
        [float(r["altitude_arcsec"]) / 3600 for r in tables["mercury-heights"]],
        [-115] * len(tables["mercury-heights"]),
        marker="|",
        s=130,
        c=red,
        label="Mercury heights only",
    )
    ax.axhline(0, ls=":", color="0.4")
    ax.set(
        title="Hven  ·  February 18, 1591",
        xlabel="Altitude (degrees)",
        ylabel="First minus next column (arcseconds)",
        yticks=[-90, -60, -30, 0, 30, 60, 90],
    )
    ax.legend(fontsize=8, loc="upper left")
    for ax in axes.flat:
        ax.spines[["right", "top"]].set_visible(False)
        ax.grid(axis="y", alpha=0.18)
    fig.savefig(output / "observing-checks.png", dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    run(study, plot)
