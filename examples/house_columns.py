"""Follow the geometric columns of Origanus's house tables, keeping other uses distinct."""

import argparse
from contextlib import closing
import json
import csv
from pathlib import Path
from statistics import median

from collections import Counter, defaultdict
import sqlite3

SRC = "origanus-ephemerides-brandenburgicae"
SIGNS = [
    "Aries",
    "Taurus",
    "Gemini",
    "Cancer",
    "Leo",
    "Virgo",
    "Libra",
    "Scorpio",
    "Sagittarius",
    "Capricorn",
    "Aquarius",
    "Pisces",
]


def cells_by_page(db):
    pages = defaultdict(dict)
    variants = dict(
        db.execute(
            """SELECT json_extract(original_json,'$.variant_of_id'),expression FROM quantities WHERE source_id=? AND printed_page BETWEEN 299 AND 370 AND role='editorial_variant'""",
            (SRC,),
        )
    )
    for p, uid, kind, cell, sign, magnitude, updated_sign, updated_value in db.execute(
        """
        SELECT q.printed_page,q.id,i.quantity,q.expression,
               json_extract(i.normalized_json,'$.zodiac_sign'),i.value_exact,
               json_extract(n.normalized_json,'$.zodiac_sign'),n.value_exact
        FROM quantities q JOIN interpretations i ON i.quantity_id=q.id AND i.version=0
        LEFT JOIN interpretations n ON n.quantity_id=q.id AND n.version=1
        WHERE q.source_id=? AND q.printed_page BETWEEN 299 AND 370
          AND q.role='historical_input' AND i.subject='ecliptic point'
        ORDER BY q.id
    """,
        (SRC,),
    ):
        variant = variants.get(uid)
        key = (
            kind,
            " ".join(cell.split()),
            sign or "",
            updated_sign or sign or "",
            " ".join((variant or "").split()),
        )
        entry = pages[p].setdefault(key, [magnitude, updated_value or magnitude, []])
        if entry[:2] != [magnitude, updated_value or magnitude]:
            raise ValueError(f"Different values in group on page {p}")
        entry[2].append(uid)
    return pages


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "docs" / "figures"
GROUPS = (
    ("right sphere", "8", "16"),
    ("24", "30", "34"),
    ("37", "40", "43"),
    ("45", "48", "51"),
    ("single panel",),
    ("54", "57", "60"),
)
LABELS = ("11", "12", "Ascendant", "2", "3")


def scope(db):
    """Account for every point input outside the house-table openings."""
    groups = defaultdict(set)
    for uid, p, pdf, kind in db.execute(
        """
        SELECT q.id,q.printed_page,json_extract(q.scientific_metadata_json,'$.source_page_locator.source_pdf_page'),
               json_extract(c.value_json,'$.record_type')
          FROM quantities q JOIN interpretations i ON i.quantity_id=q.id AND i.version=0
          LEFT JOIN quantity_contexts b ON b.id=q.id LEFT JOIN contexts c USING(context_id,scope_id)
         WHERE q.source_id=? AND i.subject='ecliptic point' AND i.quantity='ecliptic_longitude'
           AND q.role='historical_input' AND (q.printed_page NOT BETWEEN 299 AND 370 OR q.printed_page IS NULL)
        """,
        (SRC,),
    ):
        key = uid, p, pdf
        groups[key].add(kind or "")
    out = defaultdict(int)
    for (_, p, pdf), types in groups.items():
        out[p, pdf, " / ".join(sorted(t for t in types if t))] += 1
    return [
        dict(printed_page=p, source_pdf_page=pdf, catalog_context=kind, entries=count)
        for (p, pdf, kind), count in sorted(
            out.items(), key=lambda item: (item[0][1] or 0, item[0][2])
        )
    ]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def pages(db):
    # Codes in the order file are 1-based ranks of distinct page keys.
    # Identical expressions with the same sign and variant share a group.
    data = cells_by_page(db)
    ordered = defaultdict(list)
    for order, clock in zip(
        read("house_columns_order.csv"), read("origanus-house-rows.csv"), strict=True
    ):
        p = int(order["page"])
        if p != int(clock["page"]) or int(order["row"]) != len(ordered[p]):
            raise ValueError(f"Check page order on {p}")
        ordered[p].append((clock, order["order"].split()))
    if set(data) != set(ordered):
        raise ValueError("Check opening boundaries")
    for p, rows in sorted(ordered.items()):
        ranks = sorted(data[p])
        remaining = Counter({key: len(item[2]) for key, item in data[p].items()})
        panel = 347 <= p <= 358
        if len(rows) != 31:
            raise ValueError(f"Missing rows on {p}")
        grid = []
        for i, (clock, tokens) in enumerate(rows):
            if len(tokens) != (11 if panel else 16):
                raise ValueError(f"Missing columns on {p}")
            values = []
            for j, tok in enumerate(tokens):
                diff = panel and j > 0 and j % 2 == 0
                if tok in {"-", "*"}:
                    reason = (
                        "composite sign"
                        if tok == "*"
                        else "blank"
                        if diff or (p, i, j) == (364, 16, 12)
                        else "sign marker"
                    )
                    values.append((None, None, reason))
                    continue
                key = ranks[int(tok) - 1]
                remaining[key] -= 1
                kind, _, sign, revised, _ = key
                old, new, _ = data[p][key]
                if (kind == "calculation_angle") != diff:
                    raise ValueError("Confused angular difference and longitude")
                if j == 0 and int(old) != 3600 * int(clock["degree"]):
                    raise ValueError("Tenth-house argument does not match clock")
                primary = angle(old, sign, diff)
                alternative = angle(new, revised, diff)
                reason = "unreadable" if old is None else "no sign" if primary is None else ""
                values.append((primary, alternative, reason))
            grid.append(
                (int(clock["degree"]), int(clock["time_s"]) if clock["time_s"] else None, values)
            )
        if any(remaining.values()):
            raise ValueError(f"Catalog multiplicities disagree on page {p}")
        yield p, grid


def angle(value, sign, diff):
    if value is None or (not sign and not diff):
        return None
    if int(value) % 60:
        raise ValueError("Unexpected fractional arcminute")
    return int(value) // 60 + (0 if diff else SIGNS.index(sign) * 1800)


def columns(p):
    for k, lat in enumerate(GROUPS[(p - 299) // 12]):
        for index, name in enumerate(LABELS):
            if 347 <= p <= 358:
                yield 2 * index + 1, lat, name, 1
            else:
                j = 5 * k + index + 1
                if p in (300, 312) and j == 7:
                    name = "22"
                yield j, lat, name, 1 if name == "Ascendant" else 60


def arc(a, b):
    if a is None or b is None:
        return None
    return (b - a + 10800) % 21600 - 10800


def nearest(n, d):
    return (2 * n + d) // (2 * d)


def lookup(seconds, step, elapsed):
    """The tenth-house increment, then the angular increment, in whole minutes."""
    m = nearest(60 * elapsed, seconds)
    return m, nearest(m * step, 60), nearest(elapsed * step, seconds)


def steps(p, grid):
    for j, lat, label, unit in columns(p):
        for i in range(30):
            degree, time, left = grid[i]
            end, other, right = grid[i + 1]
            a, alt_a, start = left[j]
            b, alt_b, stop = right[j]
            delta, alternate = arc(a, b), arc(alt_a, alt_b)
            printed, current, _ = right[j + 1] if 347 <= p <= 358 else (None, None, "")
            seconds = other - time if time is not None and other is not None else None
            ok = seconds is not None and seconds > 0 and end == degree + 1
            recovered = changed = None
            if ok and unit == 1 and delta is not None and delta > 0:
                recovered = changed = 0
                for minute in range(60):
                    elapsed = nearest(minute * seconds, 60)
                    _, estimated, direct = lookup(seconds, delta, elapsed)
                    recovered += nearest(estimated * 60, delta) == minute
                    changed += estimated != direct
            yield dict(
                page=p,
                lower_row=i,
                degree=degree,
                next_degree=end,
                latitude_label=lat,
                house=label,
                printed_step_arcmin=unit,
                lower_arcmin=a,
                upper_arcmin=b,
                lower_limit=start,
                upper_limit=stop,
                change_arcmin=delta,
                printed_difference_arcmin=printed,
                revised_change_arcmin=alternate,
                revised_difference_arcmin=current,
                elapsed_seconds=seconds,
                valid_time_step=ok,
                minutes_recovered_of_60=recovered,
                different_if_direct_of_60=changed,
            )


def summaries(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["latitude_label"], r["house"], r["printed_step_arcmin"]].append(r)
    for (lat, name, step), cases in groups.items():
        d = [r["change_arcmin"] for r in cases if r["change_arcmin"] is not None]
        rr = [
            r["minutes_recovered_of_60"] for r in cases if r["minutes_recovered_of_60"] is not None
        ]
        diffs = [
            r
            for r in cases
            if r["change_arcmin"] is not None and r["printed_difference_arcmin"] is not None
        ]
        yield dict(
            latitude_label=lat,
            house=name,
            printed_step_arcmin=step,
            adjacent=len(cases),
            comparable=len(d),
            unchanged=d.count(0),
            negative=sum(v < 0 for v in d),
            median_change_arcmin=median(d),
            tested=len(rr),
            all_60=rr.count(60),
            recovered=sum(rr),
            direct_disagreements=sum(r["different_if_direct_of_60"] or 0 for r in cases),
            compared_to_difference=len(diffs),
            equal_difference=sum(
                r["change_arcmin"] == r["printed_difference_arcmin"] for r in diffs
            ),
        )


def example(db, panels):
    values = {}
    for uid, v, context in db.execute(
        """
        SELECT q.id,i.value_exact,c.value_json FROM quantities q
          JOIN interpretations i ON i.quantity_id=q.id AND i.version=0
          JOIN quantity_contexts k ON k.id=q.id JOIN contexts c USING(context_id,scope_id)
         WHERE q.source_id=? AND q.printed_page=279 AND i.quantity='calculation_epoch'
        """,
        (SRC,),
    ):
        for label in json.loads(context).get("source_roles_by_quantity", []):
            if label["reference"]["id"] == uid:
                values[label["value"]] = int(v)
    a, b = panels[336][12:14]
    if (a[1], b[1]) != (values["lower table argument"], values["upper table argument"]):
        raise ValueError("Check worked example")
    initial = a[1] + nearest(42 * (b[1] - a[1]), 60)
    if initial != values["interpolated table argument"]:
        raise ValueError("Changed first interpolation")
    lower, upper = panels[345][4:6]
    orig = lower[2][13][0]
    step = arc(orig, upper[2][13][0])
    clocks = dict(
        db.execute(
            """SELECT substr(id,-20),CAST(value_exact AS INTEGER) FROM catalogue
        WHERE source_id=? AND printed_page=280 AND quantity='calculation_epoch'""",
            (SRC,),
        )
    )
    if lower[1] != clocks["8c9474198f9f22632f18"]:
        raise ValueError("Changed Aquarius argument")
    for name, clock in [
        ("printed total", clocks["3e6a3fa7f697e07092e4"]),
        ("sum of intervals", initial + clocks["8ee9b652803b1a940be5"]),
    ]:
        meridian, inc, direct = lookup(upper[1] - lower[1], step, clock - lower[1])
        yield dict(
            argument=name,
            initial_seconds=initial,
            total_seconds=clock,
            elapsed_seconds=clock - lower[1],
            interval_seconds=upper[1] - lower[1],
            aquarius_arcmin=lower[0] * 60 + meridian,
            ascendant_change_arcmin=step,
            gemini_arcmin=orig + inc - 3600,
            direct_gemini_arcmin=orig + direct - 3600,
        )


def proportions(panels):
    # Two additional worked examples. The second explicitly supplies
    # a sign for its starting value, absent from the table heading.
    for page, tab, deg, j, m, sign in [
        (285, 299, 3, 3, 19, 3),
        (285, 299, 3, 3, 16, 3),
        (286, 348, 8, 5, 36, 4),
    ]:
        if tab == 348:
            base = 22 * 60 + 17
            step = panels[tab][deg + 1][2][j + 1][0]
        else:
            base = panels[tab][deg][2][j][0]
            step = arc(base, panels[tab][deg + 1][2][j][0])
            base -= sign * 1800
        inc = nearest(m * step, 60)
        yield dict(
            text_page=page,
            table_page=tab,
            tenth_degree=deg,
            tenth_minute=m,
            sign=SIGNS[sign],
            base_arcmin=base,
            step_arcmin=step,
            increment_arcmin=inc,
            calculated_arcmin=base + inc,
            stated_arcmin=168 if page == 285 else 1361,
        )


def latitude_tests(panels):
    # Preceding and following latitude at the same printed tenth-house
    # argument. Each table's terminal row repeats the next sign's origin.
    for include in (False, True):
        values = defaultdict(dict)
        for p, grid in panels.items():
            for j, label, name, _ in columns(p):
                if name != "Ascendant" or (label == "single panel" and not include):
                    continue
                lat = (
                    3140
                    if label == "single panel"
                    else 0
                    if label == "right sphere"
                    else 60 * int(label)
                )
                for i, (degree, _, row) in enumerate(grid[:30]):
                    theta = 1800 * ((p - 299) % 12) + 60 * i
                    if row[0][0] == theta and degree == i:
                        values[lat][theta] = (p, *row[j][:2])
        levels = sorted(values)
        for idx, lat in enumerate(levels[1:-1], 1):
            lo, hi = levels[idx - 1], levels[idx + 1]
            if include and 3140 not in (lo, lat, hi):
                continue
            for meridian in range(0, 21600, 60):
                entries = [values[k].get(meridian, (None, None, None)) for k in (lo, lat, hi)]
                result = dict(
                    with_single_panel=include,
                    latitude_arcmin=lat,
                    lower_latitude_arcmin=lo,
                    upper_latitude_arcmin=hi,
                    longitude_degrees=meridian // 60,
                    lower_page=entries[0][0],
                    omitted_page=entries[1][0],
                    upper_page=entries[2][0],
                )
                for k, key in ((1, "printed"), (2, "revised")):
                    a, x, b = (r[k] for r in entries)
                    gap = arc(a, b)
                    estimate = (
                        None if gap is None else (a + nearest((lat - lo) * gap, hi - lo)) % 21600
                    )
                    result[key + "_predicted_arcmin"] = estimate
                    result[key + "_central_arcmin"] = x
                    result[key + "_minus_prediction_arcmin"] = arc(estimate, x)
                yield result


def study(db):
    panels = dict(pages(db))
    other = scope(db)
    body = [r for p, g in panels.items() for r in steps(p, g)]
    return dict(
        latitude=list(latitude_tests(panels)),
        steps=body,
        summary=list(summaries(body)),
        example=list(example(db, panels)),
        proportions=list(proportions(panels)),
        other=other,
    )


def plot(tables, path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    names = [lat for group in GROUPS for lat in group]
    values = np.full((len(names), 360), np.nan)
    for r in tables["steps"]:
        v = r["minutes_recovered_of_60"]
        if r["house"] == "Ascendant" and v is not None:
            x = 30 * ((r["page"] - 299) % 12) + r["lower_row"]
            values[names.index(r["latitude_label"]), x] = v
    fig, axes = plt.subplots(2, 1, figsize=(12, 8.8), height_ratios=[1.5, 1])
    fig.subplots_adjust(top=0.837, bottom=0.095, left=0.13, right=0.944, hspace=0.47)
    ink = "#173344"
    fig.text(
        0.053,
        0.928,
        "Which longitudes survive a second lookup?",
        color=ink,
        weight="bold",
        fontsize=20,
    )
    fig.text(
        0.053,
        0.88,
        "Start with 60 possible minutes in each tenth-house degree. Round the ascendant to minutes, then reverse the proportion.",
        color=ink,
        fontsize=11,
    )
    top, bottom = axes
    top.set_facecolor("#ecdbd3")
    im = top.imshow(values, aspect="auto", vmin=0, vmax=60, cmap="viridis", interpolation="nearest")
    top.set_yticks(
        range(len(names)),
        [
            "Right sphere"
            if n == "right sphere"
            else "Single panel"
            if n == "single panel"
            else n + "°"
            for n in names
        ],
        fontsize=9,
    )
    top.set_xticks([30 * i + 14.5 for i in range(12)], SIGNS, fontsize=9)
    for i in range(1, 12):
        top.axvline(i * 30 - 0.5, color="white", lw=0.65, alpha=0.75)
    bar = fig.colorbar(
        im, cax=fig.add_axes([0.953, 0.492, 0.011, 0.302]), ticks=[0, 15, 30, 45, 60]
    )
    bar.outline.set_visible(False)
    bar.ax.tick_params(length=0, labelcolor=ink)
    top.set_title(
        "Minutes recovered in each step   ·   Pale cells lack a usable step",
        loc="left",
        fontsize=11,
        color=ink,
    )
    checks = defaultdict(list)
    for r in tables["latitude"]:
        value = r["printed_minus_prediction_arcmin"]
        if value is not None and not r["with_single_panel"]:
            checks[r["latitude_arcmin"] // 60].append(abs(value))
    bottom.set_facecolor("#f5f8f9")
    bottom.set_title(
        "Omit one latitude and estimate its ascendant from its two neighbors",
        loc="left",
        fontsize=12,
        color=ink,
        weight="bold",
    )
    bottom.set_xticks(list(checks), [f"{n}°" for n in checks])
    bottom.bar(list(checks), [median(v) for v in checks.values()], color="#22618a", width=1.5)
    bottom.set(
        xlabel="Latitude withheld", ylabel="Median absolute\ndifference (arcminutes)", ylim=(0, 10)
    )
    bottom.set_axisbelow(True)
    bottom.grid(axis="y", color="#d6e1e5")
    for ax in axes:
        ax.tick_params(length=0, pad=5, labelcolor=ink)
        ax.spines[:].set_visible(False)
    fig.savefig(path, dpi=162)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        tables = study(db)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        with (args.output / f"house-columns-{name}.csv").open(
            "w", newline="", encoding="utf-8"
        ) as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    plot(tables, args.output / "house-columns-lookup.png")


if __name__ == "__main__":
    main()
