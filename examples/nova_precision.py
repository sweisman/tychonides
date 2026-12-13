"""Repeated nova heights and the angular comparisons in Tycho's Progymnasmata."""

import csv
from fractions import Fraction
from itertools import product
from math import asin, cos, pi, sin, sqrt
from pathlib import Path

if __package__:
    from .reading_series import by, run
else:
    from reading_series import by, run


def selection(name):
    with Path(__file__).with_name("new-star-" + name + ".csv").open() as f:
        return list(csv.DictReader(f))


def citations(db):
    # Resolve against the released catalog, keeping stored selections as identifiers.
    return {
        uid: dict(
            id=uid,
            event=event,
            page=p,
            quantity=q,
            subject=s,
            role=role,
            expression=expr,
            value=Fraction(value) if value is not None else None,
        )
        for uid, event, p, q, s, role, expr, value in db.execute(
            """SELECT id,event_id,printed_page,quantity,subject,role,expression,value_exact
             FROM catalogue WHERE source_id='brahe-progymnasmata-erara' AND printed_page BETWEEN 344 AND 570"""
        )
    }


def single(rows, **fields):
    (result,) = [r for r in rows if all(r[k] == v for k, v in fields.items())]
    return result


def precision(records, page, phrase, quantity="stated_angular_precision"):
    return single(records.values(), page=page, quantity=quantity, expression=phrase)


def pole_checks(records, adopted):
    rr = [
        r
        for r in records.values()
        if 361 <= r["page"] <= 364 and r["quantity"] == "altitude" and r["event"]
    ]
    out = []
    for event, group in by(rr, lambda r: r["event"]).items():
        heights = [r for r in group if r["role"] == "recorded_reading"]
        if not any(r["subject"] == "site pole elevation" for r in group):
            continue
        lower, upper = sorted(heights, key=lambda r: r["value"])
        if lower["subject"] != upper["subject"]:
            raise ValueError("Different stars")
        result = single(group, subject="site pole elevation", role="reduction")
        mean = (lower["value"] + upper["value"]) / 2
        out.append(
            dict(
                event=event,
                page=result["page"],
                star=lower["subject"],
                upper_arcsec=upper["value"],
                lower_arcsec=lower["value"],
                midpoint_arcsec=mean,
                printed_arcsec=result["value"],
                midpoint_minus_printed=mean - result["value"],
                printed_minus_adopted=result["value"] - adopted["value"],
                change_in_pair_difference=2 * (result["value"] - adopted["value"]),
                upper_id=upper["id"],
                lower_id=lower["id"],
                printed_id=result["id"],
                adopted_id=adopted["id"],
            )
        )
    return sorted(out, key=lambda r: (r["page"], r["star"]))


def heights(records):
    selected = selection("altitudes")
    pole = records[single(selected, kind="pole")["id"]]
    sight = []
    groups = []
    scale = precision(records, 450, "third part of a single minute")
    for kind, phrase in (("upper", "one minute"), ("lower", "a third part")):
        recapitulation = precision(records, 444, phrase, "altitude_difference")
        adopted = records[single(selected, kind="adopted " + kind)["id"]]
        group = [r for r in selected if r["kind"] == kind]
        values = []
        for row in group:
            r = records[row["id"]]
            if r["role"] != "recorded_reading" or r["page"] != 360 or r["quantity"] != "altitude":
                raise ValueError("Changed altitude selection")
            h = r["value"]
            values.append(h)
            sight.append(
                dict(
                    date=row["date"],
                    kind=kind,
                    altitude_arcsec=h,
                    adopted_arcsec=adopted["value"],
                    minus_adopted=h - adopted["value"],
                    id=r["id"],
                    adopted_id=adopted["id"],
                )
            )
        groups.append(
            dict(
                kind=kind,
                count=len(values),
                range_arcsec=max(values) - min(values),
                summary_contrast_arcsec=recapitulation["value"],
                summary_id=recapitulation["id"],
                arithmetic_mean=sum(values) / len(values),
                adopted_arcsec=adopted["value"],
                adopted_id=adopted["id"],
            )
        )
    pairs = []
    for upper, lower in product(
        *([r for r in sight if r["kind"] == kind] for kind in ("upper", "lower"))
    ):
        d = 2 * pole["value"] - upper["altitude_arcsec"] - lower["altitude_arcsec"]
        pairs.append(
            dict(
                upper_date=upper["date"],
                lower_date=lower["date"],
                difference_arcsec=d,
                scale_arcsec=scale["value"],
                within_scale=abs(d) <= scale["value"],
                upper_id=upper["id"],
                lower_id=lower["id"],
                pole_id=pole["id"],
                scale_id=scale["id"],
            )
        )
    return sight, groups, pairs, pole_checks(records, pole)


def separation(lon_a, lat_a, lon_b, lat_b):
    """Great-circle distance in arcseconds for input angles in arcseconds."""
    unit = pi / 648000
    a, b, c, d = [float(v) * unit for v in (lon_a, lat_a, lon_b, lat_b)]
    hav = sin((b - d) / 2) ** 2 + cos(b) * cos(d) * sin((a - c) / 2) ** 2
    return 2 * asin(sqrt(min(1, max(0, hav)))) / unit


def distances(records):
    main = selection("distances")
    stars = selection("stars")
    place = single(selection("places"), kind="adopted")
    scale = precision(records, 507, "single minute")

    def coordinates(r):
        return (
            int(r["sign"]) * 108000 + records[r["longitude_id"]]["value"],
            records[r["latitude_id"]]["value"],
        )

    grid = []
    for star in stars:
        original = single(main, star=star["star"])
        r = records[original["id"]]
        if original["hip"] != star["hip"]:
            raise ValueError("Star mismatch")
        d = separation(*coordinates(star), *coordinates(place))
        grid.append(
            dict(
                number=star["star"],
                star=star["designation"],
                measured_arcsec=r["value"],
                from_coordinates=round(d, 4),
                measured_minus_computed=round(float(r["value"]) - d, 4),
                comparison_arcsec=scale["value"],
                within_scale=abs(r["value"] - d) <= scale["value"],
                reading_id=r["id"],
                star_longitude_id=star["longitude_id"],
                star_latitude_id=star["latitude_id"],
                nova_longitude_id=place["longitude_id"],
                nova_latitude_id=place["latitude_id"],
                scale_id=scale["id"],
            )
        )
    cross = []
    for r in selection("series"):
        if r["series"] not in ("Muñoz", "Hagecius, first version", "Hagecius, revised"):
            continue
        tycho = single(main, star=r["star"])
        if tycho["hip"] != r["hip"]:
            raise ValueError("Different reference stars")
        a, b = records[r["id"]], records[tycho["id"]]
        ref = (
            precision(records, 457, "half a minute of arc")
            if r["series"] == "Muñoz" and r["star"] == "2"
            else None
        )
        cross.append(
            dict(
                witness=r["series"],
                star=r["designation"],
                page=a["page"],
                witness_arcsec=a["value"],
                tycho_arcsec=b["value"],
                witness_minus_tycho=a["value"] - b["value"],
                comparison_arcsec=ref["value"] if ref else None,
                claim_id=ref["id"] if ref else None,
                witness_id=a["id"],
                tycho_id=b["id"],
            )
        )
    return grid, cross


def study(db):
    """Which repeated observations can test the stated angular precision?"""
    records = citations(db)
    rr, groups, pairs, poles = heights(records)
    grid, cross = distances(records)
    for row in poles:
        row["pairs_within_scale"] = sum(
            abs(r["difference_arcsec"] + row["change_in_pair_difference"]) <= r["scale_arcsec"]
            for r in pairs
        )
    return {
        "nova-precision-" + k: v
        for k, v in dict(
            heights=rr, groups=groups, pairs=pairs, poles=poles, grid=grid, sites=cross
        ).items()
    }


def plot(tables, output):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import TwoSlopeNorm
    from matplotlib.patches import Rectangle

    def tab(k):
        return tables["nova-precision-" + k]

    def date(s):
        return {"01": "Jan", "03": "Mar", "11": "Nov"}[s[5:7]] + " " + str(int(s[-2:]))

    ink, blue, red = "#132b41", "#036d77", "#ad411b"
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
    fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(12.6, 8), layout="constrained")
    fig.suptitle(
        "The star of 1572 · three different tests of precision", fontsize=18, fontweight="bold"
    )
    for ax in [a, c, d]:
        ax.set_axisbelow(True)
        ax.grid(axis="x", color="#dde4e3")
        ax.axvline(0, color=ink, lw=0.8)
    upper, lower = ([r for r in tab("heights") if r["kind"] == kind] for kind in ["upper", "lower"])
    for items, start, col, marker in ((upper, 0, blue, "o"), (lower, 4, red, "D")):
        a.scatter(
            [float(r["minus_adopted"]) for r in items],
            range(start, start + len(items)),
            color=col,
            marker=marker,
            s=47,
        )
    a.set_yticks(
        range(9), [r["kind"].capitalize() + " · " + date(r["date"]) for r in upper + lower]
    )
    a.set(
        title="Augsburg · November 1572 to March 1573",
        xlabel="Reading minus adopted altitude (″)",
        xlim=(-55, 55),
        ylim=(8.8, -0.8),
    )
    a.axhline(3.5, color=ink, lw=0.8)
    pairs = tab("pairs")
    values = [float(r["difference_arcsec"]) for r in pairs]
    b.imshow(
        [values[i : i + 5] for i in range(0, 20, 5)],
        norm=TwoSlopeNorm(vmin=-110, vcenter=0, vmax=110),
        cmap="BrBG",
        aspect="auto",
    )
    for idx, v in enumerate(values):
        i, j = divmod(idx, 5)
        b.text(
            j,
            i,
            f"{v:+.0f}″",
            va="center",
            ha="center",
            fontweight="bold",
            color=ink,
        )
        if pairs[idx]["within_scale"]:
            b.add_patch(Rectangle((j - 0.46, i - 0.46), 0.92, 0.92, ec=ink, lw=2, fill=False))
    b.set_xticks(range(5), [date(r["date"]) for r in lower])
    b.set_yticks(range(4), [date(r["date"]) for r in upper])
    b.set(
        title="Difference of pole distances · boxed at ±20″",
        xlabel="Lower culmination",
        ylabel="Upper culmination",
    )
    poles = tab("poles")
    c.scatter(
        [float(r["printed_minus_adopted"]) for r in poles], range(len(poles)), s=44, color=blue
    )
    c.set_yticks(
        range(len(poles)),
        [
            r["star"]
            .removeprefix("star in ")
            .removeprefix("star at ")
            .replace("Greater Bear", "UMa")
            .replace("Lesser Bear", "UMi")
            .replace(" beneath girdle", "")
            for r in poles
        ],
        fontsize=9,
    )
    c.set(
        title="Pole height from ten circumpolar stars",
        xlabel="Printed pole height minus 48°22′ (″)",
        ylim=(9.8, -0.8),
        xlim=(-35, 40),
    )
    grid = tab("grid")
    d.axvspan(-60, 60, color="#f5e7c8", zorder=-1)
    d.scatter(
        [r["measured_minus_computed"] for r in grid], range(len(grid)), color=red, marker="D", s=42
    )
    d.set_yticks(range(len(grid)), [r["number"] + " · " + r["star"] for r in grid])
    d.set(
        title="Nine distances on the printed star grid",
        xlabel="Measured minus computed distance (″)",
        ylim=(8.8, -0.8),
        xlim=(-67, 67),
    )
    fig.savefig(output / "nova-precision-checks.png", dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    run(study, plot)
