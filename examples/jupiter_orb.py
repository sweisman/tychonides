"""Reconstruct Jupiter worksheet places and test the annual displacement in two scales."""

import csv
from collections import Counter
from datetime import date
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
import solar_theory as solar
from planetary_checks import ra_offset
from reading_series import records, run

DEG = np.pi / 180
SEC = DEG / 3600
EPOCH = solar.mm.jd_ut(date(1593, 1, 1), 12)
SCALES = {"575": 575 / 3990, "1150": 1150 / 3990}
BASE = Path(__file__).parent


def read(filename):
    with (BASE / filename).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def seconds(s):
    d, m, t = map(int, s.lstrip("-").split(":"))
    return (-1 if s.startswith("-") else 1) * (3600 * d + 60 * m + t)


def rotate(ra, dec, eps=84690):
    a, d, e = np.array([ra, dec, eps]) * SEC
    x, y, z = np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)
    lon = np.arctan2(y * np.cos(e) + z * np.sin(e), x) % (2 * np.pi)
    lat = np.arcsin(z * np.cos(e) - y * np.sin(e))
    return lon / SEC, lat / SEC


def worksheets():
    result = []
    for r in read("jupiter-worksheets.csv"):
        a, d, l, b = (seconds(r[k + "_dms"]) for k in ("ra", "dec", "longitude", "latitude"))
        lng, lat = rotate(a, d)
        result.append(
            dict(
                **r,
                ra=a,
                dec=d,
                longitude=l,
                latitude=b,
                computed_lon_arcsec=round(lng, 2),
                computed_lat_arcsec=round(lat, 2),
                delta_lon_arcsec=round(lng - l, 2),
                delta_lat_arcsec=round(lat - b, 2),
                abs_lat_difference_arcsec=round(abs(lat) - abs(b), 2),
                jd_ut=round(
                    solar.mm.jd_ut(date.fromisoformat(r["date"]), float(r["local_hour_approx"])), 7
                ),
            )
        )
    return result


def star_tests(places):
    # Star positions and east (+1) or west (-1) branch, as used on each sheet.
    reg = ("Regulus", "146:36:10", "13:56:30", 1)
    vir = ("Navel of Virgo", "198:24:30", "1:32:00", -1)
    oct_m = ("Markab", "341:10:35", "13:03:20", 1)
    oct_a = ("Aldebaran", "63:13:15", "15:37:45", -1)
    horn = ("Northern horn", "75:12:10", "28:11:40", -1)
    end = ("End of wing", "358:11:00", "12:56:40", 1)
    mark = ("Markab", "341:10:40", "13:03:30", 1)
    ald = ("Aldebaran", "63:13:00", "15:38:00", -1)
    trials = [
        (0, reg, "49:04:20", "192:45:53"),
        (1, reg, "48:32:30", "192:16:25"),
        (1, vir, "7:58:50", "192:14:13"),
        (14, oct_m, "51:42:30", "34:16:10"),
        (14, oct_a, "28:15:30", "34:17:35"),
        (15, end, "35:13:00", "34:17:24"),
        (15, horn, "41:21:30", "34:15:40"),
        (16, ("Markab", "341:12:00", "13:03:20", 1), "50:50:00", "33:20:45"),
        (16, oct_a, "29:14:00", "33:20:10"),
        (17, horn, "42:17:00", "33:20:10"),
        (20, mark, "47:01:30", "29:14:01"),
        (20, ald, "33:25:30", "29:14:07"),
        (21, mark, "46:53:30", "29:05:30"),
        (21, ald, "33:36:00", "29:03:40"),
        (22, mark, "46:51:10", "29:03:00"),
        (22, ald, "33:36:00", "29:03:40"),
        (23, mark, "46:56:30", "29:09:30"),
        (23, ald, "33:28:20", "29:10:00"),
    ]
    out = []
    for i, (star, alpha, delta, branch), dist, printed in trials:
        r = places[i]
        variants = [("worksheet", 0, 0)]
        if i == 20:
            variants.append(("upper declination", 30, 0))
        if i == 21 and branch == 1:
            variants.append(("shorten by 2 arcmin", 0, -120))
        if i == 22 and branch == 1:
            variants.extend([("individual setting", 0, 10), ("possible reading of setting", 0, 70)])
        for trial, dd, ds in variants:
            p, d = seconds(dist) + ds, r["dec"] + dd
            offset = ra_offset(p, d, seconds(delta))
            a = (seconds(alpha) + branch * offset) % (360 * 3600)
            lon, lat = rotate(a, d)
            out.append(
                dict(
                    date=r["date"],
                    page=r["page"],
                    hour=r["local_hour_approx"],
                    star=star,
                    trial=trial,
                    distance_arcsec=p,
                    star_ra=seconds(alpha),
                    star_dec=seconds(delta),
                    planet_dec=d,
                    branch=branch,
                    offset_arcsec=round(offset, 2),
                    computed_ra=round(a, 2),
                    printed_ra=seconds(printed),
                    delta_ra_arcsec=round(a - seconds(printed), 2),
                    adopted_or_mid_ra=r["ra"],
                    delta_from_common_arcsec=round(a - r["ra"], 2),
                    delta_lon_arcsec=round(lon - r["longitude"], 2),
                    delta_lat_arcsec=round(lat - r["latitude"], 2),
                )
            )
    return out


def rates(places):
    out = []
    # 1590, XII p.43. Compare endpoints at distinct hours. No isolated parallax given.
    for label, end, elapsed in [
        ("March 25 opposition", 192 * 3600 + 2420, 96 - 12 - 20 / 60 + 6 + 46 / 60),
        ("March 25 observation", places[1]["longitude"], 96 - 12 - 20 / 60 + 9 + 50 / 60),
    ]:
        rate = (places[0]["longitude"] - end) * 24 / elapsed
        out.append(
            dict(
                pair=label,
                elapsed_hours=round(elapsed, 4),
                retrograde_arcsec_day=round(rate, 3),
                change_over_184_min_arcsec=round(rate * 184 / 1440, 2),
            )
        )
    for x, y in [(14, 16), (15, 17)]:
        a, b = places[x], places[y]
        for hours in (168, (b["jd_ut"] - a["jd_ut"]) * 24):
            speed = (a["longitude"] - b["longitude"]) * 24 / hours
            delay = 5952 * 86400 / (3548 + speed)
            out.append(
                dict(
                    pair=f"October 15 to 22 at {a['local_hour_approx']}",
                    elapsed_hours=round(hours, 4),
                    retrograde_arcsec_day=round(speed, 3),
                    opposition_after_seconds=round(delay, 2),
                    delay_vs_worksheet_rate_seconds=round(delay - 5952 * 86400 / 4043, 2),
                )
            )
    return out


def screen(db):
    chosen = {
        r["id"]: r
        for r in read("four-planet-log.csv")
        if r["planet"] == "Jupiter"
        and r["source"] == "tycho-oo-12"
        and r["quantity"] == "ecliptic_longitude"
        and r["role"] == "reduction"
    }
    excluded = {r["id"]: r for r in read("four-planet-excluded.csv")}
    result = []
    for r in records(
        db,
        12,
        (1, 500),
        "a.subject='Jupiter' AND a.quantity='ecliptic_longitude' AND a.role='reduction'",
    ):
        uid = r["id"]
        if uid in chosen:
            c = chosen.pop(uid)
            if c["expression"].split() != r["x"].split():
                raise ValueError(uid)
            result.append(
                dict(
                    id=uid,
                    page=r["page"],
                    date=c["julian_date"],
                    expression=r["x"],
                    status="included",
                    time_basis=c["time_basis"],
                    jd_ut=c["jd_ut"],
                    degrees=c["degrees_exact"],
                    weight=c["date_weight"],
                )
            )
        else:
            c = excluded[uid]
            result.append(
                dict(
                    id=uid,
                    page=r["page"],
                    date=c["julian_date"],
                    expression=r["x"],
                    status=c["reason"],
                )
            )
    if chosen or len(result) != 62:
        raise ValueError("Reconcile XII with the released series")
    return result


def sample(ledger, places):
    checks = [r for r in places if r["date"].startswith("1596")]
    n = Counter(r["date"] for r in checks)
    return [
        dict(
            id=r["id"],
            date=r["date"],
            page=r["page"],
            jd_ut=float(r["jd_ut"]),
            degrees=float(Fraction(r["degrees"])),
            weight=float(Fraction(r["weight"])),
            sample="fit",
        )
        for r in ledger
        if r["status"] == "included"
    ] + [
        dict(
            id=f"XIII-{r['date']}-{r['local_hour_approx']}",
            date=r["date"],
            page=r["page"],
            jd_ut=r["jd_ut"],
            degrees=r["longitude"] / 3600,
            weight=1 / n[r["date"]],
            sample="test",
        )
        for r in checks
    ]


def sun_terms(sun, jd):
    return np.exp(
        1j * (sun.mean_at_start + sun.rate * (jd - sun.start))
    ), sun.eccentricity * np.exp(1j * sun.apogee)


def difference(a, b):
    return np.angle(a / b) * 60 / DEG


def geometry(sun, rows):
    result = []
    for r in rows:
        m, offset = sun_terms(sun, r["jd_ut"])
        sight = np.exp(1j * r["degrees"] * DEG)
        for name, k in SCALES.items():
            # Solve for the primary along the positive line of sight under a circular Sun.
            p = sight * np.exp(-1j * np.arcsin((k * m / sight).imag))
            start = p + k * m
            turned = p + k * (m + offset) / abs(m + offset)
            full = p + k * (m + offset)
            result.append(
                dict(
                    **r,
                    scale=name,
                    mean_sun_from_perigee_deg=round(difference(m, -offset) / 60, 4),
                    solar_elongation_deg=round(abs(difference(sight, m + offset)) / 60, 4),
                    primary_deg=round(np.angle(p, deg=True) % 360, 6),
                    annual_arcmin=round(difference(start, p), 4),
                    direction_arcmin=round(difference(turned, start), 4),
                    radius_arcmin=round(difference(full, turned), 4),
                    combined_arcmin=round(difference(full, start), 4),
                )
            )
    return result


def vector(t, params, compound):
    phase, rate, x, y, _k = params
    u = np.exp(1j * (phase + rate * t))
    b = x + 1j * y
    return u + b - (np.conj(b) * u * u / 3 if compound else 0)


def solve(sun, rows, *, scales=SCALES):
    jd = np.array([r["jd_ut"] for r in rows])
    t = (jd - EPOCH) / 365.25
    observed = np.exp(1j * np.array([r["degrees"] for r in rows]) * DEG)
    weights = np.array([r["weight"] for r in rows])
    fit = np.array([r["sample"] == "fit" for r in rows])
    m, offset = sun_terms(sun, jd)

    def rms(y, mask):
        return round(np.sqrt(np.average(y[mask] ** 2, weights=weights[mask])), 4)

    summaries, values = [], []
    for compound in (False, True):
        for scale, fixed in {**scales, "free": None}.items():
            if not compound and fixed:
                continue
            # Initialize with a straight line through unwrapped XII places, in date order.
            order = np.flatnonzero(fit)[np.argsort(t[fit])]
            rate, phase = np.polyfit(t[order], np.unwrap(np.angle(observed[order])), 1)
            initial = [phase, rate, 0.0, 0.0]
            if fixed is None:
                initial.append(0.2)
            for eccentric in (False, True):
                solar_path = m + (offset if eccentric else 0)

                def complete(p, fixed=fixed):
                    return np.r_[p, fixed] if fixed else p

                def resid(p, complete=complete, compound=compound, solar_path=solar_path):
                    pars = complete(p)
                    calc = vector(t[fit], pars, compound) + pars[-1] * solar_path[fit]
                    return np.sqrt(weights[fit]) * np.angle(calc / observed[fit])

                opt = least_squares(resid, initial, gtol=1e-12, ftol=1e-12, xtol=1e-12)
                pars = complete(opt.x)
                a, w, x, y, k = pars
                if not opt.success or not 0 < k < 1 or not 0 < w < np.pi:
                    raise ValueError(opt.message)
                body = vector(t, pars, compound)
                pred = body + k * solar_path
                residual = difference(pred, observed)
                excursions = []
                for shift in (-0.25, 0.25):
                    shifted = vector(t + shift / 365.25, pars, compound)
                    shifted += k * (
                        m * np.exp(1j * sun.rate * shift) + (offset if eccentric else 0)
                    )
                    excursions.append(abs(difference(shifted, pred)))
                excursion = np.maximum(*excursions)
                names = dict(
                    path="compound" if compound else "translated",
                    scale=scale,
                    sun="eccentric" if eccentric else "circular",
                )
                summaries.append(
                    dict(
                        **names,
                        epoch_deg=round(a / DEG % 360, 6),
                        deg_per_year=round(w / DEG, 6),
                        x=round(x, 8),
                        y=round(y, 8),
                        k=round(k, 8),
                        fit_rms_arcmin=rms(residual, fit),
                        test_rms_arcmin=rms(residual, ~fit),
                        max_test_clock_shift_arcmin=round(max(excursion[~fit]), 3),
                    )
                )
                for i, r in enumerate(rows):
                    values.append(
                        dict(
                            **names,
                            **r,
                            predicted_deg=round(np.angle(pred[i], deg=True) % 360, 7),
                            residual_arcmin=round(residual[i], 5),
                            shift_6h_arcmin=round(excursion[i], 4),
                            switch_at_fixed_body_arcmin=round(
                                difference(body[i] + k * (m[i] + offset), body[i] + k * m[i]), 4
                            ),
                        )
                    )
    return summaries, values


def study(db):
    """Can the XII positions separate the annual orbit from Jupiter's own circles?"""
    eq, items = solar.inputs()
    sun = solar.Model(items, eq)
    places = worksheets()
    ledger = screen(db)
    rows = sample(ledger, places)
    models, values = solve(sun, rows)
    # A shift of all nominal fit times together is a sensitivity test, not a new clock convention.
    nominal = {r["id"] for r in ledger if r.get("time_basis") == "nominal noon"}
    runs = []
    for hours in (-6, 0, 6, 12):
        trial = [dict(r, jd_ut=r["jd_ut"] + hours / 24) if r["id"] in nominal else r for r in rows]
        for result in solve(sun, trial)[0] if hours else models:
            if result["path"] == "compound" and result["scale"] == "free":
                runs.append(dict(nominal_shift_hours=hours, shifted_rows=len(nominal), **result))
    return {
        "jupiter-clocks": runs,
        "jupiter-rotation": places,
        "jupiter-stars": star_tests(places),
        "jupiter-rates": rates(places),
        "jupiter-screen": ledger,
        "jupiter-displacement": geometry(sun, rows),
        "jupiter-models": models,
        "jupiter-forecasts": values,
    }


def plot(tables, output):
    import matplotlib.pyplot as plt
    from matplotlib.dates import DateFormatter

    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5), layout="constrained")
    for scale, marker, col in [("575", "o", "#176486"), ("1150", "^", "#b75226")]:
        rows = [r for r in tables["jupiter-displacement"] if r["scale"] == scale]
        for trial in ["fit", "test"]:
            pts = [r for r in rows if r["sample"] == trial]
            left.scatter(
                [p["mean_sun_from_perigee_deg"] for p in pts],
                [p["combined_arcmin"] for p in pts],
                marker=marker,
                edgecolors=col,
                facecolors=col if trial == "fit" else "white",
                s=42,
                label=f"{scale} / 3990, " + ("XII" if trial == "fit" else "XIII"),
            )
    left.axvline(0, ls=":", color="0.45")
    left.set(
        xlabel="Mean solar angle from perigee (degrees)",
        ylabel="Change of longitude (arcmin)",
        title="Add the solar eccentricity at fixed Jupiter",
        xticks=range(-180, 181, 60),
    )
    left.legend(fontsize=9, ncols=2, loc="lower center", bbox_to_anchor=(0.5, -0.34))
    for model, shape, tone, caption in [
        ("circular", "o", "#176486", "Circular Sun"),
        ("eccentric", "^", "#b75226", "Eccentric Sun"),
    ]:
        pts = [
            r
            for r in tables["jupiter-forecasts"]
            if r["path"] == "compound"
            and r["scale"] == "free"
            and r["sample"] == "test"
            and r["sun"] == model
        ]
        right.scatter(
            [date.fromisoformat(p["date"]) for p in pts],
            [p["residual_arcmin"] for p in pts],
            color=tone,
            marker=shape,
            s=40,
            label=caption,
        )
    right.set(
        xlabel="1596 (Julian month)",
        ylabel="Forecast minus worksheet (arcmin)",
        title="Predict a new year after fitting 1590–95",
    )
    right.xaxis.set_major_formatter(DateFormatter("%b"))
    right.legend(fontsize=9, ncols=2, loc="lower center", bbox_to_anchor=(0.5, -0.27))
    for ax in (left, right):
        ax.axhline(0, lw=0.9, color="0.45")
        ax.grid(True, axis="y", alpha=0.2)
        ax.spines[["top", "right"]].set_visible(False)
    right.set_xlim(date(1596, 1, 1), date(1596, 12, 31))
    fig.savefig(output / "jupiter-orb.png", dpi=145, bbox_inches="tight")
    plt.close(fig)

    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.6), layout="constrained")
    for ax, month in [(left, "1596-10"), (right, "1596-12")]:
        rows = [r for r in tables["jupiter-stars"] if r["date"].startswith(month)]
        keys = list(dict.fromkeys((r["date"], r["hour"]) for r in rows))
        stars = list(dict.fromkeys(r["star"] for r in rows))
        for star, col, shape in zip(
            stars, ["#166484", "#ab4521", "#695292", "#44803a"], ["o", "^", "s", "D"], strict=False
        ):
            group = [r for r in rows if r["star"] == star and r["trial"] == "worksheet"]
            ax.scatter(
                [r["delta_from_common_arcsec"] for r in group],
                [keys.index((r["date"], r["hour"])) for r in group],
                label=star,
                color=col,
                s=66,
                marker=shape,
            )
        ax.set_yticks(
            range(len(keys)),
            [
                d[8:] + (" early" if i % 2 == 0 else " late") if month.endswith("10") else d[8:]
                for i, (d, _) in enumerate(keys)
            ],
        )
        ax.axvline(0, color=".45", ls=":")
        ax.grid(axis="y", alpha=0.3)
        ax.set(
            ylim=(3.6, -0.6), xlim=(-105, 105), xlabel="Right ascension minus common place (arcsec)"
        )
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_title("October 1596" if ax is left else "December 1596")
    shortened = next(r for r in tables["jupiter-stars"] if r["trial"] == "shorten by 2 arcmin")
    right.scatter(
        [shortened["delta_from_common_arcsec"]],
        [1],
        marker="o",
        edgecolor="#166484",
        facecolor="white",
        s=65,
        label="Markab, distance shortened 2′",
    )
    for ax in (left, right):
        ax.legend(
            loc="upper center",
            bbox_to_anchor=(0.5, -0.20),
            ncols=2 if ax is left else 1,
            fontsize=9,
        )
    fig.savefig(output / "jupiter-stars.png", dpi=145, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    run(study, plot)
