"""Dated comparisons of Hevelius, Grimaldi and a geocentric model for two lunar marks."""

import argparse
import calendar
import csv
import json
import math
import sqlite3
from collections import defaultdict
from contextlib import closing
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path
import itertools

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parent / "docs/figures"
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
# IAU / USGS gazetteer centers in degrees, east positive.
FEATURES = {"Crisium": (59.10, 16.18), "Grimaldus": (-68.36, -5.38)}
EARTH_KM = 6378.137
SPAN = 10


def read(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(out, name, rows):
    with (out / f"withdrawal-{name}.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def monthly(db):
    rows = {}
    for uid, value, context in db.execute("""
        SELECT a.id,a.value_exact,(
          SELECT json_group_array(json(c.value_json))
          FROM quantity_contexts b JOIN contexts c USING(context_id,scope_id) WHERE b.id=a.id)
        FROM catalogue a WHERE a.source_id='riccioli-astronomia-reformata'
        AND a.printed_page BETWEEN 173 AND 176 AND a.quantity='ecliptic_longitude'
        AND a.subject='maximum libration of Palus Maeotis'"""):
        facts = json.loads(context)
        arg = next(c for c in facts if c.get("record_type") == "source_calculation_argument")
        y, m = arg["year"], list(calendar.month_name).index(arg["month_name"])
        if (y, m) in rows:
            raise ValueError("duplicate monthly argument")
        rows[y, m] = (
            uid,
            value,
            next((c.get("zodiac_sign") for c in facts if "zodiac_sign" in c), None),
        )
    if len(rows) != 1212:
        raise ValueError("review the lunar argument table")
    # Only interpret the months needed for the dated trials, including boundary months.
    return {
        (y, m): (uid, 30 * SIGNS.index(sign) + float(Fraction(v)) / 3600)
        for (y, m), (uid, v, sign) in rows.items()
        if 1651 <= y <= 1656
    }


def month_segment(day, table):
    start = day.replace(day=1)
    end = (start + timedelta(days=32)).replace(day=1)
    _, x = table[start.year, start.month]
    _, y = table[end.year, end.month]
    return x, ((y - x + 180) % 360 - 180) / (end - start).days


def dates(r):
    first, *other = r["forecast"].split("-")
    start = date(int(r["year"]), int(r["month"]), int(first))
    width = (int(other[0]) - int(first) + 1) if other else 1
    report = r["report"]
    if report == "?":
        return start, width, None, None
    if report == "supports":
        return start, width, 0, width
    if report == "later":
        return start, width, width, None
    if report == ">Aug1":
        return start, width, (date(start.year, 8, 2) - start).days, None
    offset = int(report.lstrip(">=~")) - start.day
    if report.startswith(">="):
        return start, width, offset, None
    if report.startswith(">"):
        return start, width, offset + 1, None
    return start, width, offset, offset + 1


def miss(t, lo, hi):
    """Distance in days outside the report interval, blank without a comparison."""
    if lo is None:
        return ""
    return round(max(0, lo - t, (t - hi) if hi is not None else 0), 4)


def colatitude(lon, lat, feature="Crisium"):
    a, b = FEATURES[feature]
    phi, theta, dl = map(math.radians, [b, lat, a - lon])
    return math.acos(
        math.sin(phi) * math.sin(theta) + math.cos(phi) * math.cos(theta) * math.cos(dl)
    )


def gap(angle, semidiameter):
    """Angular gap in radians, with finite perspective. Both inputs are radians."""
    u = math.sin(semidiameter)
    return semidiameter - math.atan2(u * math.sin(angle), 1 - u * math.cos(angle))


def grid(start, table):
    import astronomy as astro

    base = astro.Time.Make(start.year, start.month, start.day, 0, 0, 0)
    samples = []
    for hour in range(-SPAN * 24, SPAN * 24 + 1):
        t = hour / 24
        current = start + timedelta(days=math.floor(t))
        value = astro.Libration(base.AddDays(t))
        x, rate = month_segment(current, table)
        place = x + rate * (current.day - 1 + t - math.floor(t))
        rho = colatitude(value.elon, value.elat)
        other = colatitude(value.elon, value.elat, "Grimaldus")
        sem = math.radians(value.diam_deg) / 2
        par = math.asin(EARTH_KM / value.dist_km)
        samples.append(
            dict(
                day=t,
                longitude=value.elon,
                latitude=value.elat,
                distance_km=value.dist_km,
                lunar_longitude=value.mlon,
                argument=place,
                departure=(value.mlon - place + 180) % 360 - 180,
                center_angle=rho,
                parallax=par,
                fixed_percent=100 * (1 - math.sin(colatitude(value.elon, 0))),
                orthographic_percent=100 * (1 - math.sin(rho)),
                disk_percent=100 * gap(rho, sem) / sem,
                angle_arcsec=3600 * math.degrees(gap(rho, sem)),
                proxy_percent=100 * gap(other, sem) / sem,
            )
        )
    return samples


def calculate(r, table, register):
    start, width, lo, hi = dates(r)
    if table[start.year, start.month][0] != r["month_argument_id"]:
        raise ValueError("check argument link")
    samples = grid(start, table)
    # Interpolate the Moon's passage across the moving monthly longitude.
    crossings = []
    for a, b in itertools.pairwise(samples):
        if a["departure"] <= 0 < b["departure"]:
            crossings.append(a["day"] - a["departure"] / (24 * (b["departure"] - a["departure"])))
    if len(crossings) != 1:
        raise ValueError(f"check crossings near {start}: {crossings}")
    maxima = {}
    for key in (
        "fixed_percent",
        "orthographic_percent",
        "disk_percent",
        "angle_arcsec",
        "proxy_percent",
    ):
        peak = max(samples, key=lambda s: s[key] * (-1 if key == "proxy_percent" else 1))
        if abs(peak["day"]) == SPAN:
            raise ValueError("peak reaches window boundary")
        maxima[key] = peak["day"]
    # Each observing direction can vary within a cone. The most unfavorable
    # central angle in the best guaranteed sample bounds every possible peak.
    worst = min(s["center_angle"] + s["parallax"] for s in samples)
    eligible = [s["day"] for s in samples if s["center_angle"] - s["parallax"] <= worst]
    primary = maxima["disk_percent"]
    result = dict(
        start=start.isoformat(),
        forecast_days=width,
        forecast_time=r["forecast_time"],
        assessment=r["assessment"],
        report=r["report"],
        earliest=lo,
        upper_edge=hi,
        evidence=r["stated_indicator"],
        month_argument_id=r["month_argument_id"],
        month_longitude=round(table[start.year, start.month][1], 5),
        crossing_day=round(crossings[0], 5),
        longitude_day=round(maxima["fixed_percent"], 5),
        latitude_day=round(maxima["orthographic_percent"], 5),
        relative_day=round(primary, 5),
        angular_day=round(maxima["angle_arcsec"], 5),
        proxy_day=round(maxima["proxy_percent"], 5),
        site_lower_day=round(min(eligible), 5),
        site_upper_day=round(max(eligible), 5),
        relative_miss=miss(primary, lo, hi),
        angular_miss=miss(maxima["angle_arcsec"], lo, hi),
        relative_miss_noon=miss(primary - 0.5, lo, hi),
        relative_miss_day_before=miss(primary + 0.5, lo, hi),
        closest_site_miss=min(miss(t, lo, hi) for t in eligible) if lo is not None else "",
        center_swing_deg=round(
            math.degrees(
                max(s["center_angle"] for s in samples) - min(s["center_angle"] for s in samples)
            ),
            4,
        ),
        parallax_swing_bound_deg=round(2 * math.degrees(max(s["parallax"] for s in samples)), 4),
        max_relative_percent=round(max(s["disk_percent"] for s in samples), 4),
        max_angular_arcsec=round(max(s["angle_arcsec"] for s in samples), 3),
    )
    directions = []
    for offset in range(-5, 6):
        day = (start + timedelta(days=offset)).isoformat()
        for obs in register.get(day, []):
            name = "disk_percent" if obs["feature"] == "Crisium" else "proxy_percent"
            i = (offset + SPAN) * 24
            changes = [samples[i + 24 + j][name] - samples[i + j][name] for j in (-12, 0, 12)]
            sense = obs["change"]
            sign = {"increasing": 1, "decreasing": -1}.get(sense)
            directions.append(
                dict(
                    start=start.isoformat(),
                    **obs,
                    offset=offset,
                    change_percent=round(changes[1], 5),
                    prior_noon_change=round(changes[0], 5),
                    next_noon_change=round(changes[2], 5),
                    same_direction=(sign * changes[1] > 0) if sign else "",
                    same_all_origins=all(sign * d > 0 for d in changes) if sign else "",
                )
            )
    return result, directions, samples


def results(db):
    table = monthly(db)
    register = defaultdict(list)
    for report in read(HERE / "lunar_withdrawal_reports.csv"):
        register[report["date"]].append(report)
    windows = []
    directions = []
    sampled = []
    for r in read(FIGURES / "sky-limits.csv"):
        result, reports, samples = calculate(r, table, register)
        windows.append(result)
        directions.extend(reports)
        for i, s in enumerate(samples):
            if i % 3 == 0:
                sampled.append(
                    dict(start=result["start"], **{k: round(v, 7) for k, v in s.items()})
                )
    if len(windows) != 38 or len(directions) != 148:
        raise ValueError("Check the dated comparisons and the chapter XIV register")
    return windows, directions, sampled


def plot(rows, out):
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9.2, 12), layout="constrained")
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="x", alpha=0.22)
    ax.tick_params(length=0)
    ax.set(
        xlim=(-4.45, 6),
        ylim=(37.75, -2.15),
        xticks=range(-4, 7),
        xlabel="Days from the beginning of the forecast date",
    )
    ax.set_yticks(range(len(rows)), [r["start"] for r in rows])
    for i, r in enumerate(rows):
        if i % 2 == 0:
            ax.axhspan(i - 0.5, i + 0.5, color="#f4f6f7", zorder=-1)
        ax.hlines(
            i, 0, int(r["forecast_days"]), lw=12, color="#c2d3de", label="Forecast" if not i else ""
        )
        lo, hi = r["earliest"], r["upper_edge"]
        if lo not in (None, ""):
            right = float(hi) if hi else 5.45
            ax.hlines(i, float(lo), right, color="#b78020", lw=3, label="Report" if not i else "")
            if not hi:
                ax.plot(right, i, ">", color="#b78020", ms=6)
        for key, label, marker, color in [
            ("longitude_day", "Longitude only", "s", "#994127"),
            ("relative_day", "Relative gap", "o", "#005968"),
            ("angular_day", "Angular gap", "x", "#512899"),
        ]:
            ax.plot(float(r[key]), i, marker, ms=6, color=color, label=label if not i else "")
    ax.legend(
        ncol=5, frameon=False, loc="upper center", columnspacing=1, handletextpad=0.35, fontsize=9
    )
    ax.set_title(
        "When Mare Crisium appears farthest from the limb",
        loc="left",
        fontweight="bold",
        fontsize=16,
        color="#17334a",
    )
    fig.savefig(out / "withdrawal-comparison.png", dpi=125)
    plt.close(fig)


def publish(out, windows, directions, sampled):
    out.mkdir(exist_ok=True, parents=True)
    for name, data in zip(
        ["dates", "reports", "samples"], [windows, directions, sampled], strict=True
    ):
        write(out, name, data)
    keys = [
        "disk_percent",
        "fixed_percent",
        "angle_arcsec",
        "proxy_percent",
        "parallax",
        "center_angle",
        "longitude",
        "latitude",
        "distance_km",
    ]
    grouped = defaultdict(list)
    for row in sampled:
        grouped[row["start"]].append([row[k] for k in keys])
    payload = json.dumps([windows, directions, grouped], separators=(",", ":")).replace(
        "<", "\\u003c"
    )
    template = (HERE / "lunar_withdrawal_view.html").read_text(encoding="utf-8")
    (out / "withdrawal-curves.html").write_text(
        template.replace("/*DATA*/", payload), encoding="utf-8"
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("catalog", type=Path)
    cli.add_argument("--output", type=Path, default=FIGURES)
    cli.add_argument("--plot", action="store_true")
    args = cli.parse_args()
    with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        data = results(db)
    publish(args.output, *data)
    if args.plot:
        plot(data[0], args.output)
