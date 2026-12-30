"""Withhold Tycho's Mars sessions and compare dated scales at Greenwich.

The columns named by trial are observed minus predicted in arcseconds.
The historical theory supplies projection and range ratio at both sites.
Only at Greenwich does it also supply the motion between sights.
"""

import argparse
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np

import mars_six_scales as scales
import refraction_parallax as ref
from refraction_parallax import dm, log, optical, sky

TRIALS = ("early", "tycho", "danish", "ten", "x18", "x20")


def angles(ratio):
    result = {"zero": 0.0}
    for name, (_, solar, _) in zip(TRIALS, scales.scales(), strict=True):
        result[name] = sky.ARCSECONDS * np.arcsin(1 / (ratio * solar))
    return result


def weights(groups, degree):
    """Predict each mean from the other means. Use all clocks in each session."""
    if len(groups) < degree + 2:
        raise ValueError("Not enough remaining sessions")
    t = np.concatenate(groups)
    center = t.mean()
    matrix = np.array(
        [
            np.vander(np.asarray(times) - center, degree + 1, increasing=True).mean(axis=0)
            for times in groups
        ]
    )
    for i, times in enumerate(groups):
        train = np.arange(len(groups)) != i
        w = np.zeros(len(groups))
        coef, _, rank, _ = np.linalg.lstsq(matrix[train].T, matrix[i], rcond=None)
        if rank != degree + 1:
            raise ValueError("Session times cannot determine the trend")
        w[train] = coef
        remaining = np.concatenate([g for j, g in enumerate(groups) if j != i])
        yield w, bool(remaining.min() < min(times) and max(times) < remaining.max())


def selected(campaign):
    rows = log.readings(campaign)
    labels, members = log.blocks(rows)
    return [r for r in rows if len(members[labels[r["night"], r["hip"]]]) >= 2]


def repeats(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["night"], r["session"], r["hip"], log.local(r)].append(r)
    for (night, session, hip, jd), group in sorted(groups.items()):
        if len(group) < 2:
            continue
        values = [Fraction(r["separation_arcseconds_exact"]) for r in group]
        yield dict(
            night=night,
            session=session,
            hip=hip,
            jd=jd,
            count=len(group),
            span=float(max(values) - min(values)),
            wind_warning=int(ref.wind_warning(group[0])),
            ids=" ".join(r["id"] for r in group),
        )


def sight(sky_model, row):
    t = log.local(row)
    return (sky_model.up(t), sky_model.planet(t)[0], sky_model.star(row["hip"], t))


def parallaxes_at_sight(row):
    """Horizontal parallaxes in arcseconds at the recorded local time."""
    place = log.theory_place(round(log.local(row), 6))
    return angles(scales.spatial_ratio(place))


def corrections(row, dated, held, large):
    """Precompute geometry without using the observed angles."""
    ray = sight(dated, row)
    frozen = sight(held, row)
    trials = {k: (ray, p) for k, p in parallaxes_at_sight(row).items()}
    trials.update(fixed25=(frozen, 25), fixed_log=(frozen, large))
    return trials


def uraniborg(rows, campaign, laws):
    dated = log.LogSky(campaign)
    held = log.LogSky(campaign, held=log.holder(log.readings(campaign)))
    large = {"1582-83": 286, "1587": 302}[campaign]
    labels, members = log.blocks(rows)
    blocks = defaultdict(lambda: defaultdict(list))
    for r in rows:
        block = labels[r["night"], r["hip"]]
        blocks[block][r["night"], r["session"]].append(r)
    for (hip, start), panels in sorted(blocks.items()):
        degree = 1 if len(members[hip, start]) == 2 else 2
        times = [[log.local(r) for r in panel] for panel in panels.values()]
        fits = list(weights(times, degree))
        observed = np.array(
            [
                np.mean([float(Fraction(r["separation_arcseconds_exact"])) for r in panel])
                for panel in panels.values()
            ]
        )
        inputs = [[corrections(r, dated, held, large) for r in panel] for panel in panels.values()]
        names = list(inputs[0][0])
        for name, law in laws.items():
            # Remove only the predicted shift in each arc. The unknown geocentric
            # Mars–star angle follows a local polynomial fitted on other sessions.
            offsets = np.array(
                [
                    np.mean(
                        [
                            [
                                ref.separation(*ray, p, law) - sky.angle(ray[1], ray[2])
                                for ray, p in trials.values()
                            ]
                            for trials in panel
                        ],
                        axis=0,
                    )
                    for panel in inputs
                ]
            )
            for i, ((night, session), panel) in enumerate(panels.items()):
                w, interior = fits[i]
                predicted = w @ (observed[:, None] - offsets) + offsets[i]
                yield dict(
                    campaign=campaign,
                    hip=hip,
                    start=start,
                    degree=degree,
                    night=night,
                    session=session,
                    count=len(panel),
                    interior=int(interior),
                    noise_gain=np.sqrt(1 + w @ w),
                    min_tycho_p=min(t["tycho"][1] for t in inputs[i]),
                    max_tycho_p=max(t["tycho"][1] for t in inputs[i]),
                    law=name,
                    observed=observed[i],
                    **dict(zip(names, observed[i] - predicted, strict=True)),
                    ids=" ".join(r["id"] for r in panel),
                )


def greenwich(laws):
    settings = optical.greenwich()
    geometry = []
    ids = defaultdict(list)
    for r in settings:
        up, mars, star, _, _ = optical.directions(r)
        _, place = dm.place(r["day"], r["seconds"], True, "as directed")
        geometry.append(((up, mars, star), angles(scales.spatial_ratio(place))))
        ids[r["day"], r["star"], r["field"]].append(r["setting"])
    for name, law in laws.items():
        grouped = {}
        for case in ("zero", *TRIALS):
            data = []
            for r, (ray, pars) in zip(settings, geometry, strict=True):
                p = pars[case]
                base = ref.separation(*ray, p, law)
                data.append(dict(r, base=base, parallax=p, refraction=0, shift=0))
            for d in dm.fp.intervals(data):
                k = d["day"], d["star"], d["field"]
                grouped.setdefault(
                    k,
                    dict(
                        night=k[0],
                        star=k[1],
                        field=k[2],
                        law=name,
                        count=d["evening"] + d["morning"],
                        observed=d["observed"],
                        ids=" ".join(ids[k]),
                    ),
                )[case] = d["remainder"]
        yield from grouped.values()


def equal_block_rms(sample, case):
    """Sensitivity check assuming equal independent errors on the group means."""
    blocks = defaultdict(list)
    for row in sample:
        blocks[row["hip"], row["start"]].append((row[case] / row["noise_gain"]) ** 2)
    return np.sqrt(np.mean([np.mean(values) for values in blocks.values()]))


def scores(groups):
    for (campaign, selection, law), sample in groups.items():
        nights = sorted({r["night"] for r in sample})
        for case in ("zero", *TRIALS, "fixed25", "fixed_log"):
            if case not in sample[0]:
                continue
            error = np.array([r[case] for r in sample])
            win = sum(
                sum(r[case] ** 2 - r["tycho"] ** 2 for r in sample if r["night"] == night) < 0
                for night in nights
            )
            yield dict(
                campaign=campaign,
                selection=selection,
                law=law,
                trial=case,
                groups=len(sample),
                nights=len(nights),
                rms=ref.rms(error),
                median_abs=np.median(np.abs(error)),
                equal_block_rms=equal_block_rms(sample, case) if "noise_gain" in sample[0] else "",
                nights_below_tycho=win,
            )


def write(out):
    out.mkdir(parents=True, exist_ok=True)
    laws = ref.models()
    groups = defaultdict(list)
    errors, clocks = [], []
    for c in ("1582-83", "1587"):
        rows = selected(c)
        clocks.extend(repeats(rows))
        for r in uraniborg(rows, c, laws):
            errors.append(r)
            groups[c, "all", r["law"]].append(r)
            if r["interior"]:
                groups[c, "interior", r["law"]].append(r)
    changes = list(greenwich(laws))
    for r in changes:
        groups["Greenwich", r["field"], r["law"]].append(r)
    for prefix, data in (
        ("errors", errors),
        ("clocks", clocks),
        ("greenwich", changes),
        ("scores", scores(groups)),
    ):
        dm.write(
            out / ("sessions-" + prefix + ".csv"),
            [
                {k: f"{v:.7f}" if isinstance(v, (float, np.floating)) else v for k, v in r.items()}
                for r in data
            ],
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    write(parser.parse_args().output)
