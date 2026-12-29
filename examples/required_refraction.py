"""Invert the 1859 circle corrections and fit independent session atmospheres."""

import argparse
from contextlib import closing
from pathlib import Path
import sqlite3

import numpy as np

import annual_air as air
import stellar_sampling as sampling


def capacity(z1, z2, allowance=0.05):
    """Maximum coefficient of the four-reading contrast, allowing rounded angles."""
    lo1, hi1, lo2, hi2 = np.tan(
        np.radians([z1 - allowance, z1 + allowance, z2 - allowance, z2 + allowance])
    )
    common = 2 * np.maximum(abs(hi1 - lo2), abs(lo1 - hi2))
    separate = 2 * (np.maximum(abs(lo1), abs(hi1)) + np.maximum(abs(lo2), abs(hi2)))
    return common, separate


def session_matrix(rows, ids):
    sessions = [air.obs.session(r) for r in rows]
    index = {k: i for i, k in enumerate(dict.fromkeys(sessions))}
    first, second, third, fourth = ids.T
    names = np.array([index[s] for s in sessions])
    if not (
        np.array_equal(names[first], names[second]) and np.array_equal(names[third], names[fourth])
    ):
        raise ValueError("Inconsistent observing blocks")
    basis = np.eye(len(index))
    return basis[names[first]] - basis[names[third]]


def free_fit(y, sky, nuisance):
    """Remove redundant session columns before fitting. Keep residuals in data units."""
    left, sing, _ = np.linalg.svd(nuisance, full_matrices=False)
    u = left[:, sing > sing[0] * 1e-10]
    lever = sky - u @ (u.T @ sky)
    fraction = np.linalg.norm(lever) / np.linalg.norm(sky)
    if fraction < 1e-9:
        raise ValueError("Unidentifiable annual scale")
    x = np.column_stack([u, sky])
    co = sampling.robust(x, y, np.ones(len(y)))
    residual = y - x @ co
    return co[-1], u.shape[1], fraction, np.median(abs(residual))


def inversions(rows):
    channel = rows[0]["channel"]
    ids, d = air.contrasts(rows)
    matched = np.isfinite(d["period"])
    ids = ids[matched]
    d = {key: values[matched] for key, values in d.items()}
    y = d["raw"] + d["period"]
    sky = d["signal"]
    trend = np.column_stack([d[key] for key in air.TREND])
    co = air.robust(np.column_stack([trend, sky]), y)
    drift = trend @ co[:-1]
    annual = co[-1] * sky
    z = np.array([r["z"] for r in rows])
    tang = np.tan(np.radians(z))
    i, j, k, l = ids.T
    elapsed = np.array([r["hour"] for r in rows])
    delay = np.maximum(abs(elapsed[i] - elapsed[j]), abs(elapsed[k] - elapsed[l]))
    slope = tang[i] - tang[j]
    common, separate = capacity(z[i], z[j])
    reach = d["close"] & d["short"]
    highlighted = int(np.argmax(np.where(reach, abs(sky), -1)))
    comparisons = []
    for n, group in enumerate(ids):
        a, b, c, e = (rows[t] for t in group)
        comparisons.append(
            dict(
                channel=channel,
                star1=a["star"],
                star2=b["star"],
                date1=a["day"],
                date2=c["day"],
                **{f"id{num}": x["id"] for num, x in enumerate((a, b, c, e), 1)},
                height1=90 - abs(a["z"]),
                height2=90 - abs(b["z"]),
                max_hours=delay[n],
                near=int(reach[n]),
                example=int(n == highlighted),
                raw=d["raw"][n],
                published=d["period"][n],
                corrected=y[n],
                drift=drift[n],
                annual=annual[n],
                extra_to_cancel=-annual[n],
                extra_to_drift=drift[n] - y[n],
                tangent_difference=slope[n],
                common_change=-annual[n] / slope[n] if slope[n] else None,
                common_min=abs(annual[n]) / common[n],
                separate_min=abs(annual[n]) / separate[n],
            )
        )
    summary = []
    for name, mask in (("all", np.ones(len(y), bool)), ("near", reach)):
        for limit in (5.8, 11.6):
            summary.append(
                dict(
                    channel=channel,
                    sample=name,
                    n=mask.sum(),
                    limit=limit,
                    median_published=np.median(abs(d["period"][mask])),
                    median_annual=np.median(abs(annual[mask])),
                    median_extra_to_drift=np.median(abs((drift - y)[mask])),
                    common_fail=((abs(annual) > limit * common) & mask).sum(),
                    separate_fail=((abs(annual) > limit * separate) & mask).sum(),
                    common_fail_drift=((abs(drift - y) > limit * common) & mask).sum(),
                    separate_fail_drift=((abs(drift - y) > limit * separate) & mask).sum(),
                    above_60=((abs(y) > 60) & mask).sum(),
                    max_abs=max(abs(y[mask])),
                )
            )
    fits = []
    sessions = session_matrix(rows, ids)
    x = trend
    for degree in (0, 1, 3):
        if degree:
            diff = tang[i] ** degree - tang[j] ** degree
            x = np.column_stack([x, sessions * diff[:, None]])
        for sample, mask in (("all", np.ones(len(y), bool)), ("within_60", abs(y) <= 60)):
            value, rank, frac, med = free_fit(y[mask], sky[mask], x[mask])
            fits.append(
                dict(
                    channel=channel,
                    degree=degree,
                    sample=sample,
                    n=mask.sum(),
                    rank_without_sky=rank,
                    remaining_fraction=frac,
                    scale=value,
                    median_abs_error=med,
                )
            )
    return comparisons, summary, fits


def analyze(rows, out):
    series = [inversions([r for r in rows if r["channel"] == c]) for c in ("GC", "PC")]
    out.mkdir(exist_ok=True, parents=True)
    for name, batches in zip(
        ("changes", "bounds", "sessions"), zip(*series, strict=True), strict=True
    ):
        air.obs.write(
            out / f"required-refraction-{name}.csv", [r for batch in batches for r in batch]
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        events, _ = air.obs.read(db)
    analyze(air.extract(events), args.output)
