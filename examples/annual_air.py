"""Calendar-only seasonal test of the 1859 optical registers.

Measure repeated-pair differences before adding refraction. No orbital state,
stellar ephemeris or reduction to a catalog epoch is used to generate a signal.
"""

import argparse
from collections import Counter, defaultdict
from contextlib import closing
from datetime import date
from pathlib import Path
import sqlite3

import numpy as np

import aberration_1859 as obs
import refraction_parallax as ref


EQUINOX = date(1859, 3, 21)
LATITUDE = {"G": 90 - obs.COLAT / 3600, "P": 48 + 50 / 60 + 11.8 / 3600}
RULES = ("Tycho", "readings", "Flamsteed", "Bennett")


def extract(events):
    """Use only directions rounded from early readings and the observation dates."""
    seen = defaultdict(list)
    rows = []
    for event in events:
        if "locator" not in event or event.get("mixed"):
            continue
        original = event["name"]
        c = obs.channel(event)
        star = obs.PARIS_NAMES.get(original, original) if c[0] == "P" else original
        if star not in obs.NAMES and not obs.PLAIN.fullmatch(original):
            continue
        f = obs.FIELDS[event["source"], event["register"]]
        v = obs.values(event)
        if f not in v:
            continue
        q = v[f]
        if c.endswith("T"):
            rough = q / 240
            reading = q * 15
            correction = 0
        elif c == "GC":
            rough = LATITUDE["G"] - q / 3600
            reading = q
            correction = v["geocentric_npd"] - obs.COLAT - q if "geocentric_npd" in v else None
        else:
            rough = 90 - (56 + 9 / 60 - q / 3600) % 360
            reading = -q
            correction = v.get("refraction")
        seen[c, star].append(rough)
        rows.append(
            dict(
                channel=c,
                star=star,
                day=event["day"],
                id=event["ids"][f],
                page=event["page"],
                observer=event["observer"],
                position=event["position"],
                raw=reading,
                period=correction,
                event=event["event"],
            )
        )
    counts = Counter((r["channel"], r["star"], r["day"]) for r in rows)
    directions = {k: round(float(np.median(values)), 1) for k, values in seen.items()}
    dated = defaultdict(list)
    accepted = []
    for r in rows:
        c, star, day = r["channel"], r["star"], r["day"]
        ra = directions.get((c[0] + "T", star))
        dec = directions.get((c[0] + "C", star))
        if (
            not r["observer"]
            or counts[c, star, day] != 1
            or ra is None
            or dec is None
            or not -20 <= dec <= 65
        ):
            continue
        t = (date.fromisoformat(day) - EQUINOX).days / 365.25
        dated[c, star].append(t)
        accepted.append(dict(**r, t=t, ra=ra, dec=dec))
    wide = {
        k
        for k, vals in dated.items()
        if any(0.25 <= abs(a - b) <= 0.75 for a in vals for b in vals)
    }
    return [r for r in accepted if (r["channel"], r["star"]) in wide]


def geometry(ra, dec, t, latitude, timing):
    """Return unreduced coordinate responses. Timing in angle before cos(dec)."""
    a, d, z, e = np.radians([ra, dec, latitude - dec, 23.45])
    s, c = np.sin(2 * np.pi * t), np.cos(2 * np.pi * t)
    if timing:
        # East tangent / cos(dec). Rotation about the pole is a shared clock zero.
        x, y, b = -np.sin(a) / np.cos(d), np.cos(a) / np.cos(d), 0
        rx, ry = -np.tan(d) * np.cos(a), -np.tan(d) * np.sin(a)
        # First-order level and collimation terms, not vertical refraction.
        k, l = np.tan(d), 1 / np.cos(d)
    else:
        x, y, b = np.sin(d) * np.cos(a), np.sin(d) * np.sin(a), -np.cos(d)
        rx, ry = -np.sin(a), np.cos(a)
        k, l = np.tan(z), np.tan(z) ** 3
    q = -y * np.cos(e) - b * np.sin(e)
    return dict(
        signal=x * s + q * c,
        quadrature=x * c - q * s,
        rx=rx * t,
        ry=ry * t,
        rx2=rx * t * t,
        ry2=ry * t * t,
        air_s=k * s,
        air_c=k * c,
        curve_s=l * s,
        curve_c=l * c,
        tilt_xs=rx * s,
        tilt_xc=rx * c,
        tilt_ys=ry * s,
        tilt_yc=ry * c,
    )


TREND = ("rx", "ry", "rx2", "ry2")
SEASON = ("air_s", "air_c", "curve_s", "curve_c")
TILT = ("tilt_xs", "tilt_xc", "tilt_ys", "tilt_yc")


def contrasts(rows):
    """Remove two independent session zeroes and both stellar intercepts."""
    channel = rows[0]["channel"]
    timing = channel.endswith("T")
    lat = LATITUDE[channel[0]]
    laws = ref.models()
    for r in rows:
        r.update(geometry(r["ra"], r["dec"], r["t"], lat, timing))
        z = lat - r["dec"]
        r["z"] = z
        if not timing:
            # Evaluate fixed tables at measured height, before adding refraction.
            measured = (
                r["raw"]
                if channel == "GC"
                else obs.wrap(r["raw"] + (56 + 9 / 60) * 3600, 360 * 3600) - (90 - lat) * 3600
            ) / 3600
            h = 90 - abs(measured)
            for rule in RULES:
                r[rule] = np.sign(measured) * laws[rule][0](h) if 0 < h <= 90 else None
    ids = obs.repeats(rows)
    i, j, k, l = ids.T

    def delta(key):
        a = np.array([r[key] for r in rows], dtype=float)
        return (a[i] - a[j]) - (a[k] - a[l])

    y = delta("raw")
    if timing:
        y = obs.wrap(y, 900)
    design = {key: delta(key) for key in ("signal", "quadrature", *TREND, *SEASON, *TILT)}
    design.update(raw=y, period=delta("period"))
    if not timing:
        design.update({rule: delta(rule) for rule in RULES})
    design["close"] = np.array(
        [abs(rows[a]["dec"] - rows[b]["dec"]) <= 5 for a, b in zip(i, j, strict=True)]
    )
    # Rough upper transit hours from local noon. Used only for a schedule sensitivity test.
    for r in rows:
        phase = 2 * np.pi * r["t"]
        noon = np.degrees(np.arctan2(np.sin(phase) * np.cos(np.radians(23.45)), np.cos(phase)))
        r["hour"] = (r["ra"] - noon) % 360 / 15.041
    hour = np.array([r["hour"] for r in rows])
    design["short"] = np.maximum(abs(hour[i] - hour[j]), abs(hour[k] - hour[l])) <= 6
    halves = np.array([int(r["day"][-2:]) <= 15 for r in rows])
    design["fold"] = np.where(halves[i] == halves[k], halves[i].astype(int), -1)
    return ids, design


def robust(x, y, cut=5):
    """Huber IRLS. Refuse singular designs. No restriction on amplitude or phase."""
    if np.linalg.matrix_rank(x) < x.shape[1]:
        raise ValueError("Singular design")
    coef = np.linalg.lstsq(x, y, rcond=None)[0]
    for _ in range(600):
        root = 1 / np.sqrt(np.maximum(1, np.abs(y - x @ coef) / cut))
        new = np.linalg.lstsq(x * root[:, None], y * root, rcond=None)[0]
        if np.max(np.abs(x @ (new - coef))) < 1e-7:
            return new
        coef = new
    raise ValueError("No convergence")


def fit(d, names, target, train, test):
    x = np.column_stack([d[k] for k in names])
    co = robust(x[train], target[train])
    residual = target[test] - x[test] @ co
    return dict(zip(names, co, strict=True)), residual


def cases():
    for name, terms in (
        ("trend", ()),
        ("linear", SEASON[:2]),
        ("flexible", SEASON),
        ("sky", ("signal",)),
        ("joint", (*SEASON, "signal")),
        ("phase", (*SEASON, "signal", "quadrature")),
        ("tilt", SEASON + TILT + ("signal",)),
    ):
        yield name, TREND + terms


def analyze(rows):
    c = rows[0]["channel"]
    circle = c.endswith("C")
    ids, d = contrasts(rows)
    all_rows = np.ones(len(ids), bool)
    fits = []

    def trial(model, terms, y, train, test, treatment="raw", held="none"):
        co, e = fit(d, terms, y, train, test)
        rec = dict(
            channel=c,
            model=model,
            treatment=treatment,
            held=held,
            train=int(train.sum()),
            test=int(test.sum()),
            median_abs=float(np.median(abs(e))),
            rms=float(np.sqrt(np.mean(e**2))),
        )
        for k in ("signal", "quadrature", *TREND, *SEASON, *TILT):
            rec[k] = co.get(k)
        if "air_s" in co:
            rec["seasonal_amplitude"] = float(np.hypot(co["air_s"], co["air_c"]))
        if "quadrature" in co:
            rec["phase_days"] = float(
                np.arctan2(co["quadrature"], co["signal"]) * 365.25 / (2 * np.pi)
            )
        fits.append(rec)
        return co

    y = d["raw"]
    for model, terms in cases():
        trial(model, terms, y, all_rows, all_rows)
        for hold in (0, 1):
            trial(
                model,
                terms,
                y,
                d["fold"] == 1 - hold,
                d["fold"] == hold,
                held=("second", "first")[hold],
            )
    # Repeat a matched treatment panel. An angle and both of its dates must survive together.
    if circle:
        common = np.logical_and.reduce([np.isfinite(d[k]) for k in ("period", *RULES)])
        for rule in ("none", "period", *RULES):
            corrected = y if rule == "none" else y + d[rule]
            trial("sky", (*TREND, "signal"), corrected, common, common, rule)
        trial("linear", TREND + SEASON[:2], -d["period"], common, common, "period lift only")
    terms = TREND + SEASON + ("signal",)
    trial("joint", terms, y, d["close"], d["close"], "within 5 degrees")
    trial("joint", terms, y, d["short"], d["short"], "within six hours")
    for limit in (2, 10):
        co = robust(np.column_stack([d[k] for k in terms]), y, cut=limit)
        fits.append(
            dict(
                channel=c,
                model="joint",
                treatment=f"Huber {limit}",
                held="none",
                train=len(y),
                test=len(y),
                signal=co[-1],
            )
        )
    used = set(ids.flatten())
    counts = dict(
        channel=c,
        rows=len(rows),
        used=len(used),
        stars=len({rows[k]["star"] for k in used}),
        pairs=len(ids),
        dates=len({rows[k]["day"] for k in used}),
        min_height=90 - max(abs(rows[k]["z"]) for k in used),
        fixed_pairs=len({(rows[i]["star"], rows[j]["star"]) for i, j, _, _ in ids}),
    )
    example = []
    if not circle:
        return counts, fits, example
    for interval in ("all", "short"):
        # Set aside both dates, then predict the selected comparison independently.
        allowed = d["close"] if interval == "all" else d["close"] & d["short"]
        j = int(np.argmax(np.where(allowed, abs(d["signal"]), -1)))
        dates = {rows[k]["day"] for k in ids[j]}
        train = np.array([all(rows[k]["day"] not in dates for k in g) for g in ids])
        select = np.arange(len(y)) == j
        predictions = {}
        for model, terms in cases():
            if model not in ("flexible", "joint"):
                continue
            co, e = fit(d, terms, y, train, select)
            predictions[model] = y[j] - e[0]
            if model == "joint":
                for key, columns in (("trend", TREND), ("season", SEASON), ("sky", ("signal",))):
                    predictions[key] = sum(co[k] * d[k][j] for k in columns)
        for k in ids[j]:
            r = rows[k]
            example.append(
                {
                    key: r[key]
                    for key in (
                        "channel",
                        "observer",
                        "position",
                        "hour",
                        "star",
                        "page",
                        "day",
                        "id",
                        "event",
                        "raw",
                        "period",
                        "ra",
                        "dec",
                        "z",
                    )
                }
                | dict(
                    interval=interval, gap_change=y[j], period_change=d["period"][j], **predictions
                )
            )
    return counts, fits, example


def plot(examples, path):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.9), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.17, right=0.95, bottom=0.21, top=0.69, wspace=0.16)
    for ax, channel, title, dates in zip(
        axes,
        ("GC", "PC"),
        ("Greenwich", "Paris"),
        ("March 10 and December 15", "April 5 and October 27"),
        strict=True,
    ):
        first, second, _, _ = [
            r for r in examples if r["channel"] == channel and r["interval"] == "short"
        ]
        ax.set_title(
            title + " · " + first["star"] + " and " + second["star"] + "\n" + dates,
            fontsize=10,
            pad=13,
        )
        for y, key, color in (
            (2, "gap_change", "#183448"),
            (1, "flexible", "#a04720"),
            (0, "joint", "#006960"),
        ):
            size = first[key]
            ax.barh(y, size, height=0.48, color=color)
            ax.text(size + 0.45, y, f"{size:.2f}″", va="center", color=color, weight="bold")
        ax.set_yticks([0, 1, 2], ["Air and sky", "Seasonal air", "Observed"])
        ax.set_xlim(0, 26)
        ax.set_ylim(-0.55, 2.55)
        ax.grid(axis="x", alpha=0.22)
        ax.set_axisbelow(True)
        ax.spines[["right", "top", "left"]].set_visible(False)
        ax.tick_params(axis="both", length=0, pad=6)
        ax.set_xlabel("Change in the gap (arcseconds)", labelpad=7)
    fig.suptitle(
        "Could the other dates predict the change?", fontsize=15, weight="bold", color="#183448"
    )
    fig.savefig(path, dpi=155)
    plt.close(fig)


def write(events, out, figure=False):
    rows = extract(events)
    counts, results, examples = [], [], []
    for c in obs.CHANNELS:
        record, fits, example = analyze([r for r in rows if r["channel"] == c])
        counts.append(record)
        results.extend(fits)
        examples.extend(example)
    out.mkdir(parents=True, exist_ok=True)
    if figure:
        plot(examples, out / "annual-air.png")
    for name, table in (("coverage", counts), ("fits", results), ("examples", examples)):
        obs.write(out / ("annual-air-" + name + ".csv"), table)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--figure", action="store_true")
    args = parser.parse_args()
    with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        events, _ = obs.read(db)
    write(events, args.output, args.figure)
