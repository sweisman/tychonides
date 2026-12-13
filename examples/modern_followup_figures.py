"""Plot the modern follow-up tables built by modern_followup.py."""

import argparse
import csv
from pathlib import Path


import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, GREEN, INK = "#225583", "#b34a1b", "#0b7460", "#193241"
OUT = Path(__file__).resolve().parents[1] / "docs" / "figures"


def canvas(title, caption, ncols=2, nrows=1, height=4.6):
    fig, axes = plt.subplots(nrows, ncols, figsize=(11.5, height), squeeze=False)
    fig.subplots_adjust(
        top=0.735 if nrows == 1 else 0.795,
        left=0.079,
        right=0.973,
        bottom=0.185 if nrows == 1 else 0.135,
        wspace=0.25,
        hspace=0.44,
    )
    fig.text(0.065, 0.916, title, fontsize=19, weight="bold", color=INK)
    fig.text(0.065, 0.855, caption, fontsize=10.8, color=INK)
    for ax in axes.ravel():
        ax.spines[:].set_visible(False)
        ax.set_facecolor("#f6f8fa")
        ax.grid(axis="y", color="#dce5ea", lw=0.75)
        ax.tick_params(length=0, pad=5, labelcolor=INK)
        ax.set_axisbelow(True)
    return fig, axes


def publications(rows):
    fig, axes = canvas(
        "Washington  ·  Do the printed Mars positions agree?",
        "JPL minus USNO for the 360 candidate transits. Each panel retains every pair with that component available.",
    )
    for ax, key, label in zip(
        axes[0],
        ["ra_ms_time", "dec_centiarcsec"],
        ["Right ascension (milliseconds of time)", "Declination (arcseconds)"],
        strict=True,
    ):
        for source, name, color in [
            ("jpl-wash6b", "6b and W1", BLUE),
            ("jpl-wash6c", "6c and W2", ORANGE),
        ]:
            field = "jpl_minus_partner_" + key
            vals = sorted(
                float(r[field]) / (100 if key.startswith("dec") else 1)
                for r in rows
                if r["source"] == source and r["reviewed"] == "True" and r[field]
            )
            ax.step(
                vals,
                [(i + 1) * 100 / len(vals) for i in range(len(vals))],
                where="post",
                lw=2,
                label=f"{name}   n = {len(vals)}",
                color=color,
            )
        ax.axvline(0, ls=":", color=INK, lw=1)
        ax.set_xlabel(label)
        ax.set_ylabel("Cumulative share (%)")
        ax.legend(loc="upper left", frameon=False, fontsize=9)
    return fig


def instruments(rows):
    fig, axes = canvas(
        "Two measurements separated by a moving planet",
        "Each point is one pair. The vertical axis shows separation after motion, estimated from nearby observations in the first program.",
        3,
    )
    for ax, target, limit in zip(
        axes[0], ["Neptune", "Uranus", "Mars"], [12, 18, 850], strict=True
    ):
        group = [r for r in rows if r["target"] == target and r["propagated_separation_arcsec"]]
        for k, c, label in [
            ("propagated_separation_arcsec", BLUE, "Linear"),
            ("quadratic_separation_arcsec", ORANGE, "Quadratic"),
        ]:
            ax.scatter(
                [float(r["separation_arcsec"]) for r in group],
                [float(r[k]) for r in group],
                c=c,
                alpha=0.75,
                s=26,
                marker="o" if c == BLUE else "^",
                label=label,
            )
        ax.set_title(
            f"{target}   ·   {len(group)} pairs", loc="left", color=INK, weight="bold", fontsize=12
        )
        ax.set_xlabel("Initial separation (arcseconds)")
        ax.set_yscale("log")
        ax.set_ylabel("After motion (arcseconds)")
        ax.set_xlim(left=0, right=max(limit / 2, ax.get_xlim()[1]))
        ax.tick_params(axis="y", which="minor", labelsize=8)
    axes[0, 0].legend(frameon=False, fontsize=9)
    fig.text(
        0.08,
        0.025,
        "Neptune and Uranus at Bordeaux and La Palma   ·   Mars at Washington and Herstmonceux   ·   Logarithmic vertical axes",
        fontsize=10,
        color=INK,
    )
    return fig


def photometry(rows):
    fig, axes = canvas(
        "Which positions carry a magnitude?",
        "Fractions label reported magnitudes over positions. The lower panels use only the reported values. Brighter objects plot higher.",
        3,
        2,
        6.95,
    )
    for col, (target, kind, labels) in enumerate(
        [
            ("Callisto", "solar_separation_deg", ["90–120°", "120–150°", "150–180°"]),
            ("Titan", "solar_separation_deg", ["90–120°", "120–150°", "150–180°"]),
            ("Mars", "phase_correction_arcsec", ["0", "0.25", "0.50", "0.75"]),
        ]
    ):
        top, bot = axes[:, col]
        group = [
            r
            for r in rows
            if r["target"] == target
            and r["grouping"] == kind
            and r["model_shift_days"] == "0"
            and (target == "Mars" or float(r["lower_edge"]) >= 90)
        ]
        x = list(range(len(group)))
        rates = [int(r["reported"]) / int(r["epochs"]) * 100 for r in group]
        mags = [float(r["median_magnitude"]) for r in group]
        top.bar(x, rates, width=0.58, color=BLUE)
        for i, r in enumerate(group):
            top.text(
                i,
                rates[i] + 4,
                r["reported"] + "/" + r["epochs"],
                fontsize=9,
                ha="center",
                color=INK,
            )
        top.set_ylim(0, 122)
        top.set_title(
            target + ("  ·  Tokyo" if target == "Mars" else "  ·  Carlsberg"),
            loc="left",
            weight="bold",
            fontsize=12,
            color=INK,
        )
        top.set_xticks(x, labels)
        bot.scatter(x, mags, s=55, color=GREEN)
        bot.margins(y=0.3)
        bot.invert_yaxis()
        bot.set_xticks(x, labels)
        bot.set_xlabel(
            "Phase correction, bin start (″)" if target == "Mars" else "Modeled separation from Sun"
        )
        for ax in top, bot:
            ax.set_xlim(-0.55, len(x) - 0.45)
    axes[0, 0].set_ylabel("Reported (%)")
    axes[1, 0].set_ylabel("Median magnitude")
    fig.text(
        0.079,
        0.022,
        "Carlsberg panels omit four positions below 90°. Tokyo uses the length of the applied correction in bins 0.25″ wide.",
        fontsize=10,
        color=INK,
    )
    return fig


def calibration(rows):
    fig, axes = canvas(
        "Mars in 2003  ·  How much does one setting matter?",
        "Each dot omits one setting and recomputes the clocks, baseline, motion and distance. The vertical line keeps all the settings.",
    )
    for ax, groups in zip(axes[0], [["calibration"], ["early", "late", "motion"]], strict=True):
        for k, color in zip(groups, [BLUE, ORANGE, GREEN], strict=False):
            values = [r for r in rows if r["exclude"] == k]
            ax.scatter(
                [float(r["distance_miles"]) / 1e6 for r in values],
                [int(r["setting"]) for r in values],
                s=35,
                color=color,
                label=k.capitalize(),
            )
        ax.axvline(float(rows[0]["distance_miles"]) / 1e6, ls="--", lw=1.1, c=INK)
        ax.set_ylabel("Omitted setting")
        ax.set_xlabel("Distance (million miles)")
        ax.invert_yaxis()
        ax.ticklabel_format(axis="x", useOffset=False)
        ax.set_title(
            "Scale calibration" if len(groups) == 1 else "Three Mars series",
            loc="left",
            color=INK,
            weight="bold",
            fontsize=12,
        )
    axes[0, 1].legend(loc="lower left", fontsize=8, frameon=True)
    fig.text(
        0.08,
        0.025,
        "The calibration panel uses a narrower distance scale. Motion refers to the following evening.",
        fontsize=10,
        color=INK,
    )
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    for draw in (publications, instruments, photometry, calibration):
        path = args.output / ("modern-followup-" + draw.__name__)
        with path.with_suffix(".csv").open(encoding="utf-8", newline="") as source:
            fig = draw(list(csv.DictReader(source)))
        fig.savefig(path.with_suffix(".png"), dpi=165)
        plt.close(fig)


if __name__ == "__main__":
    main()
