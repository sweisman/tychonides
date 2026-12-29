"""Fit solar-hour effects to the repeated upper transits of 1859."""

import argparse
from contextlib import closing
from pathlib import Path
import sqlite3

import numpy as np

import annual_air as air

BASE = air.TREND + air.SEASON


def peak_hour(sine, cosine):
    """Hour of most positive angular displacement on an approximate solar dial."""
    return float((12 + np.arctan2(sine, cosine) * 12 / np.pi) % 24)


def local_terms(ra, dec, year, latitude, timing):
    """Angular shift in the measured coordinate for one arcsecond of pointing error."""
    phase = 2 * np.pi * year
    noon = np.arctan2(np.sin(phase) * np.cos(np.radians(23.45)), np.cos(phase))
    h = np.radians(ra) - noon
    z = np.radians(latitude - dec)
    unit = np.ones_like(h)
    # Convert an on-sky eastward deflection to the right ascension coordinate.
    factor = 1 / np.cos(np.radians(dec)) if timing else unit
    # In a horizontal slab, path length scales as sec z. Projection of the
    # north-south gradient on the vertical circle contributes another cos z.
    slab = 1 / np.cos(z) if timing else unit
    result = {}
    for name, amplitude in (("point", unit), ("layer", slab), ("slope", np.tan(z))):
        result[name + "_s"] = factor * amplitude * np.sin(h)
        result[name + "_c"] = factor * amplitude * np.cos(h)
    return result


def extended(rows, ids):
    channel = rows[0]["channel"]
    i, j, k, l = ids.T
    ra, dec, year = (np.array([r[name] for r in rows]) for name in ("ra", "dec", "t"))
    terms = local_terms(ra, dec, year, air.LATITUDE[channel[0]], channel.endswith("T"))
    return {name: (v[i] - v[j]) - (v[k] - v[l]) for name, v in terms.items()}


def comparison(rows):
    c = rows[0]["channel"]
    ids, d = air.contrasts(rows)
    d.update(extended(rows, ids))
    all_rows = np.ones(len(ids), bool)
    y = d["raw"]
    for name, local in (
        ("baseline", ()),
        ("point", ("point_s", "point_c")),
        ("layer", ("layer_s", "layer_c")),
        ("height", ("point_s", "point_c", "slope_s", "slope_c")),
    ):
        if name == "layer" and c.endswith("C"):
            continue
        terms = BASE + local
        x = np.column_stack([d[key] for key in terms])
        sky = d["signal"]
        proxy = x @ np.linalg.lstsq(x, sky, rcond=None)[0]
        fraction = np.linalg.norm(sky - proxy) / np.linalg.norm(sky)
        for add in (False, True):
            names = terms + (("signal",) if add else ())
            for label, train, test in (
                ("none", all_rows, all_rows),
                ("first", d["fold"] == 0, d["fold"] == 1),
                ("second", d["fold"] == 1, d["fold"] == 0),
            ):
                co, e = air.fit(d, names, y, train, test)
                a, b = (co.get(k) for k in local[:2]) if local else (None, None)
                yield dict(
                    channel=c,
                    local=name,
                    sky=int(add),
                    held=label,
                    train=int(train.sum()),
                    test=int(test.sum()),
                    median_abs=float(np.median(np.abs(e))),
                    rms=float(np.sqrt(np.mean(e**2))),
                    amplitude=float(np.hypot(a, b)) if local else None,
                    peak_hour=peak_hour(a, b) if local else None,
                    sin_hour=a,
                    cos_hour=b,
                    slope_s=co.get("slope_s"),
                    slope_c=co.get("slope_c"),
                    sky_scale=co.get("signal"),
                    remaining_fraction=float(fraction),
                )


def write(events, out):
    rows = air.extract(events)
    fits = []
    for c in air.obs.CHANNELS:
        fits.extend(comparison([r for r in rows if r["channel"] == c]))
    out.mkdir(parents=True, exist_ok=True)
    air.obs.write(out / "anomalous-fits.csv", fits)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        events, _ = air.obs.read(db)
    write(events, args.output)
