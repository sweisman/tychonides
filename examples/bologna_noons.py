"""Apply Riccioli's Precepts 16 and 55 to the whole San Petronio series."""

import argparse
import calendar
import json
import sqlite3
from collections import defaultdict
from contextlib import closing
from datetime import date
from fractions import Fraction
from pathlib import Path

if __package__:
    from . import riccioli_almanacs as clock
    from . import san_petronio as original
else:
    import riccioli_almanacs as clock
    import san_petronio as original

FIGURES = original.OUTPUT.parent
TURN = 360 * 3600
MONTHS = [
    "Ianuarius",
    "Februar.",
    "Martius",
    "Aprilis",
    "Maius",
    "Iunius",
    "Iulius",
    "Auguſtus",
    "Septemb.",
    "Octob.",
    "Nouemb.",
    "Decemb.",
]
DATES = [
    "Ianu",
    "Febr",
    "Mart",
    "April",
    "Maij",
    "Iunij",
    "Iulij",
    "Aug",
    "Sept",
    "Oct",
    "Nou",
    "Dec",
]
MISSING = {"1656-01-02", "1656-12-21", "1658-06-21"}


def records(db, lo, hi):
    for row in db.execute(
        """SELECT a.id,a.event_id,a.printed_page,a.subject,a.quantity,a.role,a.expression,
                  a.value_exact,a.unit,
                  json_extract(q.original_json,'$.normalized.zodiac_longitude_degrees'),
                  json_extract(q.scientific_metadata_json,'$.source_columns[0]'),
                  (SELECT json_group_array(json(c.value_json)) FROM quantity_contexts qc
                   JOIN contexts c USING(context_id,scope_id) WHERE qc.id=a.id)
           FROM catalogue a JOIN quantities q USING(id)
           WHERE a.source_id=? AND a.printed_page BETWEEN ? AND ?""",
        (original.SOURCE, lo, hi),
    ):
        contexts = {c.get("record_type"): c for c in json.loads(row[-1]) if isinstance(c, dict)}
        yield row, contexts, contexts.get("source_table_row", {})


def observations(db):
    """Select by the chapter VIII group and the literal row label before predicting."""
    groups = defaultdict(dict)
    for row, ctx, label in records(db, 26, 29):
        uid, event, page, _, kind, role, _, _, _, angle, *_ = row
        if not event or "solar_gnomon_observations_and_reductions" not in ctx:
            continue
        g = groups[event]
        g["page"] = page
        name = label["native_date_or_qualification"]
        if name.startswith("16"):
            y, m, d = name.split()
            m = m.rstrip(".").replace("Ianuar", "Ianu")
            g["date"] = date(int(y), DATES.index(m) + 1, int(d)).isoformat()
        elif name and name != "Solis":
            g.setdefault("notes", set()).add(name)
        if kind == "source_scalar" and role == "recorded_reading":
            g.setdefault("limbs", set()).add(uid)
        if kind == "ecliptic_longitude":
            if role != "reduction" or "longitude" in g or angle is None:
                raise ValueError(f"Ambiguous longitude in {event}")
            g["longitude"] = Fraction(angle) * 3600
            g["id"] = uid
    result = {}
    for event, g in groups.items():
        day = g["date"]
        if day in result or len(g["limbs"]) != 2 or ("longitude" not in g) != (day in MISSING):
            raise ValueError(f"Unexpected gnomon selection for {day}")
        result[day] = dict(g, event=event)
    if len(result) != 51:
        raise ValueError("Expected 51 distinct noons")
    return result


def solar_tables(db):
    """Index tables 36 and 38 by their printed registers and row/column arguments."""
    table = {}
    for row, ctx, label in records(db, 44, 46):
        uid, _, page, subject, _, role, _, value, unit, _, col, _ = row
        if role != "historical_input" or unit != "arcsecond":
            continue
        arg = label.get("native_year_argument_as_printed") or label.get(
            "native_time_argument_as_printed"
        )
        if "source_anomaly_column" in ctx:
            c = ctx["source_anomaly_column"]
            key = (
                c["source_form"],
                c["anomaly_sign_count_downward"],
                int(label["native_left_argument_as_printed"]),
            )
        elif subject not in ("Sun apogee", "mean Sun"):
            continue
        elif "source_model_epoch_register" in ctx:
            if (
                arg != "B. 1600"
                or "Gregorian" not in ctx["source_model_epoch_register"]["native_argument_meaning"]
            ):
                continue
            key = ("epoch", subject)
        elif "source_common_and_bissextile_month_increment_table" in ctx:
            if subject == "Sun apogee":
                key = ("apogee per month",)
            else:
                key = ("month", MONTHS.index(arg) + 1, col == 6)
        elif "source_daily_mean_motion_increment_table" in ctx:
            key = ("day", int(arg))
        elif page == 45 and row[4] == "calculation_angle":
            key = ("hour", int(arg))
        elif arg and arg.split()[-1] in {str(n) for n in range(54, 61)}:
            key = ("year", int(arg.split()[-1]), subject)
        else:
            continue
        if key in table or value is None:
            raise ValueError(f"Ambiguous solar table entry {key} at {uid}")
        table[key] = (Fraction(value), uid)
    return table


def interpolate(x, first, last):
    return first + (last - first) * (x - int(x))


def equation(anomaly, form, get):
    """Fold the second semicircle, keeping each interval in its own sign column."""
    a = anomaly % TURN
    x = min(a, TURN - a) / 3600
    sign = min(5, int(x // 30))
    degree = x - 30 * sign
    n = min(29, int(degree))
    y0 = get(form, sign, n)
    y1 = get(form, sign, n + 1)
    return (-1 if a < TURN / 2 else 1) * (y0 + (degree - n) * (y1 - y0))


def equal_time(place, yr, almanacs):
    """Interpolate the two Table 13 almanacs first in angle, then in year."""
    x = (place % TURN) / 3600
    sign = int(x // 30)
    index = int(x % 30)

    def correction(year):
        return interpolate(x, almanacs[year, sign, index], almanacs[year, sign, index + 1])

    return clock.interpolate(correction(1504), correction(1736), yr)


def perpetual_time(place, anomaly, components):
    """Precept 16, Table 12, evaluated at the equated longitude and anomaly."""
    seconds = 0
    for index, angle in enumerate((place, anomaly)):
        x = angle % TURN / 3600
        first = int(x)
        a, b = (clock.equation(i, i, components)[index] for i in (first, first + 1))
        seconds += interpolate(x, a, b)
    return seconds


def predict(day, form, table, almanacs, components=None):
    ids = set()

    def get(*key):
        value, uid = table[key]
        ids.add(uid)
        return value

    years = day.year - 1601
    months = day.month - 1
    mean = get("epoch", "mean Sun") + get("year", years, "mean Sun") + get("day", day.day)
    if months:
        mean += get("month", months, calendar.isleap(day.year))
    apogee = (
        get("epoch", "Sun apogee")
        + get("year", years, "Sun apogee")
        + months * get("apogee per month")
    )
    # Solve for the clock correction without supplying the measured solar place.
    base_ids = ids.copy()
    seconds = 0
    for _ in range(8):
        ids.clear()
        mins, secs = divmod(abs(seconds), 60)
        increment = (get("hour", mins) / 60 if mins else 0) + (
            get("hour", secs) / 3600 if secs else 0
        )
        position = (mean + (-increment if seconds < 0 else increment)) % TURN
        delta = equation(position - apogee, form, get)
        place = (position + delta) % TURN
        updated = round(
            equal_time(place, day.year, almanacs)
            if components is None
            else perpetual_time(place, place - apogee, components)
        )
        if updated == seconds:
            return place, seconds, position, apogee, delta, " ".join(sorted(base_ids | ids))
        seconds = updated
    raise ValueError(f"Time equation did not converge for {day}")


def difference(a, b):
    return (a - b + TURN // 2) % TURN - TURN // 2


def study(db):
    selection = observations(db)
    controls = original.inputs(db)
    if len(controls) != 10 or not controls.keys() <= selection.keys():
        raise ValueError("Missing chapter XVI controls")
    table = solar_tables(db)
    components = clock.components(db)
    almanacs = {
        (r["year"], clock.SIGNS.index(r["zodiac_sign"]), r["degree"]): r["adopted_signed_seconds"]
        for r in clock.study(db)
    }
    results = []
    for iso, g in sorted(selection.items()):
        day = date.fromisoformat(iso)
        control = controls.get(iso)
        observed = g.get("longitude")
        if control and g["id"] != control["gnomon_longitude"]["quantity_id"]:
            raise ValueError(f"Wrong control on {iso}")
        group = "control" if control else "missing" if observed is None else "additional"
        for form in ("circular", "elliptical"):
            pred, seconds, mean, apogee, delta, ids = predict(day, form, table, almanacs)
            other, alt_time, *_ = predict(day, form, table, almanacs, components)

            def fmt(x):
                return round(float(x), 3)

            results.append(
                dict(
                    date=iso,
                    group=group,
                    form=form,
                    page=g["page"],
                    month_group="March/September" if day.month in (3, 9) else "other",
                    epoch_pair=iso in ("1655-09-22", "1655-09-23"),
                    qualifications=" / ".join(sorted(g.get("notes", ()))),
                    equal_minus_apparent_seconds=seconds,
                    mean_arcsec=fmt(mean),
                    apogee_arcsec=fmt(apogee),
                    equation_arcsec=fmt(delta),
                    prediction_arcsec=fmt(pred),
                    observed_arcsec="" if observed is None else str(observed),
                    prediction_minus_ch8_arcsec=""
                    if observed is None
                    else fmt(difference(pred, observed)),
                    table12_seconds=alt_time,
                    table12_minus_table13_arcsec=fmt(difference(other, pred)),
                    table12_minus_ch8_arcsec=""
                    if observed is None
                    else fmt(difference(other, observed)),
                    prediction_minus_printed_prediction_arcsec=fmt(
                        difference(pred, original.longitude(control["prediction"]))
                    )
                    if control
                    else "",
                    event_id=g["event"],
                    longitude_id=g.get("id", ""),
                    table_ids=ids,
                )
            )
    return results


def plot(rows, output):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(3, 1, figsize=(11, 9), height_ratios=[1, 1, 1.4])
    fig.subplots_adjust(top=0.86, bottom=0.11, left=0.10, right=0.96, hspace=0.72)
    fig.text(0.10, 0.952, "The Sun at noon in Bologna", size=19, weight="bold", color="#142f42")
    fig.text(
        0.10, 0.919, "Tabular minus observed longitude, in arcminutes. Shading marks ±1′.", size=11
    )
    controls = original.inputs()
    panels = [
        ("Riccioli\u2019s ten printed predictions", sorted(controls), 1.5),
        ("Other noons in March and September", [], 4),
        ("Other months  ·  wider scale", [], 32),
    ]
    pairs = defaultdict(dict)
    for row in rows:
        if row["group"] == "additional":
            panel = 1 if row["month_group"] == "March/September" else 2
            day = row["date"]
            if day not in pairs:
                panels[panel][1].append(day)
            pairs[day][row["form"]] = row["prediction_minus_ch8_arcsec"] / 60
    for i, (title, dates, limit) in enumerate(panels):
        ax = axes[i]
        ax.set_title(title, loc="left", fontsize=12, weight="bold", pad=9)
        ax.axhspan(-1, 1, color="#dcefea")
        ax.axhline(0, color="#749493", lw=0.7)
        ax.grid(axis="y", color="#8297a8", alpha=0.2)
        ax.spines[:].set_visible(False)
        ax.set_ylim(-limit, limit)
        for j, (color, marker, offset) in enumerate(
            [("#15507e", "o", -0.11), ("#ae4317", "D", 0.11)]
        ):
            if i == 0:
                label = ("Chapter VIII", "Chapter XVI")[j]
                column = ("prediction_minus_ch8_arcsec", "prediction_minus_summary_arcsec")[j]
                values = [float(original.reduce_day(d, controls[d])[column]) / 60 for d in dates]
            else:
                label = ("Circular", "Elliptical")[j]
                values = [pairs[d][label.lower()] for d in dates]
            ax.scatter(
                [x + offset for x in range(len(dates))],
                values,
                color=color,
                marker=marker,
                s=27 if i < 2 else 18,
                label=label,
                zorder=3,
            )
        ax.set_xticks(
            range(len(dates)),
            [date.fromisoformat(d).strftime("%d %b %y") for d in dates],
            rotation=65 if i == 2 else 0,
            ha="right" if i == 2 else "center",
            fontsize=8 if i == 2 else 9,
        )
        ax.tick_params(length=0, pad=5)
        ax.legend(loc="lower right", bbox_to_anchor=(1, 1.01), ncol=2, frameon=False, fontsize=9)
    fig.text(
        0.1,
        0.016,
        "Years 1655–1661. Dates shown in observing order, with equal spacing. Additional comparisons use chapter VIII.",
        fontsize=9,
    )
    fig.savefig(output, dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("--plot", type=Path)
    parser.add_argument("--output", type=Path, default=FIGURES / "bologna-noons.csv")
    args = parser.parse_args()
    with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        rows = study(db)
    original.write(rows, args.output)
    if args.plot:
        plot(rows, args.plot)
