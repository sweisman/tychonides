"""Check Main's final calculation and the geometry sampled in 1859.

R. Main, Memoirs of the RAS 29 (1861), 169–190, Tables II–IV and final equations.
https://articles.adsabs.harvard.edu/pdf/1861MmRAS..29..169M

The design calculation uses no measured zenith distances. The historical
calculation uses Main's own reductions, never the design illustration's scale.
"""

import argparse
import csv
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FIGURE = HERE.parent / "docs/figures/main-1859.png"
REFERENCE = 20.49552  # arcseconds, used only to illustrate the size of the displacement
# Positive right-hand sides, in the order v, x, y. Main used K = 20.4 + x.
PRINTED = [
    [486, 113.510, 201.696, 144.24],
    [113.510, 209.944, 41.550, 23.035],
    [201.696, 41.550, 243.474, 21.554],
]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def table_iv():
    """Add the four printed blocks. Series 17 was omitted by Main."""
    blocks = read("main-table-iv-sums.csv")
    keys = ["n", "na", "nb", "naa", "nab", "nbb", "nd", "nad", "nbd"]
    n, a, b, aa, ab, bb, d, ad, bd = np.sum(
        [[float(row[k]) for k in keys] for row in blocks], axis=0
    )
    return [[n, a, b, d], [a, aa, ab, ad], [b, ab, bb, bd]]


def solve(equations, fit_parallax=True):
    size = 3 if fit_parallax else 2
    rows = np.asarray(equations)[:size]
    solution = np.linalg.solve(rows[:, :size], rows[:, 3])
    return 20.4 + solution[1], solution


def design(scale=REFERENCE):
    """Fit a free annual change of the instrument zero to Main's scaled factors."""
    groups = read("main-1859-design.csv")
    days = [date.fromisoformat(r["mean_date"]) for r in groups]
    weights = np.array([int(r["observations"]) for r in groups])
    longitude = np.deg2rad([int(r["sun_deg"]) + int(r["sun_arcmin"]) / 60 for r in groups])
    signal = scale * np.array([float(r["aberration_factor"]) for r in groups])
    model = np.column_stack((np.ones(len(days)), np.cos(longitude), np.sin(longitude)))
    root = np.sqrt(weights)
    params = np.linalg.lstsq(model * root[:, None], signal * root, rcond=None)[0]
    return days, weights, signal, model @ params


def figure(days, signal, seasonal):
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt

    ink, blue, rust, grid = "#1b3446", "#086970", "#b94c26", "#d9e3e7"
    fig, (top, bottom) = plt.subplots(
        2, 1, sharex=True, figsize=(10, 6.4), gridspec_kw={"height_ratios": [2.25, 1]}
    )
    fig.subplots_adjust(left=0.105, right=0.963, top=0.79, bottom=0.13, hspace=0.36)
    fig.text(
        0.038,
        0.924,
        "Could a seasonal shift mimic aberration?",
        color=ink,
        fontsize=20,
        weight="bold",
    )
    fig.text(
        0.038,
        0.864,
        "Gamma Draconis   /   Greenwich, 1859   /   18 groups   /   Model comparison",
        fontsize=12,
        color=ink,
    )
    for ax in (top, bottom):
        ax.set_axisbelow(True)
        ax.grid(axis="y", color=grid, linewidth=0.8)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, labelsize=11, colors=ink, pad=6)
        ax.axhline(0, color=ink, linewidth=0.9)
    top.plot(
        days, signal, "o", markersize=7, zorder=3, color=blue, label="Predicted shift at 20.49552″"
    )
    top.plot(
        days, seasonal, linestyle="--", color=rust, linewidth=2.2, label="Fitted seasonal zero"
    )
    top.legend(loc="upper left", framealpha=1, edgecolor="none", fontsize=11)
    top.set(ylim=(-25, 25), yticks=range(-20, 21, 10))
    top.set_ylabel("Shift (arcsec)", color=ink, fontsize=11)
    top.set_xlim(date(1859, 1, 1), date(1860, 1, 3))
    bottom.set_title(
        "Predicted shift minus fitted seasonal zero",
        loc="left",
        color=ink,
        pad=10,
        weight="bold",
        fontsize=12,
    )
    bottom.bar(days, (signal - seasonal) * 1000, width=7, color=blue)
    bottom.set(ylim=(-32, 32), yticks=[-20, 0, 20])
    bottom.set_ylabel("Difference (mas)", color=ink, fontsize=11)
    bottom.xaxis.set_major_locator(mdates.MonthLocator(bymonthday=15))
    bottom.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    fig.text(
        0.038,
        0.026,
        "Main, Tables II–IV   •   Group mean dates   •   1 mas = 0.001 arcsecond",
        fontsize=10.5,
        color=ink,
    )
    fig.savefig(FIGURE, dpi=165, facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figure", action="store_true", help="Regenerate the study figure")
    args = parser.parse_args()
    for name, eq in (("Printed final equations", PRINTED), ("Table IV", table_iv())):
        k, (v, x, y) = solve(eq)
        print(f"{name}: v={v:.6f}, x={x:.6f}, y={y:.6f}, K={k:.6f} arcsec")
        print(f"  With parallax fixed at zero: K={solve(eq, False)[0]:.6f} arcsec")
    days, weights, signal, seasonal = design()
    print(
        f"1859: {sum(weights)} observations, {len(days)} groups, span {np.ptp(signal):.6f} arcsec"
    )
    rms = np.sqrt(np.average((signal - seasonal) ** 2, weights=weights))
    print(f"Weighted RMS difference {rms:.6f} arcsec")
    # Main, Table I, June 16 through July 1, 1859. Keep Table IV unchanged.
    mean = sum([99.63, 99.77, 101.37, 103.52, 103.25, 104.75]) / 6
    print(f"Mean of Table I readings for group 96: {mean:.6f} arcsec")
    if args.figure:
        figure(days, signal, seasonal)


if __name__ == "__main__":
    main()
