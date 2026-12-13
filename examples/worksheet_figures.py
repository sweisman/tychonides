"""Follow selected observing and opposition worksheets, preserving both source and scenario."""

import argparse
import csv
import sqlite3
from contextlib import closing
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
from statistics import median

FIGURES = Path(__file__).resolve().parents[1] / "docs" / "figures"
DAY = 86400
BLUE, ORANGE, GREEN, INK = "#205982", "#b14a1d", "#0c7166", "#163540"


def read(name):
    with (FIGURES / f"{name}.csv").open(encoding="utf-8", newline="") as src:
        return list(csv.DictReader(src))


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def scale(db):
    # The second "one minute" is the addition at about 20 degrees.
    examples = {
        5: ("b8eb6c902025983546bf", "d04c3219bef0246a7903"),
        10: ("8d48d374575f48102423", "fa55345a90cc470ab5a0"),
        20: ("ef61977c03aec522fd24", "7db7406557c9674eae70"),
    }
    cells = dict(
        db.execute("""SELECT id,value_exact FROM catalogue
        WHERE source_id='tycho-oo-10' AND printed_page=20
          AND subject='Augsburg instrument separations' AND unit='arcsecond'""")
    )
    results = []
    for p in read("augsburg-scale"):
        degrees = int(p["degrees"])
        signed = -F(p["subtract_arcsec"])
        extra, ids = "", ""
        if degrees in examples:
            a, b = ("assertion-v10-" + i for i in examples[degrees])
            if F(cells[a]) != degrees * 3600:
                raise ValueError("Check the supplementary argument")
            extra = F(cells[b])
            ids = f"{a} {b}"
        results.append(
            dict(
                degrees=degrees,
                table_arcsec=signed,
                table_ids=p["ids"],
                extra_arcsec=extra,
                extra_minus_table_arcsec=extra - signed if extra else "",
                extra_argument=("about" if degrees in (10, 20) else "given") if extra else "",
                extra_ids=ids,
            )
        )
    return results


def setting(rows):
    values = []
    for row in rows:
        h = F(row["height_arcsec"])
        d = F(row["distance_arcsec"])
        dec = F(row["declination_arcsec"])
        t = F(row["clock_seconds"])
        if not values:
            start, first_d, first_dec = t, d, dec
            previous, last_d, last_dec, last_h = t, d, dec, h
        dt = (t - previous) / 60
        values.append(
            dict(
                **row,
                minutes_since_first=(t - start) / 60,
                distance_change_arcsec=d - first_d,
                dec_change_arcsec=dec - first_dec,
                distance_step_per_min=(d - last_d) / dt if dt else "",
                dec_step_per_min=(dec - last_dec) / dt if dt else "",
                approximate_height_step_per_min=(h - last_h) / dt if dt else "",
            )
        )
        previous, last_d, last_dec, last_h = t, d, dec, h
    return values


def february(db):
    groups = defaultdict(list)
    for uid, day, event, subject, kind, value, label in db.execute("""
        SELECT a.id, max(json_extract(s.value_json,'$.day')),a.event_id,a.subject,
               a.quantity,a.value_exact,max(json_extract(s.value_json,'$.source_column_label'))
          FROM catalogue a JOIN quantity_contexts q ON q.id=a.id
          JOIN contexts s USING(context_id,scope_id)
         WHERE a.source_id='tycho-oo-12' AND a.printed_page IN (157,158,159)
           AND a.subject IN ('Arcturus','observing clock','Mercury','heart of Leo')
           AND a.quantity IN ('altitude','recorded_clock','declination')
         GROUP BY a.id
        HAVING max(json_extract(s.value_json,'$.year'))=1591
           AND max(json_extract(s.value_json,'$.day')) IN (18,19)
         ORDER BY a.id
    """):
        if event:
            groups[event].append((uid, day, subject, kind, int(value), label))
    return groups


def star_rows(groups):
    # On the 18th the unheaded column is a generic angle. Reuse the
    # reviewed pairing from the first study and group the 19th separately.
    data = [dict(day=18, **r) for r in read("arcturus-check")]
    for g in groups.values():
        if not any(d == 19 and s == "Arcturus" for _, d, s, *_ in g):
            continue
        (time,) = [v for _, _, _, k, v, _ in g if k == "recorded_clock"]
        (height,) = [v for _, _, _, k, v, _ in g if k == "altitude"]
        (first,) = [v for _, _, _, k, v, h in g if k == "declination" and h]
        second = next((v for _, _, _, k, v, h in g if k == "declination" and not h), "")
        data.append(
            dict(
                day=19,
                clock_seconds=time,
                height_arcsec=height,
                first_arcsec=first,
                next_column_arcsec=second,
                first_minus_next_arcsec=first - second if second else "",
                ids=" ".join(r[0] for r in g),
            )
        )
    return sorted(data, key=lambda r: (r["day"], int(r["height_arcsec"] or 0)))


def with_offset(data):
    # One relative shift between the columns, identical on both evenings.
    pairs = [r for r in data if r["height_arcsec"] and r["first_minus_next_arcsec"] != ""]
    values = [F(r["first_minus_next_arcsec"]) for r in pairs]
    shift = median(values)
    output = []
    for row in data:
        raw = row["first_minus_next_arcsec"]
        included = row in pairs
        others = [F(r["first_minus_next_arcsec"]) for r in pairs if r is not row]
        output.append(
            dict(
                **row,
                used_for_offset=included,
                pooled_median_arcsec=shift,
                after_offset_arcsec=F(raw) - shift if raw != "" else "",
                omitted_pair_median_arcsec=median(others) if included else "",
                held_out_difference_arcsec=F(raw) - median(others) if included else "",
            )
        )
    return output


def mercury(groups, stars):
    # Four italic minute fields on XII p. 157 are absent in the catalog
    # altitude quantities. Keep both readings. No inferred time at 3°40′.
    minutes = {21810: 36, 22020: 5, 22260: 35, 22490: 5}
    original = {r["id"]: int(r["altitude_arcsec"]) for r in read("mercury-heights")}
    results = []
    for group in groups.values():
        for uid, day, subject, kind, h, _ in group:
            if subject != "Mercury" or kind != "altitude":
                continue
            clock = next((v for _, _, _, k, v, _ in group if k == "recorded_clock"), "")
            if day == 18 and original[uid] != h:
                raise ValueError("Changed Mercury selection")
            printed = h + (60 * minutes.get(clock, 0) if day == 18 else 0)
            heights = {
                int(r["height_arcsec"]): r
                for r in stars
                if r["day"] == day and r["used_for_offset"]
            }
            lo = max((x for x in heights if x <= printed), default=None)
            hi = min((x for x in heights if x >= printed), default=None)
            row = dict(
                day=day,
                clock_seconds=clock,
                catalog_height_arcsec=h,
                edition_height_arcsec=printed,
                catalog_in_range=min(heights) <= h <= max(heights),
                edition_in_range=lo is not None and hi is not None,
                id=uid,
                clock_id=next((i for i, _, _, k, *_ in group if k == "recorded_clock"), ""),
            )
            for side, alt in [("lower", lo), ("upper", hi)]:
                star = heights.get(alt, {})
                other = star.get("clock_seconds")
                row[side + "_star_height_arcsec"] = alt
                row[side + "_star_minus_mercury_seconds"] = (
                    int(other) - clock if other and clock else ""
                )
            results.append(row)
    return sorted(results, key=lambda r: (r["day"], -r["edition_height_arcsec"]))


def opposition(p):
    planet = p["planet"]
    sense = {"Saturn": -1, "Jupiter": 1}[planet]
    motion = {"Saturn": 315, "Jupiter": 495}[planet]
    rate = int(p["relative_arcsec_day"])
    gap = int(p["gap_arcsec"])
    start = int(p["starting_arcsec_in_sign"])
    if rate - motion != 3548:
        raise ValueError("Unexpected simple solar motion")
    # A longitude in the opposite zodiacal sign has the same degrees within the sign.
    solar = 4 * 3600 + (59 * 60 + 20 if planet == "Saturn" else 27 * 60)
    inferred = start - sense * gap
    scenarios = [
        ("stated gap", gap),
        ("displayed positions with zero omitted seconds", sense * (start - solar)),
    ]
    if planet == "Jupiter":
        scenarios.append(("if latitude subtraction preceded timing", gap - 40))
    else:
        scenarios.extend(
            [
                ("if gap increased by inclination arc", gap + 125),
                ("if gap decreased by inclination arc", gap - 125),
            ]
        )
    rows = []
    for label, g in scenarios:
        days = F(sense * g, rate)
        crossing = start - days * motion
        rows.append(
            dict(
                planet=planet,
                page=p["page"],
                scenario=label,
                planet_start_arcsec=start,
                displayed_solar_arcsec=solar,
                solar_from_stated_gap_arcsec=inferred,
                planet_daily_arcsec=-motion,
                solar_daily_arcsec=rate - motion,
                gap_arcsec=g,
                crossing_seconds=round(float(days * DAY), 3),
                shift_from_stated_gap_seconds=round(float(F(sense * (g - gap) * DAY, rate)), 3),
                crossing_arcsec=round(float(crossing), 3),
                printed_seconds=sense * int(p["printed_elapsed_seconds"]),
                printed_place_arcsec=p["comparison_arcsec_in_sign"],
            )
        )
    return rows


def saturn_positions(db):
    catalog = {
        int(v): i
        for i, v in db.execute("""SELECT id,value_exact FROM catalogue
        WHERE source_id='tycho-oo-13' AND printed_page=29 AND subject='Saturn'
        AND quantity='ecliptic_longitude' AND role='reduction'""")
    }
    # Clock columns and final row transcribed as a separate worksheet trial.
    # The final cell remains unassigned in the catalog.
    result = []
    for day, h, m, angle, identifier in [
        (13, 12, 40, 16920, "6b8dffaaa13498f4236c"),
        (15, 12, 0, 16300, "1eabbe36099c66f7c9e2"),
        (17, 12, 45, 15675, "6a30d246b42927207ec1"),
        (22, 11, 0, 14290, "ebc8b10ec533cc8bb242"),
        (25, 11, 30, 13400, "2b722bfc4351dad71e68"),
    ]:
        uid = "assertion-v13-" + identifier
        if day != 25 and catalog[angle] != uid:
            raise ValueError("Changed longitude cell")
        days = day - 15 + F(h - 12, 24) + F(m, 1440)
        model = 16300 - 315 * days
        result.append(
            dict(
                day=day,
                hour=h,
                minute=m,
                interpretation="reduction" if day != 25 else "conditional",
                longitude_in_virgo_arcsec=angle,
                id=uid,
                elapsed_minutes=days * 1440,
                constant_motion_arcsec=model,
                worksheet_minus_model_arcsec=angle - model,
            )
        )
    return result


def panel(ax):
    ax.spines[:].set_visible(False)
    ax.set_facecolor("#f5f8fa")
    ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=6, labelcolor=INK)
    ax.grid(axis="y", color="#dae1e6", lw=0.75)


def header(fig, title, sub):
    fig.text(0.06, 0.926, title, fontsize=19, weight="bold", color=INK)
    fig.text(0.06, 0.862, sub, color=INK, fontsize=11)


def plot_scale(plt, rows):
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 5.4), gridspec_kw={"width_ratios": [1.1, 1]})
    fig.subplots_adjust(left=0.085, right=0.975, top=0.742, bottom=0.17, wspace=0.2)
    header(
        fig,
        "Augsburg  ·  Which way should the angle change?",
        "Subtract the table amount on p. 19. At short separations the examples on p. 20 instead call for addition.",
    )
    for ax in axes:
        panel(ax)
        ax.axvspan(0, 20, color="#f9ecca")
        ax.axhline(0, color=INK, lw=0.9)
        ax.scatter(
            [r["degrees"] for r in rows],
            [float(r["table_arcsec"]) / 60 for r in rows],
            color=BLUE,
            s=20,
        )
        for r in rows:
            if r["extra_ids"]:
                x, y = r["degrees"], float(r["extra_arcsec"]) / 60
                ax.scatter(x, y, c=ORANGE, marker="D", s=50)
                ax.vlines(x, float(r["table_arcsec"]) / 60, y, ls=":", color=ORANGE)
                if ax == axes[1]:
                    ax.annotate(
                        f"+{y:.0f}′",
                        (x, y),
                        xytext=(0, 9),
                        textcoords="offset points",
                        color=ORANGE,
                        ha="center",
                        weight="bold",
                    )
        ax.set_xlabel("Separation (degrees)", labelpad=8)
    axes[0].set(xlim=(0, 61), ylim=(-144, 15), ylabel="Signed change (arcminutes)")
    axes[1].set(xlim=(0, 23.5), ylim=(-57, 14), xticks=[0, 5, 10, 15, 20])
    axes[0].set_title("All 60 table arguments", loc="left", color=BLUE, weight="bold")
    axes[1].set_title("Short distances in detail", loc="left", color=ORANGE, weight="bold")
    axes[0].text(2, -130, "The note warns about\nseparations within 20°", color=INK)
    axes[1].text(1.5, -44, "No continuous rule\nlinks the additions.", color=INK)
    return fig


def plot_setting(plt, rows):
    fig, axes = plt.subplots(1, 3, figsize=(11.8, 4.7))
    fig.subplots_adjust(left=0.073, right=0.975, top=0.725, bottom=0.19, wspace=0.265)
    header(
        fig,
        "Saturn setting on November 11, 1586",
        "The separation from Aldebaran falls by 345″ in seven minutes. Declination increases by 30″ over the same interval.",
    )
    times = [float(r["minutes_since_first"]) for r in rows]
    labels = [
        f"{int(r['clock_seconds']) // 3600}h{int(r['clock_seconds']) % 3600 // 60:02d}m"
        for r in rows
    ]
    for ax, key, title, color, scale in zip(
        axes,
        ["height_arcsec", "declination_arcsec", "distance_arcsec"],
        ["Approximate height", "Declination", "Separation"],
        [GREEN, BLUE, ORANGE],
        [60, 1, 1],
        strict=True,
    ):
        panel(ax)
        y = [int(r[key]) / scale for r in rows]

        def mark(val, unit=scale):
            if unit == 60:
                return f"{val:g}′"
            deg, m = divmod(int(val), 3600)
            return f"{deg}°{m // 60:02d}′" + (f"{m % 60}″" if m % 60 else "")

        ax.set_title(title, loc="left", color=color, weight="bold")
        ax.set_xticks(times, labels)
        ax.set_yticks(y, [mark(v) for v in y], fontsize=9)
        ax.plot(times, y, color=color, marker="o", lw=1.8, ms=7)
        ax.margins(x=0.12, y=0.19)
    fig.text(
        0.5,
        0.037,
        "Morning clock   ·   Lines connect the three recorded settings.",
        ha="center",
        color=INK,
    )
    return fig


def plot_stars(plt, stars, mercury_rows):
    fig, axes = plt.subplots(2, 2, figsize=(11.45, 7.55), sharey=True)
    fig.subplots_adjust(left=0.087, right=0.974, top=0.775, bottom=0.164, hspace=0.29, wspace=0.08)
    header(
        fig,
        "Arcturus  ·  Can one offset reconcile the columns?",
        "Each point is the first declination minus its neighbor, in arcseconds. Mercury marks show heights on the same evening.",
    )
    for col, day in enumerate([18, 19]):
        rows = [r for r in stars if r["day"] == day and r["used_for_offset"]]
        heights = [int(r["height_arcsec"]) / 3600 for r in rows]
        targets = [r for r in mercury_rows if r["day"] == day]
        shift = float(rows[0]["pooled_median_arcsec"])
        for ax, key, label, color in [
            (axes[0, col], "first_minus_next_arcsec", "As entered", BLUE),
            (axes[1, col], "after_offset_arcsec", f"After subtracting {shift:.0f}″", GREEN),
        ]:
            panel(ax)
            ax.axvspan(min(heights), max(heights), color="#e3eeef")
            ax.axhline(0, c=INK, lw=0.8)
            ax.scatter(
                heights,
                [float(r[key]) for r in rows],
                color=color,
                s=48,
                edgecolors="white",
                zorder=3,
            )
            ax.scatter(
                [r["edition_height_arcsec"] / 3600 for r in targets],
                [-149] * len(targets),
                color=ORANGE,
                marker="|",
                s=95,
            )
            ax.set_xlim(0, 10 if day == 18 else 20)
            ax.set_ylim(-170, 190)
            ax.set_yticks([-100, -50, 0, 50, 100, 150])
            ax.set_title(label, loc="left", color=color, weight="bold", fontsize=11)
            if col == 0:
                ax.set_ylabel("Difference (arcseconds)")
        axes[1, col].set_xlabel("Altitude (degrees)")
        axes[0, col].set_title(f"February {day}, 1591", loc="right", color=INK, fontsize=11)
    fig.text(
        0.087,
        0.043,
        "Orange ticks show Mercury. Shading spans Arcturus pairs with recorded heights. The altitude scale differs by evening.",
        color=INK,
        fontsize=10,
    )
    return fig


def plot_oppositions(plt, data):
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 5.4))
    fig.subplots_adjust(left=0.085, right=0.975, top=0.715, bottom=0.18, wspace=0.2)
    header(
        fig,
        "Opposition  ·  Where the two motions meet",
        "The Sun is carried through 180° into the sign of the planet. Zero hours marks the worksheet position on the 15th.",
    )
    for ax, row, sign, month in zip(
        axes, data, ["Virgo", "Taurus"], ["February", "October"], strict=True
    ):
        panel(ax)
        start = row["planet_start_arcsec"]
        solar = row["solar_from_stated_gap_arcsec"]
        t = row["crossing_seconds"] / 3600
        bounds = [-14, 3] if t < 0 else [-6, 45]

        def longitude(a, v, h):
            return (a + h * v / 24) / 60

        for a, key, name, color in [
            (solar, "solar_daily_arcsec", "Point opposite the Sun", ORANGE),
            (start, "planet_daily_arcsec", row["planet"], BLUE),
        ]:
            ax.plot(
                bounds, [longitude(a, row[key], h) for h in bounds], color=color, label=name, lw=2.3
            )
            ax.scatter(0, a / 60, facecolor=color, s=44, zorder=4)
        ax.axvline(0, color=INK, linestyle=":", lw=1)
        ax.axvline(t, color=GREEN, linestyle="--", lw=1)
        ax.scatter(t, row["crossing_arcsec"] / 60, s=76, marker="D", color=GREEN, zorder=4)
        ax.set_xlim(*bounds)
        ax.set_xlabel(f"Hours from {month} 15, H. {12 if t < 0 else 11}")
        ax.set_ylabel(f"Arcminutes into {sign}")
        ax.set_title(row["planet"], loc="left", color=INK, weight="bold")
        ax.set_title(f"Crossing at {t:+.3f} h", loc="right", color=GREEN, fontsize=11)
        ax.legend(
            loc="upper left" if t < 0 else "lower right",
            facecolor="white",
            edgecolor="none",
            framealpha=0.95,
            fontsize=9,
        )
    fig.text(
        0.085,
        0.036,
        "Both use the stated gaps. For Jupiter the implied solar position differs by 38″ from a reading with zero omitted seconds.",
        color=INK,
        fontsize=10,
    )
    return fig


def generate(db):
    groups = february(db)
    stars = with_offset(star_rows(groups))
    return {
        "augsburg": scale(db),
        "saturn": setting(read("saturn-setting")),
        "arcturus": stars,
        "mercury": mercury(groups, stars),
        "oppositions": [r for p in read("outer-opposition-times") for r in opposition(p)],
        "february": saturn_positions(db),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("--output", type=Path, default=FIGURES)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        tables = generate(db)
    args.output.mkdir(exist_ok=True, parents=True)
    for name, rows in tables.items():
        write(args.output / f"worksheet-{name}.csv", rows)

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    for name, figure in [
        ("augsburg", plot_scale(plt, tables["augsburg"])),
        ("saturn", plot_setting(plt, tables["saturn"])),
        ("arcturus", plot_stars(plt, tables["arcturus"], tables["mercury"])),
        (
            "oppositions",
            plot_oppositions(
                plt, [r for r in tables["oppositions"] if r["scenario"] == "stated gap"]
            ),
        ),
    ]:
        figure.savefig(args.output / f"worksheet-{name}.png", dpi=160)
        plt.close(figure)


if __name__ == "__main__":
    main()
