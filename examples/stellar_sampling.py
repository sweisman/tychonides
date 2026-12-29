"""Transfer annual amplitudes across cities and coordinates in the optical 1859 sample."""

import argparse
from collections import Counter
from contextlib import closing
from pathlib import Path
import sqlite3

import numpy as np

import annual_air as air
import anomalous_refraction as effects

BASE = effects.BASE
DAILY = ("point_s", "point_c", "slope_s", "slope_c")
ANNUAL = (*BASE, "signal")
ROUTES = (("GT", "PC"), ("PT", "GC"), ("GC", "PT"), ("PC", "GT"))


def weights(pair):
    """Each distinct pair in this subset receives the same total starting weight."""
    _, index, counts = np.unique(pair, return_inverse=True, return_counts=True)
    return 1.0 / counts[index.ravel()]


def robust(x, y, w):
    """Weighted version of the annual_air Huber fit. The cutoff stays in arcseconds."""
    # Use the thin orthogonal basis for repeated solves on a fixed schedule.
    root = np.sqrt(w)
    a = root[:, None] * x
    if np.linalg.matrix_rank(a) < x.shape[1]:
        raise ValueError("Singular design")
    q, r = np.linalg.qr(a)
    z = y * root
    beta = q.T @ z
    for _ in range(600):
        h = 1 / np.maximum(1, np.abs(z - q @ beta) / (5 * root))
        new = np.linalg.solve(q.T @ (q * h[:, None]), q.T @ (z * h))
        if np.max(np.abs(q @ (new - beta)) / root) < 1e-7:
            return np.linalg.solve(r, new)
        beta = new
    raise ValueError("No convergence")


def design(rows):
    ids, d = air.contrasts(rows)
    d.update(effects.extended(rows, ids))
    d["ids"] = ids
    d["rows"] = rows
    stars = np.array([r["star"] for r in rows])
    d["stars"] = stars[ids[:, :2]]
    d["pair"] = np.unique(d["stars"], axis=0, return_inverse=True)[1].ravel()
    d["visits"] = Counter(stars[np.unique(ids)])
    d["channel"] = rows[0]["channel"]
    return d


def matrix(d, terms):
    return np.column_stack([d[k] for k in terms])


def influence(d):
    channel = d["channel"]
    x = matrix(d, ANNUAL)
    visits = d["visits"]
    threshold = np.median(list(visits.values()))
    high = np.array([[visits[s] > threshold for s in pair] for pair in d["stars"]])
    top = sorted(visits, key=lambda s: (-visits[s], s))[:5]

    def fit(mask, label, star=None):
        pairs = d["pair"][mask]
        return dict(
            channel=channel,
            sample=label,
            name=star,
            visits=visits.get(star),
            median_visits=threshold,
            stars=len(np.unique(d["stars"][mask])),
            comparisons=len(pairs),
            pairs=len(set(pairs)),
            scale=robust(x[mask], d["raw"][mask], weights(pairs))[-1],
        )

    yield fit(np.ones(len(x), bool), "all")
    yield fit(~high.any(axis=1), "less frequent")
    yield fit(high.all(axis=1), "more frequent")
    yield fit(~np.isin(d["stars"], top).any(axis=1), "without five")
    for star in sorted(visits):
        yield fit((d["stars"] != star).all(axis=1), "omit", star)


def rank_cases(pair, spread):
    """Take the largest absolute discrepancy for each pair, breaking ties by row."""
    chosen = {}
    for i in np.argsort(-np.abs(spread), kind="stable"):
        chosen.setdefault(pair[i], i)
    return list(chosen.values())[: (len(chosen) + 9) // 10]


def score(pair, errors, treatment, selected):
    if selected is not None:
        return np.median(np.abs(errors[selected]))
    if treatment == "comparisons":
        return np.median(np.abs(errors))
    return np.median([np.median(np.abs(errors[pair == p])) for p in np.unique(pair)])


def compare(source, target, held, balance):
    """Hold out both observation dates across both cities."""
    learn = source["fold"] == 1 - held
    train = target["fold"] == 1 - held
    test = target["fold"] == held
    pair = target["pair"][test]

    def weight(d, mask):
        return weights(d["pair"][mask]) if balance else np.ones(mask.sum())

    sender = robust(matrix(source, ANNUAL)[learn], source["raw"][learn], weight(source, learn))
    scale = sender[-1]
    w = weight(target, train)
    local = matrix(target, (*BASE, *DAILY))
    sky = target["signal"]
    # Rank before reading held responses. How much of a unit sky signal is left
    # on test dates after the best weighted linear daily imitation on train dates?
    root = np.sqrt(w)
    proxy = np.linalg.lstsq(local[train] * root[:, None], sky[train] * root, rcond=None)[0]
    spread = 20 * (sky[test] - local[test] @ proxy)
    selected = rank_cases(pair, spread)
    pred = {}
    for name, x, added in (
        ("seasonal", matrix(target, BASE), 0),
        ("annual", matrix(target, BASE), scale),
        ("daily", local, 0),
    ):
        coef = robust(x[train], target["raw"][train] - added * sky[train], w)
        pred[name] = x[test] @ coef + added * sky[test]
    if balance:
        # A second ranking uses real training data but still no held responses.
        trained = rank_cases(pair, pred["annual"] - pred["daily"])
        short = np.flatnonzero(target["short"][test])
        nearby = short[rank_cases(pair[short], spread[short])]
        treatments = {"pairs": None, "geometry": selected, "short": nearby, "fitted": trained}
    else:
        treatments = {"comparisons": None, "pairs": None}
    y = target["raw"][test]
    shared = dict(
        source=source["channel"],
        target=target["channel"],
        held="first" if held else "second",
        scale=scale,
    )
    rows = []
    for treatment, ranked in treatments.items():
        rows.append(
            dict(
                **shared,
                training="pairs" if balance else "comparisons",
                scoring=treatment,
                comparisons=len(y),
                pairs=len(set(pair)),
                selected=len(ranked) if ranked is not None else None,
                **{name: score(pair, p - y, treatment, ranked) for name, p in pred.items()},
            )
        )
    cases = []
    if balance:
        ranks = {
            name: {i: rank for rank, i in enumerate(indices, 1)}
            for name, indices in treatments.items()
            if indices is not None
        }
        for i in dict.fromkeys(k for group in ranks.values() for k in group):
            a, b, c, e = (target["rows"][j] for j in target["ids"][test][i])
            cases.append(
                dict(
                    **shared,
                    rank=ranks["geometry"].get(i),
                    short_rank=ranks["short"].get(i),
                    fitted_rank=ranks["fitted"].get(i),
                    star_1=a["star"],
                    star_2=b["star"],
                    day_1=a["day"],
                    day_2=c["day"],
                    height_1=90 - abs(a["z"]),
                    height_2=90 - abs(b["z"]),
                    hours_1=abs(a["hour"] - b["hour"]),
                    hours_2=abs(c["hour"] - e["hour"]),
                    geometry_difference=spread[i],
                    observed=y[i],
                    **{name: p[i] for name, p in pred.items()},
                    **{f"id_{k}": r["id"] for k, r in enumerate((a, b, c, e), 1)},
                )
            )
    return rows, cases


def injected(d):
    """Test distinct joint clock and circle responses, with zero true annual term."""
    if d["channel"].endswith("T"):
        return -20 * d["point_c"]
    return -13 * d["point_s"] + 11 * d["slope_s"]


def simulations(d):
    """Apply signed controls and disturbances to the actual sequence of passages."""
    x = matrix(d, ANNUAL)
    full = matrix(d, (*BASE, *DAILY, "signal"))
    w = weights(d["pair"])
    daily = injected(d)
    # A test rotation specified independently of the historical data.
    tilt = np.degrees(np.arctan(1e-6)) * 3600
    signal = d["signal"]
    z = signal * 0
    # Use one random scatter per passage, shared across every reuse of that sight.
    i, j, k, l = d["ids"].T
    rng = np.random.default_rng(1859 + air.obs.CHANNELS.index(d["channel"]))
    noise = rng.normal(size=len(d["rows"]))
    shared = noise[i] - noise[j] - noise[k] + noise[l]
    for label, delta in (
        ("zero", z),
        ("annual", signal * 20),
        ("reversed", -signal * 20),
        ("small_daily", daily / 20),
        ("micron_cos", tilt * d["point_c"]),
        ("micron_sin", tilt * d["point_s"]),
        ("daily", daily),
        ("seasonal", 5 * d["air_s"]),
        ("observed", d["raw"]),
    ):
        for noisy in (False, True):
            if noisy and label == "observed":
                continue
            y = delta + shared if noisy else delta
            annual = robust(x, y, w)
            joint = robust(full, y, w)
            yield dict(
                channel=d["channel"],
                input=label,
                scatter=int(noisy),
                annual=annual[-1],
                joint=joint[-1],
                annual_error=np.median(abs(y - x @ annual)),
                joint_error=np.median(abs(y - full @ joint)),
            )


def chart(out, controls):
    """Render the span over all four registers, keeping synthetic trials distinct."""
    rows = (
        ("zero", "Zero input"),
        ("micron_cos", "0.21″ daily tilt"),
        ("small_daily", "Daily pattern at 1/20"),
        ("daily", "Full daily pattern"),
        ("annual", "20″ annual input"),
        ("observed", "1859 observations"),
    )
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 485" role="img" aria-labelledby="title description">',
        '<title id="title">What annual motion would we infer?</title>',
        '<desc id="description">Each line joins the lowest and highest fitted annual scales from four registers. The large artificial daily change overlaps the real estimates.</desc>',
        '<rect width="860" height="485" fill="#fcfbf7"/>',
        '<g font-family="system-ui, sans-serif" font-size="18" fill="#193649">',
        '<text x="24" y="36" font-size="25" font-weight="bold">What annual motion would we infer?</text>',
        '<text x="24" y="67">Range across two clocks and two height circles, in arcseconds</text>',
        '<rect x="16" y="359" width="828" height="50" rx="5" fill="#deefed"/>',
        '<text x="24" y="107" fill="#8c4519" font-weight="bold">Simulated</text>',
    ]
    for tick in range(0, 26, 5):
        x = 262 + 16 * tick
        parts.extend(
            (
                f'<path d="M{x} 116V409" stroke="#c2cfd0"/>',
                f'<text x="{x}" y="107" text-anchor="middle">{tick}″</text>',
            )
        )
    for index, (name, label) in enumerate(rows):
        vals = [
            float(r["annual"]) for r in controls if r["input"] == name and int(r["scatter"]) == 0
        ]
        lo, hi = (round(k, 2) + 0.0 for k in (min(vals), max(vals)))
        left, right = 262 + 16 * lo, 262 + 16 * hi
        value = f"{lo:.2f}″" if lo == hi else f"{lo:.2f}–{hi:.2f}″"
        y = 137 + 49 * index
        color = "#006760" if name == "observed" else "#944414"
        parts.extend(
            (
                f'<text x="24" y="{y + 6}">{label}</text>',
                f'<path d="M{left} {y}H{right}" stroke="{color}" stroke-width="5"/>',
                f'<circle cx="{left}" cy="{y}" r="5" fill="{color}"/>',
                f'<circle cx="{right}" cy="{y}" r="5" fill="{color}"/>',
                f'<text x="830" y="{y + 6}" text-anchor="end" fill="{color}" font-weight="bold">{value}</text>',
            )
        )
    parts.extend(
        (
            '<text x="24" y="439" font-size="16">The full daily test uses a 20″ clock shift on the sky and a 13″ height shift overhead.</text>',
            '<text x="24" y="463" font-size="16">Those are hypothetical errors. The spans show differences between registers.</text>',
            "</g></svg>",
        )
    )
    (out / "stellar-sampling-controls.svg").write_text("\n".join(parts) + "\n", encoding="utf-8")


def analyze(rows, out):
    sets = {c: design([r for r in rows if r["channel"] == c]) for c in air.obs.CHANNELS}
    out.mkdir(parents=True, exist_ok=True)

    def save(label, records):
        air.obs.write(out / f"stellar-sampling-{label}.csv", records)

    save("stars", (row for d in sets.values() for row in influence(d)))
    controls = [row for d in sets.values() for row in simulations(d)]
    save("controls", controls)
    chart(out, controls)
    fits, cases = [], []
    for src, dst in ROUTES:
        for held in (1, 0):
            for balanced in (False, True):
                f, c = compare(sets[src], sets[dst], held, balanced)
                fits.extend(f)
                cases.extend(c)
    save("scores", fits)
    save("cases", cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        events, _ = air.obs.read(db)
    analyze(air.extract(events), args.output)
