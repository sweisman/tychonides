"""Compare Origanus's clock arguments and horizon tables with their printed rules."""

import csv
import re
from collections import Counter
from datetime import date
from fractions import Fraction
from math import acos, asin, atan2, cos, degrees, pi, radians, sin, tan
from pathlib import Path

if __package__:
    from .reading_series import by, records, run
else:
    from reading_series import by, records, run

PRIOR = 23 + 28 / 60
POSTERIOR = 23 + 31.5 / 60
SITE = 52 + 20 / 60
LATITUDES = {
    91: [6, 12, 16, 20, 24, 27, 30, 32, 34, 35, 36, 37, 38, 39],
    92: range(40, 54),
    93: [*range(54, 67), 66 + 32 / 60],
}


def reviewed(name):
    with Path(__file__).with_name(f"origanus-{name}-rows.csv").open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def literal(r):
    """Use the first expression in a recte pair, even when value_exact gives the second."""
    if r["value"] is None:
        return None
    if "[recte:" not in r["x"]:
        return r["value"]
    numbers = list(map(int, re.findall(r"\d+", r["x"].split("[")[0])))
    units = (3600, 60, 1) if "°" in r["x"] or "^h^" in r["x"] else (60, 1)
    return sum(n * u for n, u in zip(numbers, units, strict=False))


def verify(series, ordered, scope):
    # The edition supplies the order, never a fit to the expected motion.
    if Counter(map(literal, series)) != Counter(ordered):
        raise ValueError(f"Recheck the reviewed table on {scope}")
    return {literal(r): int(r["value"]) for r in series if "[recte:" in r["x"]}


def declination(lon, epsilon):
    return asin(sin(radians(epsilon)) * sin(radians(lon)))


def semi(lat, lon, epsilon):
    argument = -tan(radians(lat)) * tan(declination(lon, epsilon))
    if abs(argument) > 1 + 1e-12:
        return None
    return acos(min(1, max(-1, argument))) * 43200 / pi


def daylight(db):
    rows = []
    groups = by(
        records(
            db,
            "O",
            (91, 93),
            "a.quantity='clock_elapsed_time' AND a.role='calculation_intermediate'",
        ),
        lambda r: r["locus"],
    )
    for row in reviewed("daylight"):
        p, lon = int(row["page"]), int(row["argument_deg"])
        sec = [int(row[f"minutes_{i}"]) * 60 for i in range(1, 15)]
        loc = row["source_locus"]
        group = groups.pop(loc)
        if (
            group[0]["page"] != p
            or group[0]["c"]["source_row_labels"][lon // 3]["source_locus_id"] != loc
        ):
            raise ValueError(loc)
        changed = verify(group, sec, loc)
        for lat, t in zip(LATITUDES[p], sec, strict=True):
            later = semi(lat, lon, POSTERIOR)
            rows.append(
                dict(
                    page=p,
                    source_locus=loc,
                    latitude_deg=round(lat, 6),
                    argument_deg=lon,
                    printed_half_s=t,
                    editorial_half_s=changed.get(t),
                    north_day_s=2 * t,
                    south_day_s=86400 - 2 * t,
                    printed_minus_prior_s=round(t - semi(lat, lon, PRIOR), 2),
                    printed_minus_posterior_s=round(t - later, 2) if later is not None else None,
                )
            )
    if groups:
        raise ValueError("Unchecked daylength rows")
    return rows


def interpolate(a, b, minute):
    return a + (b - a) * Fraction(minute, 60)


def nearest(t):
    return int(t + Fraction(1, 2))


def houses(db):
    arguments = {}
    for r in records(db, "O", 279, "a.quantity='calculation_epoch'"):
        for label in r["c"]["source_roles_by_quantity"]:
            if r["id"] == label["reference"]["id"]:
                arguments[label["value"]] = r["value"]
    lo, hi, out = (arguments[x + " table argument"] for x in ["lower", "upper", "interpolated"])
    if nearest(interpolate(lo, hi, 42)) != out:
        raise ValueError("Changed worked example")
    clocks = by(
        records(
            db,
            "O",
            (299, 370),
            """(a.quantity='calculation_epoch' AND a.role='calculation_epoch') OR
 (a.quantity='clock_elapsed_time' AND a.role='historical_input')""",
        ),
        lambda r: (r["page"], r["kind"]),
    )
    rows = []
    for p, page in by(reviewed("house"), lambda r: int(r["page"])).items():
        times = [int(r["time_s"]) if r["time_s"] else None for r in page]
        diffs = [int(r["difference_s"]) if r["difference_s"] else None for r in page]
        if p == 336 and times[12:14] != [lo, hi]:
            raise ValueError("Changed Taurus arguments")
        corrected = verify(clocks.pop((p, "calculation_epoch")), times, p)
        increments = verify(clocks.pop((p, "clock_elapsed_time")), diffs[1:], p)
        for i in range(1, len(page)):
            a, b, d = times[i - 1], times[i], diffs[i]
            degree = int(page[i - 1]["degree"])
            valid = (
                degree + 1 == int(page[i]["degree"]) and a is not None and b is not None and b > a
            )
            row = dict(
                page=p,
                lower_degree=degree,
                upper_degree=int(page[i]["degree"]),
                time_s=a,
                next_s=b,
                difference_s=d,
                editorial_time_s=corrected.get(a),
                editorial_next_s=corrected.get(b),
                editorial_difference_s=increments.get(d),
                rising_step=valid,
            )
            if valid:
                row.update(
                    step_s=b - a,
                    step_minus_difference_s=b - a - d if d is not None else None,
                    max_half_second_arcsec=round(1800 / (b - a), 3),
                    minute_returns=sum(
                        nearest(Fraction((nearest(interpolate(a, b, j)) - a) * 60, b - a)) == j
                        for j in range(60)
                    ),
                    # How many last whole arcseconds would round into the next degree?
                    rounds_up_arcsec=1800 // (b - a),
                )
            rows.append(row)
    if clocks:
        raise ValueError("Unchecked house pages")
    return rows


def sphere(lat, lon, eps):
    phi = radians(lat)
    delta = declination(lon, eps)
    ra = degrees(atan2(cos(radians(eps)) * sin(radians(lon)), cos(radians(lon)))) % 360
    ad = degrees(asin(tan(phi) * tan(delta)))
    return dict(
        rising_amplitude=degrees(asin(sin(delta) / cos(phi))),
        ascensional_difference=ad,
        oblique_ascension=(ra - ad) % 360,
    )


def wrap(angle):
    return (angle + 180) % 360 - 180


def norm(s):
    return " ".join(s.partition("[recte:")[0].split())


def horizon(db):
    rows = []
    for p, kind in [
        (217, "rising_amplitude"),
        (219, "ascensional_difference"),
        *((j, "oblique_ascension") for j in range(220, 224)),
    ]:
        series = records(db, "O", p, f"a.quantity='{kind}' and a.role='historical_input'")
        for loc, group in by(series, lambda r: r["locus"]).items():
            f = group[0]["c"]["source_fields_original"]
            cells = [norm(f[str(2 + j * (1 if p < 220 else 2))]) for j in range(6)]
            if Counter(cells) != Counter(norm(r["x"]) for r in group):
                raise ValueError(loc)
            values = {norm(r["x"]): r for r in group}
            for j, cell in enumerate(cells):
                r = values[cell]
                lon = int(f["1"]) + 30 * (j % 3 if p < 220 else j) + (180 if p in (221, 223) else 0)
                eps = PRIOR if p < 220 and j < 3 else POSTERIOR
                t = literal(r)
                row = dict(
                    page=p,
                    source_locus=loc,
                    kind=kind,
                    longitude_deg=lon,
                    heading_deg=round(eps, 6),
                    printed_arcsec=t,
                    editorial_arcsec=r["value"] if "[recte:" in r["x"] else None,
                )
                if t is not None:
                    for label, e in [("prior", PRIOR), ("posterior", POSTERIOR)]:
                        row[label + "_error_arcsec"] = round(
                            wrap(float(t) / 3600 - sphere(SITE, lon, e)[kind]) * 3600, 2
                        )
                rows.append(row)
    return rows


def stars(db):
    rows = []
    series = records(
        db, "O", (225, 233), "a.role='historical_input' AND a.quantity!='geographical_latitude'"
    )

    def key(r):
        cat = next(
            a["value"]
            for a in r["c"]["catalogue_attribution_by_quantity"]
            if a["reference"]["id"] == r["id"]
        )
        return r["locus"], cat

    for (loc, cat), group in by(series, key).items():
        q = {r["kind"]: r for r in group}
        amp = q["rising_amplitude"]
        direction = {"B": 1, "M": -1}.get(amp["x"][0])
        a, ad, oa, od = [
            literal(q[k])
            for k in [
                "rising_amplitude",
                "ascensional_difference",
                "oblique_ascension",
                "oblique_descension",
            ]
        ]
        row = dict(
            page=amp["page"],
            source_locus=loc,
            catalogue=cat,
            sign=direction,
            amplitude_arcsec=a,
            difference_arcsec=ad,
            oblique_ascension_arcsec=oa,
            oblique_descension_arcsec=od,
        )
        if a is not None and ad is not None:
            delta = asin(sin(radians(a / 3600)) * cos(radians(SITE)))
            expected = degrees(asin(tan(radians(SITE)) * tan(delta)))
            row["difference_error_arcsec"] = round(float(ad) - 3600 * expected, 2)
        if direction and None not in (oa, od, ad):
            row["closure_arcsec"] = round(
                wrap(float(od - oa - 2 * direction * ad) / 3600) * 3600, 2
            )
        rows.append(row)
    return rows


# Part I, chapter III. In particular, retain the order CD at cycle 17.
JULIAN = [
    "GF",
    "E",
    "D",
    "C",
    "BA",
    "G",
    "F",
    "E",
    "DC",
    "B",
    "A",
    "G",
    "FE",
    "D",
    "C",
    "B",
    "AG",
    "F",
    "E",
    "D",
    "CB",
    "A",
    "G",
    "F",
    "ED",
    "C",
    "B",
    "A",
]
EARLY = [
    "CB",
    "A",
    "G",
    "F",
    "ED",
    "C",
    "B",
    "A",
    "GF",
    "E",
    "D",
    "C",
    "BA",
    "G",
    "F",
    "E",
    "CD",
    "B",
    "A",
    "G",
    "FE",
    "D",
    "C",
    "B",
    "AG",
    "F",
    "E",
    "D",
]
LATE = [
    "DC",
    "B",
    "A",
    "G",
    "FE",
    "D",
    "C",
    "B",
    "AG",
    "F",
    "E",
    "D",
    "CB",
    "A",
    "G",
    "F",
    "ED",
    "C",
    "B",
    "A",
    "GF",
    "E",
    "D",
    "C",
    "BA",
    "G",
    "F",
    "E",
]


def letters(weekday, leap):
    return "".join("ABCDEFG"[(6 - weekday - i) % 7] for i in range(1 + leap))


def calendar():
    for y in range(1500, 1800):
        i = (y + 8) % 28
        # Julian Jan 1 at noon, Monday = 0.
        z = y + 4799
        julian = (1 + (153 * 10 + 2) // 5 + 365 * z + z // 4 - 32083) % 7
        g = (EARLY if y < 1700 else LATE)[i]
        yield dict(
            year=y,
            cycle=i + 1,
            julian_table=JULIAN[i],
            julian_check=letters(julian, y % 4 == 0),
            gregorian_table=g,
            gregorian_check=letters(
                date(y, 1, 1).weekday(), y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)
            ),
            previous_table=EARLY[i] if y >= 1700 else None,
        )


def study(db):
    """Reconstruct four uses of Origanus's tables."""
    return {
        "origanus-daylight": daylight(db),
        "origanus-houses": houses(db),
        "origanus-horizon": horizon(db),
        "origanus-stars": stars(db),
        "origanus-calendar": list(calendar()),
    }


def plot(tables, output):
    import matplotlib.pyplot as plt
    import numpy as np

    fig, axes = plt.subplots(2, 2, figsize=(11.5, 7.3), layout="constrained")
    blue, rust, green = "#21587a", "#ac4522", "#287766"
    ax = axes[0, 0]
    days = tables["origanus-daylight"]
    for lat, color in zip((30, 54, 65), (blue, green, rust), strict=True):
        select = [r for r in days if r["latitude_deg"] == lat]
        ax.plot(
            [r["argument_deg"] for r in select],
            [r["south_day_s"] / 3600 for r in select],
            ".-",
            color=color,
            label=f"{lat}° N",
        )
    ax.set(
        title="Daylight with the Sun south of the equator",
        xlabel="Degrees past the autumn equinox",
        ylabel="Hours of daylight",
        xticks=range(0, 91, 15),
    )
    ax.legend(frameon=False)
    ax = axes[0, 1]
    for lat, color in zip((30, SITE, 65), (blue, green, rust), strict=True):
        xx = np.arange(361)
        ax.plot(
            xx,
            [sphere(lat, x, POSTERIOR)["rising_amplitude"] for x in xx],
            color=color,
            label="52°20′ N" if lat == SITE else f"{lat}° N",
        )
    h = [r for r in tables["origanus-horizon"] if r["page"] == 217 and r["heading_deg"] > 23.5]
    ax.scatter(
        [r["longitude_deg"] for r in h],
        [r["printed_arcsec"] / 3600 for r in h],
        s=10,
        color="#18322e",
        label="p. 217",
    )
    ax.set(
        title="Where the Sun rises",
        xlabel="Ecliptic longitude in degrees",
        ylabel="Degrees north of east",
        xticks=range(0, 361, 60),
    )
    ax.legend(frameon=False, ncol=2, fontsize=8)
    ax = axes[1, 0]
    from matplotlib.colors import ListedColormap
    from matplotlib.patches import Patch

    colors = {6: blue, 7: "#8ec5c2", 8: "#ead492", 11: rust, 0: "#623a59", None: "#e5e5e5"}
    codes = {key: i for i, key in enumerate(colors)}
    grid = np.full((6, 360), codes[None])
    for row in tables["origanus-houses"]:
        band, sign = divmod(row["page"] - 299, 12)
        grid[band, sign * 30 + row["lower_degree"]] = codes[row.get("rounds_up_arcsec")]
    ax.imshow(
        grid,
        cmap=ListedColormap(list(colors.values())),
        vmin=0,
        vmax=len(colors) - 1,
        aspect="auto",
        interpolation="nearest",
    )
    ax.set_yticks(range(6), [f"{p}–{p + 11}" for p in range(299, 371, 12)])
    ax.set(
        title="Final arcseconds rounding into the next degree",
        xlabel="Ecliptic longitude in degrees",
        ylabel="Pages",
        xticks=range(0, 361, 60),
    )
    ax.set_ylim(6.55, -0.5)
    ax.legend(
        handles=[
            Patch(facecolor=v, label=f"{k}″" if k is not None else "Unresolved")
            for k, v in colors.items()
        ],
        loc="lower center",
        ncol=6,
        frameon=False,
        fontsize=8,
        handlelength=1,
        columnspacing=1,
    )
    ax = axes[1, 1]
    years = [r for r in tables["origanus-calendar"] if 1696 <= r["year"] <= 1704]
    for j, field in enumerate(("julian_table", "gregorian_table", "gregorian_check")):
        for i, r in enumerate(years):
            ax.text(
                i,
                2 - j,
                r[field],
                ha="center",
                va="center",
                color="white",
                weight="bold",
                bbox=dict(
                    facecolor=rust if r["year"] == 1700 and j else blue,
                    edgecolor="none",
                    boxstyle="round,pad=.38",
                ),
            )
    ax.set(xlim=(-0.55, 8.55), ylim=(-0.55, 2.55), title="Sunday letters at the century boundary")
    ax.set_yticks([2, 1, 0], ["Julian", "Gregorian table", "Weekday check"])
    ax.set_xticks(range(9), [str(r["year"]) for r in years], rotation=35)
    for ax in axes.flat:
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="y", alpha=0.18)
    fig.savefig(output / "origanus.png", dpi=160)
    plt.close(fig)

    fig, panels = plt.subplots(2, 1, figsize=(10, 6.1), sharex=True, layout="constrained")
    for ax, p in zip(panels, (220, 222), strict=True):
        cases = [
            r
            for r in tables["origanus-horizon"]
            if r["page"] in (p, p + 1) and r["printed_arcsec"] is not None
        ]
        ax.axhline(0, color="0.55", lw=0.7)
        for key, color, label in [
            ("prior_error_arcsec", blue, "23°28′"),
            ("posterior_error_arcsec", rust, "23°31′30″"),
        ]:
            x = [r["longitude_deg"] for r in cases]
            y = np.array([r[key] / 60 for r in cases])
            inside = abs(y) <= 12
            ax.scatter(np.array(x)[inside], y[inside], s=10, c=color, label=label)
            for side, symbol in ((1, "^"), (-1, "v")):
                edge = side * y > 12
                ax.scatter(
                    np.array(x)[edge], np.full(edge.sum(), side * 12), marker=symbol, c=color, s=32
                )
        ax.set(
            ylim=(-13, 13),
            xlim=(-2, 362),
            xticks=range(0, 361, 30),
            ylabel="Printed minus calculated (′)",
            title=f"Oblique ascension on pp. {p}–{p + 1}   ·   printed tilt 23°31′30″",
        )
        ax.grid(alpha=0.15)
        ax.legend(ncol=2, fontsize=9, loc="upper left")
        ax.spines[["top", "right"]].set_visible(False)
    panels[-1].set_xlabel("Ecliptic longitude in degrees")
    fig.savefig(output / "origanus-ascensions.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    run(study, plot)
