"""Compare successive readings on named clocks and instruments in the historical logs."""

import csv
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import median

if __package__:
    from .reading_series import by, records, run
else:
    from reading_series import by, records, run


def ids(rows):
    return " ".join(sorted(r["id"] for r in rows))


def single(rows, **attrs):
    (row,) = (r for r in rows if all(r[key] == value for key, value in attrs.items()))
    return row


def proportional(reading, endpoint, interval=19 * 3600):
    """Clock reads t + endpoint * (t - reset) / interval. Invert for the offset."""
    return Fraction((reading - 6 * 3600) * endpoint, interval + endpoint)


def wandsbek(db):
    """XIII, pp. 129–130. Time units of several bare expressions come from their rows."""
    rr = list(records(db, 13, (129, 130)))
    # Each triplet is in the printed order: middle, largest, tower.
    checks = [
        ("First emergence report", 129, ("H. 7 M. 57⅚", "H. 7 M. 58⅙", "H. 7 M. 52")),
        ("Vulture I", 130, ("H. 8 M. 11⅔", "H. 8 M. 11¾", "H. 8 M. 4½")),
        ("Vulture II", 130, ("8ᴴ 34½ᴹ", "8 35½", "8 26½")),
        ("Three stellar times", 130, ("9ᴴ 9½′", "9ᴴ 9½′", "9 0")),
        ("Final clock check", 130, ("9ᴴ 27⅚ᴹ", "9 28¾", "9 19½")),
    ]
    # At 9h09½ the single value is explicitly shared by both lower clocks.
    bare = {
        "8 35½": 30930,
        "8 26½": 30390,
        "9ᴴ 9½′": 32970,
        "9 0": 32400,
        "9 28¾": 34125,
        "9 19½": 33570,
    }
    end = single(rr, page=130, x="12′ 25″")
    group = [r for r in rr if r["locus"] == end["locus"]]
    # The two 40s (meridian correction and time seconds) cannot be told apart by ID.
    # Cite the full statement, including the meridian correction, for both endpoints.
    if sorted(r["x"] for r in group) != ["11", "12′ 25″", "40", "40"]:
        raise ValueError("Changed solar check")
    gains = {"middle": 700, "largest": 745}
    out = []
    for name, page, expressions in checks:
        pair = []
        for clock, x in zip(["middle", "largest", "tower"], expressions, strict=True):
            r = single(rr, page=page, x=x)
            t = bare[x] if x in bare else int(r["value"])
            pair.append(t)
            off = proportional(t, gains[clock]) if clock in gains else None
            out.append(
                dict(
                    check=name,
                    page=page,
                    clock=clock,
                    reading_s=t,
                    since_nominal_reset_on_clock_s=t - 21600,
                    solar_gain_s=gains.get(clock),
                    predicted_fast_s=round(float(off), 3) if off else None,
                    corrected_time_s=round(float(t - off), 3) if off else None,
                    minus_middle_s=t - pair[0],
                    reading_id=r["id"],
                    solar_check_ids=ids(group) if off else None,
                )
            )
    references = []
    for ref, x in [
        ("Tail of Ursa Major", "H. 9 M. 5"),
        ("Vulture", "H. 9 M. 7⅖"),
        ("Antinous", "H. 9 M. 9"),
    ]:
        r = single(rr, page=130, x=x)
        for clock in gains:
            row = single(out, check="Three stellar times", clock=clock)
            references.append(
                dict(
                    clock=clock,
                    reference=ref,
                    stellar_time_s=r["value"],
                    observed_fast_s=row["reading_s"] - r["value"],
                    constant_minus_star_s=row["reading_s"] - r["value"],
                    proportional_minus_star_s=round(row["corrected_time_s"] - int(r["value"]), 3),
                    check_id=row["reading_id"],
                    stellar_id=r["id"],
                )
            )
    return out, references


def forecast(history, t):
    """Use only earlier checks. Both estimates start at the latest measured difference."""
    last, offset = history[-1]
    xx = sum((u - last) ** 2 for u, v in history)
    xy = sum((u - last) * (v - offset) for u, v in history)
    if xx == 0 or t <= last:
        raise ValueError("Offset trend requires distinct, ordered times")
    return offset, offset + (t - last) * Fraction(xy, xx)


def september(db):
    observed = {r["id"]: r for r in records(db, 10, (111, 115), "a.unit='second_of_time'")}
    checks = []
    segments = defaultdict(list)
    previous = None
    last_x = last_y = 0
    parts = defaultdict(int)
    with Path(__file__).with_name("instrument_runs_pairs.csv").open() as f:
        for k, row in enumerate(csv.DictReader(f), 1):
            a, b = [observed[row[key + "_id"]] for key in ("first", "second")]
            if a["locus"] != b["locus"] or not a["locus"]:
                raise ValueError("Different sight lines")
            x, y = int(a["value"]), int(b["value"])
            day = row["day"]
            key = (day, row["first"], row["second"])
            if key != previous or min(x - last_x, y - last_y) <= 0:
                parts[key] += 1
            previous = key
            last_x, last_y = x, y
            segment = "-".join((day or "undated", row["first"], str(parts[key])))
            item = dict(
                order=k,
                page=a["page"],
                **row,
                segment=segment,
                first_s=x,
                second_s=y,
                first_minus_second_s=x - y,
            )
            segments[segment].append(item)
            checks.append(item)
    summary = []
    for segment, items in segments.items():
        first = items[0]
        reason = ""
        if not first["day"]:
            reason = "Day figure absent"
        elif first["day"] == "20":
            reason = "Observer warns against these observations"
        elif len(items) < 3:
            reason = "Fewer than three paired readings"
        history = []
        for row in items:
            t = row["second_s"]
            row["elapsed_s"] = t - first["second_s"]
            if history:
                row["gap_s"] = t - history[-1][0]
            if not reason and len(history) >= 2:
                flat, drift = forecast(history, t)
                row.update(
                    constant_s=flat,
                    changing_s=round(float(drift), 3),
                    constant_error_s=flat - row["first_minus_second_s"],
                    changing_error_s=round(float(drift - row["first_minus_second_s"]), 3),
                )
            history.append((t, row["first_minus_second_s"]))
        held = [r for r in items if "changing_s" in r]
        summary.append(
            dict(
                segment=segment,
                day=first["day"],
                first=first["first"],
                second=first["second"],
                pairs=len(items),
                span_s=items[-1]["elapsed_s"],
                withheld=len(held),
                change_s=history[-1][1] - history[0][1],
                constant_median_abs_s=median(abs(r["constant_error_s"]) for r in held)
                if held
                else None,
                changing_median_abs_s=round(median(abs(r["changing_error_s"]) for r in held), 4)
                if held
                else None,
                exclusion=reason,
            )
        )
    return checks, summary


def boundaries(db):
    alternatives = list(records(db, 11, 252))
    noon = single(alternatives, x="12^h^ 42⅓^m^")
    gain = single(alternatives, x="42½^m^")
    span = single(alternatives, x="3½")
    adjusted = single(list(records(db, 12, 48)), x="4", kind="clock_drift")
    additional = [r for r in records(db, 10, 111) if r["x"] in ("53^m^ 25^s^", "52^m^ 17^s^")]
    if len(additional) != 2:
        raise ValueError("Missing added times")
    return [
        dict(
            volume="X",
            page=111,
            clock="greatest and middle",
            reason="Later addition lacks hour figures",
            ids=ids(additional),
        ),
        dict(
            volume="XI",
            page=252,
            clock="greater",
            reason="9½ to noon gives a different interval from the printed 3½ if hours",
            indicated_gain_s=noon["value"] - 43200,
            reported_gain_s=gain["value"],
            ids=ids([noon, gain, span]),
        ),
        dict(
            volume="XII",
            page=48,
            clock="unspecified",
            reason="Two weights removed without resetting hands",
            reported_gain_s=adjusted["value"],
            ids=ids([adjusted]),
        ),
    ]


def quadrant(row):
    c = row["c"]
    tags = " ".join(c.get("table_row_qualifications", []))
    if c.get("year") == 1581 and c["month_name"] == "December" and c["day"] == 14:
        return "smaller" if "…" in row["x"] else "unattributed"
    for size in ("smaller", "larger"):
        if size + " quadrant" in tags:
            return size
    return ""


def solar(db):
    """Inventory by role, with the same windows as observing_checks.kassel."""
    selected = list(
        records(
            db,
            "K",
            (1, 115),
            "a.subject='Sun' AND a.quantity='altitude' AND a.role IN ('recorded_reading','historical_input')",
        )
    )
    screen = []
    for r in selected:
        c = r["c"]
        midday = c.get("clock_scope") == "series_midday_statement"
        category = (
            "midday series"
            if midday
            else "later selected meridian readings"
            if c.get("record_type") == "selected_meridian_solar_altitudes"
            else "lookup table"
            if c.get("record_type", "").startswith("historical_lookup_table")
            else "other reading"
            if r["role"] == "recorded_reading"
            else "other input"
        )
        item = dict(
            page=r["page"],
            role=r["role"],
            category=category,
            altitude_arcsec=r["value"],
            id=r["id"],
        )
        if midday:
            item.update(
                year=c["year"],
                month=c["month_name"],
                day=c["day"],
                quadrant=quadrant(r),
                following_adjustment_heading=bool(c.get("instrument_correction_statement")),
                precision_heading=bool(c.get("source_instrument_qualification")),
            )
        screen.append(item)
    noons = [r for r in screen if r["category"] == "midday series"]
    pairs = []
    for (year, month, day), group in by(
        [r for r in noons if r["quadrant"]], lambda r: (r["year"], r["month"], r["day"])
    ).items():
        small = single(group, quadrant="smaller")
        (other,) = [r for r in group if r is not small]
        pairs.append(
            dict(
                year=year,
                month=month,
                day=day,
                page=small["page"],
                other=other["quadrant"],
                smaller_arcsec=small["altitude_arcsec"],
                other_arcsec=other["altitude_arcsec"],
                other_minus_smaller_arcsec=other["altitude_arcsec"] - small["altitude_arcsec"],
                smaller_id=small["id"],
                other_id=other["id"],
            )
        )
    seasons = []

    def compare(label, summer, winter, june, dec):
        arc = summer - winter if summer and winter else None
        seasons.append(
            dict(
                case=label,
                june_n=len(june),
                december_n=len(dec),
                summer_arcsec=summer,
                winter_arcsec=winter,
                arc_sec=arc,
                corrected_arc_sec=arc + 192 if arc else None,
                tilt_sec=arc / 2 if arc else None,
                corrected_tilt_sec=arc / 2 + 96 if arc else None,
                june_ids=ids(june),
                december_ids=ids(dec),
            )
        )

    for year in range(1561, 1583):
        inside = [
            r
            for r in noons
            if r["year"] == year
            and r["day"]
            and 5 <= r["day"] <= 17
            and r["altitude_arcsec"] is not None
        ]
        june = [r for r in inside if r["month"] == "June"]
        dec = [r for r in inside if r["month"] == "December"]
        compare(
            year,
            max((r["altitude_arcsec"] for r in june), default=None),
            min((r["altitude_arcsec"] for r in dec), default=None),
            june,
            dec,
        )
    discussion = [
        r
        for r in records(db, "K", (86, 87), "a.subject='Sun' AND a.quantity='altitude'")
        if r["c"].get("source_context") == "kassel-uncorrected"
        and r["role"] == "contextual_coordinate"
    ]
    winter, summer = sorted(discussion, key=lambda r: r["value"])
    compare("Snellius 1564 and 1565", summer["value"], winter["value"], [summer], [winter])
    return screen, seasons, pairs


def sextant(db):
    rr = list(
        records(
            db,
            "K",
            (1, 115),
            "a.subject='Saturn' AND a.quantity='angular_separation' AND a.role IN ('recorded_reading','repeated_reading')",
        )
    )
    groups = []
    for (event, star), group in by(rr, lambda r: (r["event"], r["ref"])).items():
        c = group[0]["c"]
        kassel = all(
            r["c"].get("site") == "Kassel"
            and r["c"].get("instrument") == "sextant"
            and r["c"].get("observer") == "Jost Bürgi"
            for r in group
        )
        eq = [r for r in group if r["c"].get("source_equality_kind")]
        numeric = [r for r in group if r not in eq]
        extra = sum(r["c"].get("additional_repetitions", 0) for r in group)
        reason = (
            "outside Kassel series"
            if not kassel
            else "event or star unspecified"
            if not event or not star
            else "incomplete values"
            if any(r["value"] is None for r in group)
            else "one numerical cell"
            if len(numeric) < 2
            else ""
        )
        values = [r["value"] for r in numeric if r["value"] is not None]
        groups.append(
            dict(
                event=event,
                star=star,
                page=group[0]["page"],
                year=c.get("year"),
                month=c.get("month"),
                day=c.get("day"),
                kassel=kassel,
                n=len(group),
                repeated_role=sum(r["role"] == "repeated_reading" for r in group),
                equality_cells=len(eq),
                further_claimed_repetitions=extra,
                numerical_cells=len(values),
                exclusion=reason,
                median_arcsec=median(values) if not reason else None,
                range_arcsec=max(values) - min(values) if not reason else None,
                ids=ids(group),
            )
        )
    mars = list(records(db, "K", 35, "a.quantity='angular_separation'"))
    cross = single(
        mars, subject="right shoulder of Aquarius", ref="southern extremity of tail of Cetus"
    )
    pair = [
        r
        for r in mars
        if r["subject"] == "Mars"
        and r["role"] == "recorded_reading"
        and r["c"].get("day") == 22
        and r["c"].get("month") == 8
    ]
    left = single(pair, ref=cross["ref"])
    right = single(pair, ref=cross["subject"])
    if not left["event"] or left["event"] != right["event"]:
        raise ValueError("Missing Mars event")
    closure = [
        dict(
            year=1593,
            month=8,
            day=22,
            page=35,
            mars_cetus_arcsec=left["value"],
            mars_aquarius_arcsec=right["value"],
            star_pair_arcsec=cross["value"],
            sum_minus_star_pair_arcsec=left["value"] + right["value"] - cross["value"],
            ids=ids([left, right, cross]),
        )
    ]
    return groups, closure


def study(db):
    """How long did a setting hold? Clock forecasts and repeated angle checks."""
    eclipse, stars = wandsbek(db)
    checks, segments = september(db)
    screen, seasons, quadrants = solar(db)
    groups, closure = sextant(db)
    return {
        "instrument-runs-" + k: v
        for k, v in dict(
            wandsbek=eclipse,
            stars=stars,
            clocks=checks,
            segments=segments,
            boundaries=boundaries(db),
            solar=screen,
            seasons=seasons,
            quadrants=quadrants,
            saturn=groups,
            closure=closure,
        ).items()
    }


def plot(tables, output):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator

    blue, red, ink, green = "#076578", "#b54923", "#1b3747", "#586637"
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

    def table(name):
        return tables["instrument-runs-" + name]

    def panels(title):
        fig, axs = plt.subplots(2, 2, figsize=(12, 7.7), layout="constrained")
        fig.suptitle(title, fontsize=18, fontweight="bold")
        for ax in axs.flat:
            ax.set_axisbelow(True)
            ax.grid(axis="y", color="#d9e4e3")
        return fig, axs.flat

    def save(fig, name):
        fig.savefig(output / ("instrument-runs-" + name + ".png"), dpi=155)
        plt.close(fig)

    fig, (ax, bx, cx, dx) = panels("How long did two clocks agree?")
    rows = table("wandsbek")
    ax.set(
        title="Wandsbek · after the solar reset",
        xlabel="Hours after about 6 p.m.",
        ylabel="Clock ahead of reference (s)",
    )
    ax.axhline(0, color=ink, ls=":", label="Constant after reset")
    for clock, gain, color in [("middle", 700, blue), ("largest", 745, red)]:
        ax.plot([0, 4], [0, gain * 4 / 19], color=color, label=clock.capitalize())
    for r in table("stars")[::2]:
        t = (int(r["stellar_time_s"]) - 21600) / 3600
        ax.scatter(t, r["observed_fast_s"], marker="D", color=ink)
        ax.annotate(r["reference"], (t - 0.07, r["observed_fast_s"]), ha="right")
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    ax.set_ylim(-12, 305)
    for clock, color, marker in [("largest", blue, "o"), ("tower", red, "s")]:
        subset = [r for r in rows if r["clock"] == clock]
        bx.scatter(
            range(5),
            [r["minus_middle_s"] for r in subset],
            color=color,
            marker=marker,
            label=clock.capitalize(),
        )
    bx.set(title="Five comparisons during the eclipse", ylabel="Clock minus middle (s)")
    bx.set_xticks(range(5), ["Emergence", "Vulture I", "Vulture II", "Three stars", "Final"])
    bx.legend(loc="center right", frameon=False)
    cx.set(
        title="September 6, 1581 · paired star observations",
        xlabel="Hours since first sight on middle clock",
        ylabel="Greatest minus middle (s)",
    )
    run6 = [r for r in table("clocks") if r["day"] == "6"]
    for field, name, color, marker in [
        ("first_minus_second_s", "Recorded", ink, "o"),
        ("constant_s", "Last offset", red, "+"),
        ("changing_s", "With trend", blue, "x"),
    ]:
        pts = [r for r in run6 if field in r]
        cx.scatter(
            [r["elapsed_s"] / 3600 for r in pts],
            [r[field] for r in pts],
            label=name,
            color=color,
            marker=marker,
        )
    cx.legend(frameon=False, fontsize=9)
    dx.set(
        title="All withheld readings · September 6–26",
        xlabel="Minutes since preceding paired reading",
        ylabel="Absolute forecast error (s)",
    )
    pts = [r for r in table("clocks") if "constant_s" in r]
    for field, name, color, marker in [
        ("constant_error_s", "Last offset", red, "+"),
        ("changing_error_s", "With trend", blue, "x"),
    ]:
        dx.scatter(
            [r["gap_s"] / 60 for r in pts],
            [abs(r[field]) for r in pts],
            label=name,
            color=color,
            marker=marker,
        )
    dx.legend(frameon=False)
    save(fig, "clocks")
    fig, (ax, bx, cx, dx) = panels("Which checks did the Kassel instruments supply?")
    seasons = table("seasons")
    for a in (ax, bx):
        a.set_xticks([1561, 1564, 1566, 1570, 1574, 1578, 1582])
        a.axvline(1566, color=ink, lw=0.8, ls=":")
        a.set_xlim(1560.5, 1582.5)
    ax.set(
        title="Two seasonal windows · years as printed", ylabel="Difference from the cited pair (′)"
    )
    for key, label, base, color, marker in [
        ("summer_arcsec", "June high", 223920, blue, "o"),
        ("winter_arcsec", "December low", 54720, red, "s"),
    ]:
        part = [r for r in seasons[:-1] if r[key] is not None]
        ax.scatter(
            [r["case"] for r in part],
            [float(r[key] - base) / 60 for r in part],
            label=label,
            color=color,
            marker=marker,
        )
    ax.legend(frameon=False)
    bx.set(
        title="Seasonal arc before and after the 1566 report",
        ylabel="Summer minus winter, less 47° (′)",
    )
    for k, color, marker, label in [
        ("arc_sec", blue, "o", "Readings"),
        ("corrected_arc_sec", red, "s", "With fixed offsets"),
    ]:
        complete = [r for r in seasons if r[k] is not None]
        bx.scatter(
            [r["case"] for r in complete[:-1]],
            [float(r[k] - 169200) / 60 for r in complete[:-1]],
            label=label,
            color=color,
            marker=marker,
        )
        bx.scatter(
            [1566],
            [float(complete[-1][k] - 169200) / 60],
            marker="D",
            facecolors="none",
            edgecolors=color,
            s=70,
        )
    bx.annotate("1564–65 pair in prose", (1566.7, 2))
    bx.legend(frameon=False, loc="lower left")
    cx.set(title="Readings on the same day", ylabel="Other minus smaller quadrant (′)")
    pairs = table("quadrants")
    for i, r in enumerate(pairs):
        cx.scatter(
            i,
            float(r["other_minus_smaller_arcsec"]) / 60,
            color=blue if i < 4 else red,
            s=55,
            marker="o" if i < 4 else "D",
        )
    cx.set_xticks(
        range(5), ["Jun 11\n1569", "Jun 12\n1569", "Jan 2\n1573", "Jun 12\n1574", "Dec 14\n1581"]
    )
    cx.set_xlabel("Blue circles for larger quadrant · diamond for unnamed instrument")
    cx.axhline(0, color=ink, lw=0.7)
    cx.yaxis.set_major_locator(MaxNLocator(integer=True))
    dx.set(
        title="Saturn · numerical repeats only", xlabel="Median separation (°)", ylabel="Range (″)"
    )
    for leo, color, marker, label in [
        (False, green, "o", "Other stars"),
        (True, red, "x", "Regulus"),
    ]:
        rows = [
            r
            for r in table("saturn")
            if not r["exclusion"] and (r["star"] == "heart of Leo") == leo
        ]
        dx.scatter(
            [float(r["median_arcsec"]) / 3600 for r in rows],
            [float(r["range_arcsec"]) for r in rows],
            marker=marker,
            color=color,
            label=label,
        )
    dx.legend(frameon=False)
    save(fig, "kassel")


if __name__ == "__main__":
    run(study, plot)
