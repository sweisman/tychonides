"""Trace 1859 reference-star and instrument terms with a calendar-only projection."""

import argparse
from contextlib import closing
from datetime import date
from fractions import Fraction
from pathlib import Path
import sqlite3

import numpy as np

import annual_air as air

obs = air.obs
TERMS = (*air.TREND, *air.SEASON, "signal")


def tube(events):
    """Return each independent paired setting, excluding unpaired views."""
    settings = {}
    means = []
    for r in events:
        if "apparent_north_zd" not in r["ids"]:
            continue
        if r["side"]:
            settings[r["ids"]["apparent_north_zd"]] = r
        else:
            means.append(r)
    for r in means:
        left, right = sorted(
            (settings[k] for k in r["meta"]["setting_ids"]), key=lambda s: s["side"]
        )
        if (left["side"], right["side"]) != ("Left", "Right") or not left["day"] == right[
            "day"
        ] == r["day"]:
            raise ValueError("Check linked settings")
        a, b = obs.values(left), obs.values(right)
        la, sa = obs.micrometer(a)
        lb, sb = obs.micrometer(b)
        dl = sa - a["sum_of_equivalents"]
        dr = sb - b["sum_of_equivalents"]
        wire = (a["wire_number"] - b["wire_number"]) * 217.738 / 2
        pair = (a["apparent_north_zd"] + b["apparent_north_zd"]) / 2
        yield dict(
            index=r["ids"]["apparent_north_zd"],
            day=r["day"],
            left=left["ids"]["apparent_north_zd"],
            right=right["ids"]["apparent_north_zd"],
            observer=left["observer"],
            other=right["observer"],
            page=left["page"],
            hour=int(left["meta"]["hour"]),
            consistent=int(max(abs(dl), abs(dr)) < 0.05),
            l_wire=a["wire_number"],
            r_wire=b["wire_number"],
            l_error=dl,
            r_error=dr,
            level=(la - lb) / 2,
            wire=wire,
            screw=(sa - la - sb + lb) / 2 - wire,
            mechanical=(sa - la - sb + lb) / 2,
            rebuilt=(sa - sb) / 2,
            half_sum=(sa + sb) / 2,
            paired=pair,
            printed=obs.values(r)["apparent_north_zd"],
            main_gap=obs.values(r)["apparent_north_zd"] - pair,
        )


def harmonic(rows, observer=False):
    """Split the undetrended daily cycle into its in-phase and quadrature parts."""
    t = np.array([(date.fromisoformat(r["day"]) - air.EQUINOX).days + r["hour"] / 24 for r in rows])
    phase = 2 * np.pi * t / 365.25
    noon = np.arctan2(np.cos(np.radians(23.45)) * np.sin(phase), np.cos(phase))
    h = np.radians(obs.GAMMA_DIRECTION[0]) - noon
    names = np.array([r["observer"] for r in rows])
    offsets = [names == name for name in sorted(set(names))] if observer else [np.ones_like(h)]
    x = np.column_stack([*offsets, np.sin(h), np.cos(h)])
    if np.linalg.matrix_rank(x) != x.shape[1]:
        raise ValueError("Cannot separate hours and observers")
    for k in ("level", "mechanical", "rebuilt", "half_sum", "paired", "printed", "main_gap"):
        v = np.array([r[k] for r in rows])
        co = np.linalg.lstsq(x, v, rcond=None)[0]
        yield dict(
            n=len(v),
            observer=int(observer),
            component=k,
            sine=co[-2],
            cosine=co[-1],
            amplitude=np.hypot(co[-2], co[-1]),
            min_value=min(v),
            max_value=max(v),
            rms=np.mean((v - x @ co) ** 2) ** 0.5,
        )


def transit_fields(channel):
    if channel == "GT":
        return "central_wire", "corrected_transit_seconds", "tabular_ra_seconds", "clock_slow"
    if channel == "PT":
        return (
            "observed_transit",
            "corrected_T_seconds",
            "calculated_ra_seconds",
            "individual_clock",
        )
    raise ValueError(channel)


def clock_links(c, rows, readings):
    raw, corrected, reference, error = transit_fields(c)
    linked = []
    for r in rows:
        ev = readings[r["event"]]
        v = obs.values(ev)
        if all(k in v for k in (raw, corrected, reference, error)):
            delta = obs.wrap(v[reference] - v[corrected] - v[error])
            r["closure"] = delta
            linked.append(
                dict(
                    channel=c,
                    id=r["id"],
                    star=r["star"],
                    day=r["day"],
                    observer=r["observer"],
                    page=r["page"],
                    reference=ev["ids"][reference],
                    individual=ev["ids"][error],
                    corrected_seconds=v[corrected],
                    reference_seconds=v[reference],
                    individual_seconds=v[error],
                    apparent_seconds=v["apparent_ra"] % 60 if "apparent_ra" in v else None,
                    adopted_seconds=v.get("adopted_clock"),
                    closure=delta,
                )
            )
        if corrected in v and "apparent_ra" in v:
            r["instrument"] = 15 * obs.wrap(v[corrected] - v[raw])
            r["clock"] = 15 * obs.wrap(v["apparent_ra"] - v[corrected])
        if reference in v:
            r["reference"] = 15 * obs.wrap(v[reference] - v[raw])
    return linked


def stages(c, rows):
    ids, d = air.contrasts(rows)
    i, j, k, l = ids.T

    def differ(name):
        v = np.array([r.get(name, np.nan) for r in rows])
        return obs.wrap((v[i] - v[j]) - (v[k] - v[l]), 900)

    early = d["raw"]
    inst, clock, ref = [differ(n) for n in ("instrument", "clock", "reference")]
    stages = {
        "raw": early,
        "instrument": obs.wrap(early + inst, 900),
        "apparent": obs.wrap(early + inst + clock, 900),
        "instrument_only": inst,
        "clock_only": clock,
        "both_only": obs.wrap(inst + clock, 900),
    }
    valid = np.isfinite(inst + clock)
    closure = np.array([r.get("closure", 0) for r in rows])
    reviewed = valid & np.all(abs(closure[ids]) <= 0.015, axis=1)
    orientation = np.array([r["position"] for r in rows])
    for sample, mask in (
        ("all", valid),
        ("reference", valid & np.isfinite(ref)),
        ("exclude_flags", reviewed),
        *(
            (pos, valid & np.all(orientation[ids] == pos, axis=1))
            for pos in sorted(set(orientation))
            if pos and c == "PT"
        ),
    ):
        design = np.column_stack([d[k] for k in TERMS])
        if np.linalg.matrix_rank(design[mask]) < len(TERMS):
            continue
        cases = stages.copy()
        if sample == "reference":
            cases["tabulated"] = obs.wrap(early + ref, 900)
        for key, y in cases.items():
            co, e = air.fit(d, TERMS, y, mask, mask)
            yield dict(
                channel=c,
                sample=sample,
                stage=key,
                n=mask.sum(),
                stars=len({rows[idx]["star"] for idx in ids[mask].flat}),
                coefficient=co["signal"],
                median_abs=np.median(abs(y[mask])),
                rms=np.sqrt(np.mean(e**2)),
            )


def artificial(events, pairs):
    """Change only the input mean to the 1859 Table IV design."""
    groups = sorted([r for r in events if "group_mean" in r["values"]], key=lambda r: r["group"])
    values = [obs.values(r) for r in groups]
    x, p, w, d = np.array(
        [
            [
                v[k]
                for k in (
                    "aberration_factor",
                    "parallax_factor",
                    "equation_weight",
                    "constant_term",
                )
            ]
            for v in values
        ]
    ).T
    by_id = {r["index"]: r for r in pairs}
    if len(groups) != 18 or sum(w) != 78:
        raise ValueError("Check 1859 coverage")

    def mean(field):
        return np.array(
            [np.mean([by_id[key][field] for key in g["meta"]["input_ids"]]) for g in groups]
        )

    level = mean("level")
    errors = mean("rebuilt") - mean("paired")
    gap = mean("main_gap")
    # A free daily cycle, sampled at the printed astronomical hours.
    for r in pairs:
        theta = r["hour"] * np.pi / 12
        r["sin"] = np.sin(theta)
        r["cos"] = np.cos(theta)
    sn, cs = mean("sin"), mean("cos")

    def estimate(y):
        return obs.solve(y, x, p, w)[0][1]

    a, b = estimate(sn), estimate(cs)
    best = (a * sn + b * cs) / np.hypot(a, b)
    for name, y in (
        ("actual_IV", d + 20.4 * x),
        ("null", 0 * x),
        ("planted", 20.4 * x),
        ("level", level),
        ("level_unapplied", -level),
        ("setting_mismatch", errors),
        ("table_I_gap", gap),
        ("group_96", np.where(np.arange(89, 107) == 96, 0.80, 0.0)),
        ("max_daily_unit", best),
        ("max_daily_20", best * 20),
    ):
        for start in (0, 20.4):
            rhs = np.round(y - start * x, 2)
            recovered = start + estimate(rhs)
            yield dict(trial=name, start=start, rounded=recovered, exact=estimate(y))


def levels(extras):
    for field in ("level_direct", "level_reversed"):
        accepted = [r for r in extras if r["source"] == obs.PARIS and r["field"] == field]
        numeric = [r for r in accepted if r["value"] is not None]
        v = np.array([float(Fraction(r["value"])) for r in numeric])
        yield dict(
            field=field,
            total=len(accepted),
            numeric=len(numeric),
            dated=sum(bool(r["day"]) for r in numeric),
            minimum=min(v),
            maximum=max(v),
            span_arcseconds=np.ptp(v) * 0.0305 * 15,
        )


def save(events, extras, out):
    out.mkdir(exist_ok=True, parents=True)

    def store(name, rows):
        obs.write(out / ("calibration-1859-" + name + ".csv"), rows)

    pairs = list(tube(events))
    screened = [r for r in pairs if r["consistent"]]
    store("tube", pairs)
    store(
        "cycles",
        [
            r
            for sample in (pairs, screened)
            for offset in (False, True)
            for r in harmonic(sample, offset)
        ],
    )
    store("synthetic", artificial(events, pairs))
    store("level", levels(extras))
    links = []
    scores = []
    selected = air.extract(events)
    refs = {r["event"]: r for r in events if "locator" in r}
    for c in ("GT", "PT"):
        rows = [r for r in selected if r["channel"] == c]
        links.extend(clock_links(c, rows, refs))
        scores.extend(stages(c, rows))
    store("clocks", links)
    store("stages", scores)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        events, extras = obs.read(db)
    save(events, extras, args.output)
