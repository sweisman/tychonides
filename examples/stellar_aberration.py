"""Test annual aberration in repeated Hven meridian altitudes at different solar longitudes."""

import argparse
import math
import sqlite3
from collections import defaultdict
from contextlib import closing
from datetime import date
from pathlib import Path

import numpy as np
from scipy.stats import t as student_t

import meridian_stars as meridian
import star_log_extensions as logs
from solar_theory import approximate_longitude
from stellar_catalogs import HERE, HIP, read, write
from zero_point_extensions import hip_j2000

K = meridian.base.ABERRATION * meridian.base.ARCSECONDS
# These review labels identify one instrument type and qualify which instrument.
# "sextant", "quadrant", "steel instrument" and pooled readings are ambiguous.
INSTRUMENTS = {
    "revolving quadrant",
    "Tychonic quadrant",
    "mural quadrant",
    "steel quadrant",
    "new sextant",
    "old sextant",
    "least quadrant",
    "lesser portable quadrant",
    "lesser azimuthal quadrant",
    "least portable quadrant",
}


def group(row):
    return row["hip"], row["instrument"], row["culmination"]


def select(db=None):
    places = {r["hip"]: hip_j2000(r) for r in read(HIP)}
    reviewed = list(logs.meridians(places))
    rows, by_group = [], defaultdict(list)
    for r in reviewed:
        if r["kind"] != "altitude" or r["declination_from_altitude"] is None:
            continue
        if r["instrument"] not in INSTRUMENTS:
            continue
        if db is not None:
            source = db.execute(
                "SELECT volume,printed_page,role,quantity,status,value_exact FROM catalogue WHERE id=?",
                (r["id"],),
            ).fetchone()
            if (
                source is None
                or source[:2] != (int(r["volume"]), int(r["page"]))
                or source[2] not in ("recorded_reading", "repeated_reading")
                or source[3:] != ("altitude", "exact", r["arcseconds"])
            ):
                raise ValueError(f"Catalog altitude changed for {r['id']}")
        jd = logs.jd_ut(date.fromisoformat(r["date"]), 12)
        crossing = r["culmination"] or "upper"  # logs.meridians already checked visibility.
        dec0 = meridian.declination(places[r["hip"]], jd, aberration=False)
        _, altitude0 = meridian.crossing(dec0, crossing)
        _, altitude1 = meridian.crossing(r["modern_declination"], crossing)
        star_alt = logs.angles(r)
        refraction = meridian.modern_refraction(star_alt)
        solar_lon = approximate_longitude(jd) % 360
        row = {k: r[k] for k in ("id", "volume", "page", "date", "hip", "instrument", "arcseconds")}
        row.update(
            culmination=crossing,
            solar_longitude_deg=solar_lon,
            airless_without_aberration_deg=altitude0,
            refraction_arcsec=refraction,
            factor=(altitude1 - altitude0) * 3600 / K,
            residual_without_aberration_arcsec=(star_alt - altitude0) * 3600 - refraction,
        )
        rows.append(row)
        by_group[group(row)].append(solar_lon)
    spans = {
        k: max(abs((a - b + 180) % 360 - 180) for a in v for b in v) for k, v in by_group.items()
    }
    for row in rows:
        row["max_phase_separation_deg"] = spans[group(row)]
    return rows


def nights(rows, cutoff):
    groups = defaultdict(list)
    for r in rows:
        if r["max_phase_separation_deg"] >= cutoff:
            groups[group(r), r["date"]].append(r)
    samples = []
    for (_, day), rs in sorted(groups.items()):
        base = {
            k: rs[0][k]
            for k in ("date", "hip", "instrument", "culmination", "solar_longitude_deg", "factor")
        }
        for k in ("refraction_arcsec", "residual_without_aberration_arcsec"):
            base[k] = np.mean([r[k] for r in rs])
        samples.append(dict(base, year=day[:4], ids=" ".join(r["id"] for r in rs)))
    return samples


def indicators(labels):
    values = sorted(set(labels))
    return np.array([[k == value for value in values] for k in labels], dtype=float)


def design(samples, model):
    group_labels = [group(r) for r in samples]
    matrix = indicators(group_labels)
    years = [r["year"] for r in samples]
    if model == "group year and season":
        matrix = indicators(list(zip(group_labels, years, strict=True)))
    if model in ("year", "year and season", "year and seasonal air"):
        matrix = np.column_stack((matrix, indicators(years)))
    phase = np.radians([r["solar_longitude_deg"] for r in samples])
    if model in (
        "season",
        "year and season",
        "year and seasonal air",
        "instrument seasons",
        "group year and season",
    ):
        harmonics = np.column_stack((np.sin(phase), np.cos(phase)))
        if model == "year and seasonal air":
            # A fractional refraction error at each date scales with the star's refraction.
            harmonics *= np.array([r["refraction_arcsec"] for r in samples])[:, None]
        if model == "instrument seasons":
            equipment = indicators([r["instrument"] for r in samples])
            harmonics = np.column_stack(
                (harmonics[:, [0]] * equipment, harmonics[:, [1]] * equipment)
            )
        matrix = np.column_stack((matrix, harmonics))
    return matrix


def slope(matrix, x, y):
    coef, _, rank, _ = np.linalg.lstsq(matrix, np.column_stack((x, y)), rcond=None)
    dx, dy = (np.column_stack((x, y)) - matrix @ coef).T
    ss = float(dx @ dx)
    if ss < 1e-14:
        raise ValueError("Aberration is indistinguishable from the fitted offsets.")
    k = float(dx @ dy / ss)
    return k, dy - k * dx, ss, rank


def fit(samples, model):
    """Remove calibration terms from both columns, then omit whole dates for the uncertainty."""
    matrix = design(samples, model)
    x = np.array([r["factor"] for r in samples])
    y = np.array([r["residual_without_aberration_arcsec"] for r in samples])
    k, residual, ss, rank = slope(matrix, x, y)
    dates = np.array([r["date"] for r in samples])
    n = len(x)
    n_dates = len(set(dates))
    df = n - rank - 1
    deleted = []
    for d in sorted(set(dates)):
        keep = dates != d
        deleted.append(slope(matrix[keep], x[keep], y[keep])[0])
    se = float(np.std(deleted)) * math.sqrt(n_dates - 1)
    margin = student_t.ppf(0.975, n_dates - 1) * se
    return dict(
        star_instrument_nights=n,
        dates=n_dates,
        group_count=len(set(group(r) for r in samples)),
        nuisance_rank=int(rank),
        residual_df=int(df),
        information=ss,
        fitted_k_arcsec=k,
        date_jackknife_se_arcsec=se,
        lower95_arcsec=k - margin,
        upper95_arcsec=k + margin,
        omit_one_date_min_arcsec=min(deleted),
        omit_one_date_max_arcsec=max(deleted),
        scatter_arcsec=math.sqrt(float(residual @ residual) / df),
    )


def study(db=None):
    rows = select(db)
    main = nights(rows, 90)
    results = []
    for name, problem, model in (
        ("quarter orbit", main, "offsets"),
        ("quarter orbit with year shifts", main, "year"),
        ("quarter orbit with seasonal zero", main, "season"),
        ("quarter orbit with year and seasonal zero", main, "year and season"),
        ("quarter orbit with year and seasonal refraction", main, "year and seasonal air"),
        ("quarter orbit with separate instrument seasons", main, "instrument seasons"),
        (
            "quarter orbit with separate series years and seasonal zero",
            main,
            "group year and season",
        ),
        ("sixth orbit", nights(rows, 60), "offsets"),
        ("Spica only", [r for r in main if r["hip"] == "65474"], "offsets"),
        ("Regulus only", [r for r in main if r["hip"] == "49669"], "offsets"),
    ):
        results.append(dict(case=name, model=model, **fit(problem, model)))
    pairs = []
    for day, hip in sorted({(r["date"], r["hip"]) for r in main}):
        records = [r for r in main if (r["date"], r["hip"]) == (day, hip)]
        for i, a in enumerate(records):
            for b in records[i + 1 :]:
                pairs.append(
                    dict(
                        date=day,
                        hip=hip,
                        first_instrument=a["instrument"],
                        second_instrument=b["instrument"],
                        first_ids=a["ids"],
                        second_ids=b["ids"],
                        difference_arcsec=a["residual_without_aberration_arcsec"]
                        - b["residual_without_aberration_arcsec"],
                    )
                )
    return rows, results, pairs


def plot(path, fits):
    import matplotlib.pyplot as plt

    labels = (
        "Constant offsets",
        "Offsets and year shifts",
        "Seasonal zero",
        "Year and seasonal zero",
        "Year and seasonal air",
        "Instrument seasons",
    )
    fig, ax = plt.subplots(figsize=(8.7, 3.8), layout="constrained")
    for i, row in enumerate(fits[: len(labels)]):
        value = row["fitted_k_arcsec"]
        ax.errorbar(
            value,
            i,
            xerr=[[value - row["lower95_arcsec"]], [row["upper95_arcsec"] - value]],
            fmt="o",
            color="#00699a",
            capsize=3,
        )
    ax.axvline(0, color="0.45", linewidth=0.8)
    ax.axvline(K, label="Modern reference (20.5″)", color="#aa5637", linestyle="--")
    ax.set(
        yticks=range(len(labels)),
        yticklabels=labels,
        xlabel="Fitted constant of annual aberration (arcseconds)",
    )
    ax.invert_yaxis()
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1))
    fig.savefig(path, dpi=160)
    plt.close(fig)


def write_tables(output, db=None, figure=False):
    output.mkdir(parents=True, exist_ok=True)
    tables = study(db)
    for name, rows in zip(("rows", "fits", "instrument-pairs"), tables, strict=True):
        write(
            output / f"stellar-aberration-{name}.csv",
            [
                {
                    k: (f"{v:.7f}" if isinstance(v, (float, np.floating)) else v)
                    for k, v in row.items()
                }
                for row in rows
            ],
        )
    if figure:
        plot(output / "stellar-aberration.png", tables[1])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE.parent / "docs" / "figures")
    parser.add_argument("--catalog", type=Path)
    parser.add_argument("--figure", action="store_true")
    args = parser.parse_args()
    if args.catalog:
        with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            write_tables(args.output, db, args.figure)
    else:
        write_tables(args.output, figure=args.figure)
