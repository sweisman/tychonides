"""Set Riccioli's table of the obliquity of the ecliptic beside the modern obliquity.

The printed values come from obliquity-history-inputs.csv beside this script,
which obliquity_select.py builds from the catalog.

    python examples/obliquity_history.py --output docs/figures

The script does three things.

1. It gives each value of the table the modern mean obliquity of its year and
   the difference between the two.
2. It fits a straight line to the values printed under an author's name, over
   the whole table and over parts of it, and compares the scatter of the same
   values about the modern obliquity with their scatter about the constant
   that Riccioli adopted.
3. It sets each of Riccioli's corrections beside the value it corrects.
4. It does the same for the table that Riccioli printed fourteen years earlier,
   in the Almagestum Novum, from obliquity-earlier-inputs.csv, and sets the
   values that both tables print for one author side by side.

The modern obliquity is Laskar's series as Meeus gives it (Astronomical
Algorithms, 1998, chapter 22). No observation or ephemeris enters. The tables
need NumPy and the figure needs Matplotlib.
"""

import argparse
import csv
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
# Coefficients of the mean obliquity in arcseconds, by powers of 10,000 Julian years from 2000.
LASKAR = [
    84381.448,
    -4680.93,
    -1.55,
    1999.25,
    -51.38,
    -249.67,
    -39.05,
    7.12,
    27.87,
    5.79,
    2.45,
]
ADOPTED = "Riccioli and Grimaldi"  # The row that carries the value Riccioli adopts.
LATER = ("obliquity-history-inputs.csv", ADOPTED)  # The table of 1665 and its adopted row.
EARLIER = ("obliquity-earlier-inputs.csv", "Riccioli")  # The table of 1651 and its adopted row.
SAMPLES = [  # Name, series, first and last astronomical year, and an author left out.
    ("Every dated value under an author's name", "author", -400, 1700, ""),
    ("Before 400", "author", -400, 400, ""),
    ("880 to 1300", "author", 880, 1300, ""),
    ("1416 to 1650", "author", 1416, 1650, ""),
    ("880 to 1650", "author", 880, 1650, ""),
    ("880 to 1650 without Thebit", "author", 880, 1650, "Thebit"),
    ("Riccioli's corrected values", "corrected", -400, 1700, ""),
]
VALUE_FIELDS = [
    "order",
    "author",
    "label",
    "series",
    "year",
    "year_basis",
    "printed",
    "printed_arcsec",
    "modern_arcsec",
    "printed_minus_modern_arcsec",
]
FIT_FIELDS = [
    "sample",
    "values",
    "first_year",
    "last_year",
    "slope_arcsec_per_century",
    "slope_error",
    "modern_slope_arcsec_per_century",
    "mean_minus_modern_arcsec",
    "scatter_about_modern_arcsec",
    "scatter_about_constant_arcsec",
    "scatter_about_line_arcsec",
]
CORRECTION_FIELDS = [
    "author",
    "year",
    "given",
    "corrected",
    "modern",
    "given_minus_modern_arcsec",
    "corrected_minus_modern_arcsec",
]
BOTH_FIELDS = [
    "author",
    "series",
    "earlier_year",
    "earlier",
    "later_year",
    "later",
    "later_minus_earlier_arcsec",
]


def read(name=LATER[0]):
    with (HERE / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def astronomical(year):
    """The year number that counts 1 BC as 0, from a year written as the table has it."""
    if year.endswith(" BC"):
        return 1 - int(year.removesuffix(" BC"))
    return int(year)


def mean_obliquity(year):
    """Mean obliquity of the ecliptic in arcseconds at the start of an astronomical year."""
    return float(np.polynomial.polynomial.polyval((year - 2000) / 10000, LASKAR))


def rms(values, reference):
    """Root mean square of the differences between values and their references."""
    return float(np.sqrt(np.mean((np.asarray(values) - np.asarray(reference)) ** 2)))


def line(years, values):
    """Least-squares line through values by year: slope per century, its error, and scatter."""
    centuries = (np.asarray(years, dtype=float) - np.mean(years)) / 100
    values = np.asarray(values, dtype=float)
    slope, level = np.polyfit(centuries, values, 1)
    residuals = values - (level + slope * centuries)
    spread = float(np.sum(centuries**2))
    freedom = len(values) - 2
    error = float(np.sqrt(np.sum(residuals**2) / freedom / spread)) if freedom > 0 else None
    return {
        "slope": float(slope),
        "error": error,
        "scatter": float(np.sqrt(np.mean(residuals**2))),
    }


def angle(arcsec):
    """An angle in arcseconds written in degrees, minutes, and seconds."""
    whole = round(arcsec)
    return f"{whole // 3600}° {whole % 3600 // 60}′ {whole % 60:02d}″"


def load(name=LATER[0]):
    """The table's rows with numerical values and astronomical years."""
    rows = []
    for row in read(name):
        printed = float(Fraction(row["value_exact"]))
        epoch = astronomical(row["year"]) if row["year"] else None
        modern = mean_obliquity(epoch) if epoch is not None else None
        rows.append({**row, "printed": printed, "epoch": epoch, "modern": modern})
    return rows


def both(earlier, later):
    """The first value that each table prints for one author in one series, side by side."""
    first = {}
    for row in later:
        first.setdefault((row["author"], row["series"]), row)
    pairs, seen = [], set()
    for row in earlier:
        key = (row["author"], row["series"])
        if key in seen or key not in first:
            continue
        seen.add(key)
        other = first[key]
        pairs.append(
            {
                "author": row["author"],
                "series": row["series"],
                "earlier_year": row["year"],
                "earlier": angle(row["printed"]),
                "later_year": other["year"],
                "later": angle(other["printed"]),
                "later_minus_earlier_arcsec": f"{other['printed'] - row['printed']:.0f}",
            }
        )
    return pairs


def study(name=LATER[0], adopted=ADOPTED):
    """Rows of the three output tables of one printed table."""
    rows = load(name)
    constant = next(row["printed"] for row in rows if row["author"] == adopted)

    values = [
        {
            "order": row["order"],
            "author": row["author"],
            "label": row["label"],
            "series": row["series"],
            "year": row["year"],
            "year_basis": row["year_basis"],
            "printed": angle(row["printed"]),
            "printed_arcsec": f"{row['printed']:.0f}",
            "modern_arcsec": "" if row["modern"] is None else f"{row['modern']:.1f}",
            "printed_minus_modern_arcsec": (
                "" if row["modern"] is None else f"{row['printed'] - row['modern']:.1f}"
            ),
        }
        for row in rows
    ]

    fits = []
    for name, series, first, last, omitted in SAMPLES:
        part = [
            row
            for row in rows
            if row["series"] == series
            and row["author"] != omitted
            and row["epoch"] is not None
            and first <= row["epoch"] <= last
        ]
        part.sort(key=lambda row: row["epoch"])
        epochs = [row["epoch"] for row in part]
        printed = [row["printed"] for row in part]
        modern = [row["modern"] for row in part]
        fit, reference = line(epochs, printed), line(epochs, modern)
        fits.append(
            {
                "sample": name,
                "values": len(part),
                "first_year": part[0]["year"],
                "last_year": part[-1]["year"],
                "slope_arcsec_per_century": f"{fit['slope']:.1f}",
                "slope_error": f"{fit['error']:.1f}",
                "modern_slope_arcsec_per_century": f"{reference['slope']:.1f}",
                "mean_minus_modern_arcsec": f"{np.mean(printed) - np.mean(modern):.1f}",
                "scatter_about_modern_arcsec": f"{rms(printed, modern):.1f}",
                "scatter_about_constant_arcsec": f"{rms(printed, constant):.1f}",
                "scatter_about_line_arcsec": f"{fit['scatter']:.1f}",
            }
        )

    given = {row["author"]: row for row in rows if row["series"] == "author"}
    corrections = [
        {
            "author": row["author"],
            "year": row["year"],
            "given": angle(given[row["author"]]["printed"]),
            "corrected": angle(row["printed"]),
            "modern": angle(row["modern"]),
            "given_minus_modern_arcsec": f"{given[row['author']]['printed'] - row['modern']:.0f}",
            "corrected_minus_modern_arcsec": f"{row['printed'] - row['modern']:.0f}",
        }
        for row in rows
        if row["series"] == "corrected"
    ]
    return values, fits, corrections


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_tables(output):
    """Write every numerical output. Needs NumPy only."""
    values, fits, corrections = study()
    write_csv(output / "obliquity-history-values.csv", VALUE_FIELDS, values)
    write_csv(output / "obliquity-history-fits.csv", FIT_FIELDS, fits)
    write_csv(output / "obliquity-history-corrections.csv", CORRECTION_FIELDS, corrections)
    earlier = study(*EARLIER)
    write_csv(output / "obliquity-history-earlier-values.csv", VALUE_FIELDS, earlier[0])
    write_csv(output / "obliquity-history-earlier-fits.csv", FIT_FIELDS, earlier[1])
    write_csv(output / "obliquity-history-earlier-corrections.csv", CORRECTION_FIELDS, earlier[2])
    pairs = both(load(EARLIER[0]), load())
    write_csv(output / "obliquity-history-both.csv", BOTH_FIELDS, pairs)
    return values, fits, corrections


def tycho_altitudes():
    """Mean year and obliquity in arcseconds from the solstice study's modern reduction."""
    from datetime import date

    import solstice_altitudes

    day_rows, _summary, obliquities, *_ = solstice_altitudes.study()
    reduced = next(row for row in obliquities if row["basis"] == "Modern corrections")
    when = [date.fromisoformat(row["julian_date"]) for row in day_rows]
    year = np.mean([day.year + (day.timetuple().tm_yday - 0.5) / 365.25 for day in when])
    return float(year), float(reduced["both_degrees"]) * 3600


def plot(plt, output):
    """The table's values by year beside the modern obliquity, whole and from 1400."""
    rows = [row for row in load() if row["epoch"] is not None]
    constant = next(row["printed"] for row in rows if row["author"] == ADOPTED)
    styles = {
        "author": ("o", "#c8553d", True, "Printed under an author's name"),
        "second": ("o", "#c8553d", False, "Second value for the same author"),
        "corrected": ("D", "#263445", False, "Riccioli's correction"),
    }
    fig, axes = plt.subplots(
        1, 2, figsize=(11.5, 4.9), layout="constrained", gridspec_kw={"width_ratios": [1.15, 1]}
    )
    for ax, (first, last, low, high) in zip(
        axes, ((-380, 1720, 27.0, 54.0), (1400, 1665, 27.6, 32.4)), strict=True
    ):
        span = np.linspace(first, last, 200)
        ax.plot(
            span,
            [(mean_obliquity(year) / 3600 - 23) * 60 for year in span],
            color="#00699a",
            lw=2,
            label="Modern obliquity",
        )
        ax.axhline((constant / 3600 - 23) * 60, color="#263445", lw=1.1, ls="--", alpha=0.7)
        for series, (marker, color, filled, name) in styles.items():
            part = [row for row in rows if row["series"] == series]
            ax.scatter(
                [row["epoch"] for row in part],
                [(row["printed"] / 3600 - 23) * 60 for row in part],
                s=36 if marker == "o" else 30,
                marker=marker,
                facecolor=color if filled else "none",
                edgecolor="white" if filled else color,
                linewidth=0.6 if filled else 1.4,
                zorder=3,
                label=name,
            )
        ax.set(xlim=(first, last), ylim=(low, high), xlabel="Year")
        ax.grid(axis="y", alpha=0.18)
        ax.spines[["top", "right"]].set_visible(False)
    whole, late = axes
    whole.set(ylabel="Obliquity above 23° (arcminutes)", title="Pytheas to Riccioli")
    late.set(title="From 1400")
    whole.legend(frameon=False, loc="upper right", fontsize=9.5)
    for ax, notes in (
        (
            whole,
            (
                (-323, 52.68, "Pytheas", 30, 0.4),
                (-229, 46.0, "Eratosthenes", 30, -1.6),
                (140, 51.33, "Ptolemy", 30, -0.5),
                (-139, 33.95, "Hipparchus", 30, -0.5),
                (390, 30.0, "Pappus", 25, -1.5),
                (880, 35.0, "al-Battānī", 20, 1.0),
                (1300, 32.0, "Prophatius", -60, 1.9),
            ),
        ),
        (
            late,
            (
                (1460, 28.0, "Peurbach and\nRegiomontanus", -52, 0.28),
                (1525, 28.5, "Copernicus", -14, -0.42),
                (1587, 31.5, "Tycho", -24, 0.16),
                (1636, 31.0, "Gassendi", -6, 0.22),
            ),
        ),
    ):
        for year, minutes, name, shift, lift in notes:
            ax.text(year + shift, minutes + lift, name, color="#263445", fontsize=9.5)
    late.text(
        1403,
        (constant / 3600 - 23) * 60 - 0.07,
        "Riccioli: 23° 30′ 20″",
        color="#263445",
        fontsize=9.5,
        va="top",
    )
    year, reduced = tycho_altitudes()
    late.scatter(
        [year],
        [(reduced / 3600 - 23) * 60],
        s=46,
        marker="s",
        facecolor="#00699a",
        edgecolor="white",
        linewidth=0.6,
        zorder=4,
    )
    late.annotate(
        "Tycho's noon altitudes with\nmodern corrections",
        xy=(year, (reduced / 3600 - 23) * 60 - 0.06),
        xytext=(1570, 28.42),
        color="#263445",
        fontsize=9.5,
        va="top",
        arrowprops={"arrowstyle": "-", "color": "#263445", "lw": 0.8},
    )
    fig.savefig(output / "obliquity-history.png", dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--tables-only", action="store_true", help="skip the figure")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    values, fits, _corrections = write_tables(args.output)
    slopes = ", ".join(f"{row['slope_arcsec_per_century']}″" for row in fits)
    print(f"{len(values)} values; slopes per century by sample: {slopes}")
    if args.tables_only:
        return
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 11, "axes.titleweight": "bold", "axes.labelcolor": "#263445"})
    plot(plt, args.output)


if __name__ == "__main__":
    main()
