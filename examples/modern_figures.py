"""Build the modern study figures from its exported tables."""

import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from statistics import median

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt

OUT = Path(__file__).resolve().parents[1] / "docs" / "figures"
NAVY = "#123a50"
TEAL = "#00857e"
GOLD = "#b84a14"


def read(root, name):
    with (root / f"modern-{name}.csv").open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def finish(fig, root, name, title):
    fig.suptitle(title, color=NAVY, weight="bold", fontsize=15)
    for ax in fig.axes:
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(labelsize=9)
        ax.grid(axis="y", color="#9fb9ba", alpha=0.22)
        ax.set_axisbelow(True)
    fig.savefig(root / f"modern-{name}.png", dpi=140)
    plt.close(fig)


def mars(root):
    rows = read(root, "mars")
    fig, ax = plt.subplots(figsize=(9, 4), layout="constrained")
    for column, label, c, offset in [
        ("scale_up_pct", "Angular scale", TEAL, -0.23),
        ("chord_up_pct", "Baseline", NAVY, 0),
        ("rate_up_pct", "Motion rate", GOLD, 0.23),
    ]:
        ax.bar(
            [i + offset for i in range(6)],
            [float(r[column]) for r in rows],
            0.22,
            color=c,
            label=label,
        )
    ax.axhline(0, color=NAVY, lw=0.7)
    ax.set_xticks(range(6), [f"2001 pair {i}" for i in range(1, 6)] + ["2003 series"])
    ax.set_ylabel("Change in inferred distance (%)")
    ax.legend(loc="upper right", ncol=3, frameon=False, fontsize=9)
    ax.set_ylim(-11, 13)
    ax.set_title(
        "Each input increases by 1% in turn. In 2003 the same scale also sets the motion correction.",
        fontsize=10,
    )
    finish(fig, root, "mars", "How a change in calibration affects the Mars distance")


def frames(root):
    rows = read(root, "frames")
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 5), width_ratios=[1.6, 1], layout="constrained")
    for axis, is_limb in [(ax, False), (bx, True)]:
        groups = defaultdict(list)
        for r in rows:
            if not is_limb or r["target"] == "Venus":
                label = (r["ra_limb"] + " / " + r["dec_limb"]) if is_limb else r["target"]
                if r["length_arcsec"]:
                    groups[label].append(float(r["length_arcsec"]))
        names = sorted(groups)
        for i, n in enumerate(names):
            v = groups[n]
            axis.plot([min(v), max(v)], [i, i], color="#9bb9bd", lw=2)
            axis.scatter(median(v), i, color=GOLD if is_limb else NAVY, zorder=3)
        axis.set_yticks(range(len(names)), [f"{n}  ({len(groups[n])})" for n in names])
        axis.invert_yaxis()
        axis.set_xlim(0, 0.6)
        axis.set_xlabel("Length of frame shift (arcseconds)")
        axis.set_title(
            "Venus by limb codes (RA / Dec)" if is_limb else "All targets with both components",
            fontsize=11,
        )
    finish(fig, root, "frames", "Absolute minus Hipparcos in W1J00   ·   median and full range")


def phase(root):
    rows = read(root, "phase")
    fig, axes = plt.subplots(2, 2, figsize=(9, 6.6), layout="constrained")
    for pair, target in zip(axes, ["Jupiter", "Mars"], strict=True):
        part = [r for r in rows if r["target"] == target]
        for ax, suffix, label in zip(
            pair,
            ["ra_time_s", "dec_arcsec"],
            ["RA (seconds of time)", "Dec (arcseconds)"],
            strict=True,
        ):
            for yr, color in zip(["1986", "1987", "1988"], [TEAL, GOLD, NAVY], strict=True):
                subset = [r for r in part if r["date"].startswith(yr)]
                ax.scatter(
                    [float(r["phase_" + suffix]) for r in subset],
                    [float(r["residual_" + suffix]) for r in subset],
                    s=19,
                    alpha=0.72,
                    color=color,
                    label=yr,
                )
            ax.axhline(0, color="#888888", lw=0.6)
            ax.set_title(target + "  ·  " + label, fontsize=11)
            ax.set_xlabel("Applied phase correction")
            ax.set_ylabel("Observed minus computed")
    axes[0, 0].legend(ncol=3, fontsize=8, frameon=False)
    finish(fig, root, "phase", "Tokyo PMC88   ·   signed corrections and published differences")


def coverage(root):
    rows = read(root, "instruments")
    links = read(root, "overlaps")
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(10, 6), layout="constrained", height_ratios=[2, 1])
    for name, label, c in [
        ("jpl-wash9", "Washington 9-inch", TEAL),
        ("jpl-wash6a", "Washington 6a", NAVY),
        ("jpl-herst", "Herstmonceux", GOLD),
    ]:
        counter = Counter()
        for r in rows:
            if r["source"] == name and r["target"] == "Mars":
                counter[int(r["year"])] += int(r["epochs"])
        years = range(1913, 1983)
        ax.step(years, [counter[y] for y in years], label=label, color=c, where="mid", lw=1.5)
    ax.legend(ncol=3, fontsize=9, frameon=False)
    ax.set_xlabel("Year of recorded epoch (UT)")
    ax.set_ylabel("Mars transits per year")
    ax.set_ylim(bottom=0)
    groups = Counter(
        (r["jpl_value_available"], r["usno_value_available"]) for r in links if r["usno_event"]
    )
    left = 0
    for key, label, c in [
        (("True", "True"), "Both", NAVY),
        (("True", "False"), "JPL only", GOLD),
        (("False", "True"), "USNO only", TEAL),
        (("False", "False"), "Neither", "#67777b"),
    ]:
        n = groups[key]
        bx.barh(0, n, left=left, color=c, label=f"{label} ({n})")
        left += n
    bx.set_xlim(0, left)
    bx.set_yticks([])
    bx.set_ylim(-0.6, 1.3)
    bx.set_xlabel("Available coordinates in 360 candidate Mars pairs (two fields per pair)")
    bx.legend(ncol=4, fontsize=9, frameon=False, loc="upper center")
    bx.set_title("Washington 6b and 6c compared with USNO W1 and W2", fontsize=11)
    finish(fig, root, "coverage", "Which Mars transits can be compared?")


def brightness(root):
    rows = read(root, "brightness")
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.2), layout="constrained", sharey=True)
    for ax, target in zip(axes, ["Callisto", "Titan"], strict=True):
        q = range(1, 5)

        def series(k, target=target, q=q):
            return [
                sum(int(r[k]) for r in rows if r["target"] == target and int(r["quarter"]) == j)
                for j in q
            ]

        height = series("reported")
        ax.bar(q, height, color=TEAL, label="Reported")
        ax.bar(q, series("missing"), bottom=height, color="#becdd0", label="Missing")
        ax.set_xticks(q, ["Jan–Mar", "Apr–Jun", "Jul–Sep", "Oct–Dec"])
        ax.set_title(target)
    axes[0].legend(ncol=2, frameon=False, fontsize=9)
    axes[0].set_ylabel("Epochs in the Carlsberg catalog")
    finish(fig, root, "brightness", "When did observers report satellite magnitudes?")


def cadence(root):
    rows = read(root, "exposures")
    fig, ax = plt.subplots(figsize=(10, 4), layout="constrained")
    sites = sorted({r["site"] for r in rows})
    counts = Counter((r["site"], date.fromisoformat(r["date_obs"][:10])) for r in rows)
    for (site, day), n in sorted(counts.items()):
        ax.scatter(day, sites.index(site), s=n * 7, color=TEAL, alpha=0.6, edgecolors="none")
    ax.set_yticks(range(len(sites)), sites)
    ax.set_ylim(-0.7, len(sites) - 0.15)
    ax.set_xlabel("UTC date of the Mars exposures")
    ax.set_title(
        "Circle area counts exposure groups at each site on each date. Blank intervals have no records.",
        fontsize=10,
    )
    for n in [1, 10, 30]:
        ax.scatter([], [], s=n * 7, color=TEAL, alpha=0.6, label=str(n))
    ax.legend(ncol=3, frameon=False, fontsize=9, loc="upper center")
    finish(fig, root, "cadence", "Las Cumbres   ·   observing cadence by site")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUT)
    output = parser.parse_args().output
    for draw in (mars, frames, phase, coverage, brightness, cadence):
        draw(output)
