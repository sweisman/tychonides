"""Reconstruct refraction using recorded sights and test for hidden parallax.

Angles are in arcseconds except bearings and heights (degrees). No ephemeris.
"""

import argparse
from pathlib import Path
import numpy as np

import optical_scale as optical
import refraction_logs as rl
import refraction_solstice as sol
import refraction_tables as rt
from optical_scale import dm, log, sky


def spica_bands(rows):
    for low, high in rl.BANDS:
        if low < 4:
            continue
        group = [r for r in rows if low <= r["height"] < high]
        yield dict(
            low=low,
            high=high,
            count=len(group),
            mornings=len({r["day"] for r in group}),
            height=np.mean([r["height"] for r in group]),
            lift=np.mean([r["lift"] for r in group]),
        )


def empirical_law(rows, stars):
    """Interpolate measured bands and retain the same table anchors for every fold."""
    bands = list(spica_bands(rows))
    if any(not b["count"] for b in bands):
        raise ValueError("A Spica band has no training observations")
    x = [3, *[b["height"] for b in bands], 19]
    y = [stars(3), *[b["lift"] for b in bands], stars(19)]

    def empirical(height):
        if not 3 < height < 19:
            return stars(height)
        return float(np.interp(height, x, y))

    return empirical


def models():
    sun, stars = rl.printed_tables()
    flam = dm.flamsteed_table(dm.read_table())
    h, lift = [], []
    for r in sky.read("refraction-logs-table.csv"):
        height = float(r["altitude_degrees"])
        component = rl.exact(r, "declination_arcseconds_exact") * 3600
        h.append(height)
        lift.append(rl.vertical(height, rl.LOG_DECLINATION, component))

    # Match the stellar table at 0 and 16 degrees. No extrapolation of Spica.
    def spica_law(height):
        if height >= 16 or height <= 0:
            return stars(height)
        return float(np.interp(height, [0, *h, 16], [stars(0), *lift, stars(16)]))

    empirical = empirical_law(list(spica()), stars)

    def atmosphere(state):
        return lambda height: float(rt.bennett(height, *state))

    common = {
        "none": lambda h: 0.0,
        "Tycho": stars,
        "Spica": spica_law,
        "readings": empirical,
        "Flamsteed": flam,
        "Bennett": atmosphere(rt.STANDARD),
        "warm": atmosphere(rt.WARM),
        "cold": atmosphere(rt.COLD),
    }
    return {name: (fn, fn) for name, fn in common.items()} | {
        "solar": (sun, stars),
        "midpoint": (lambda h: (sun(h) + stars(h)) / 2, stars),
    }


def spica():
    for row in sky.read("refraction-logs-spica.csv"):
        h = rl.exact(row, "altitude_arcseconds_exact")
        decl = rl.exact(row, "declination_arcseconds_exact")
        if h is None or decl is None or row["qualified"] == "row" or not 4 <= h < 18:
            continue
        observed = (-decl - rl.LOG_DECLINATION) * 3600
        yield dict(
            event=row["event_id"],
            day=row["julian_date"],
            height=h,
            observed=observed,
            lift=rl.vertical(h, rl.LOG_DECLINATION, observed),
        )


def rms(v):
    return float(np.sqrt(np.mean(np.square(v))))


def spica_tests(rows, laws):
    days = np.array([r["day"] for r in rows])
    groups = [days == day for day in sorted(set(days))]

    def center(a):
        out = a.copy()
        for group in groups:
            out[group] -= np.mean(a[group])
        return out

    observed = np.array([r["observed"] for r in rows])
    for name, (law, _) in laws.items():
        expected = np.array(
            [
                rl.declination_component(r["height"], rl.LOG_DECLINATION, law(r["height"]))
                for r in rows
            ]
        )
        difference = observed - expected
        x = center(expected)
        y = center(observed)

        # Reject a constant predictor. The comparison is on the measured axis.
        def slope(keep, x=x, y=y):
            return x[keep] @ y[keep] / (x[keep] @ x[keep]) if np.linalg.norm(x[keep]) > 1e-6 else ""

        omitted = [slope(~group) for group in groups]
        yield dict(
            law=name,
            count=len(rows),
            mornings=len(groups),
            mean=np.mean(difference),
            rms=rms(difference),
            centered_rms=rms(center(difference)),
            multiplier=slope(slice(None)),
            omit_low=min(omitted),
            omit_high=max(omitted),
        )


def june():
    data = sol.read_inputs()
    pole = np.deg2rad(sol.POLE)
    solar, stars = rl.printed_tables()
    flam = dm.flamsteed_table(dm.read_table())
    for name, rows in data.items():
        if not name.startswith("Log June") or name.endswith(" noon"):
            continue
        noon = data[name.rsplit(" ", 1)[0] + " noon"][1]
        h0 = sol.degrees(noon, "altitude")
        for number, row in rows.items():
            if "altitude" not in row:
                continue
            h = sol.degrees(row, "altitude")
            for field in ("azimuth", "first_declination", "second_declination"):
                if field not in row:
                    continue
                reading = sol.degrees(row, field)
                az = (
                    reading
                    if field == "azimuth"
                    else rl.azimuth_from_declination(h, reading, pole=pole)
                )

                def reconstruct(p, high=0, h0=h0, az=az, h=h):
                    decl = h0 + sol.POLE - 90 + (rt.altitude_parallax(h0, p) - high) / 3600
                    alt = rl.altitude_from_azimuth(az, decl, pole=pole)
                    return rl.lifted(h, alt, p)

                fields = dict(
                    series=name,
                    row=number,
                    method=field,
                    height=h,
                    bearing=az,
                    id=row[field]["quantity_id"],
                    altitude_id=row["altitude"]["quantity_id"],
                    noon_id=noon["altitude"]["quantity_id"],
                    tycho=reconstruct(rl.TYCHO_SOLAR_PARALLAX),
                    solar=solar(h),
                    stellar=stars(h),
                    Flamsteed=flam(h),
                    Bennett=float(rt.bennett(h)),
                )
                for p in (0, 10, 180):
                    fields[f"p{p}"] = reconstruct(p)
                    fields[f"flam_noon_p{p}"] = reconstruct(p, flam(h0))
                    fields[f"modern_noon_p{p}"] = reconstruct(p, rt.bennett(h0))
                yield fields


def free_air(y, trend, signal, air, p):
    """Vary the differential refraction already projected into the observed angle."""
    matrix = np.column_stack([trend, signal, air])
    joint, _, rank, _ = np.linalg.lstsq(matrix, y, rcond=None)
    if rank != matrix.shape[1]:
        raise ValueError("Refraction and parallax are inseparable")
    fixed = np.column_stack([trend, air])
    coef = np.linalg.lstsq(fixed, y - p * signal, rcond=None)[0]

    def remove(column):
        return column - trend @ np.linalg.lstsq(trend, column, rcond=None)[0]

    u, v = remove(signal), remove(air)
    return dict(
        assumed=p,
        multiplier=coef[-1],
        rms=rms(y - p * signal - fixed @ coef),
        joint_parallax=joint[-2],
        joint_multiplier=joint[-1],
        correlation=u @ v / (np.linalg.norm(u) * np.linalg.norm(v)),
    )


def separation(up, mars, star, p, laws):
    planet_law, star_law = laws
    local = mars - up * np.sin(p / sky.ARCSECONDS)
    planet = sky.raised(local / np.linalg.norm(local), up, planet_law)
    return sky.angle(planet, sky.raised(star, up, star_law))


def envelope(weights, residuals):
    """Each direction pair may take its own law. Bounds reduce a single contrast."""
    weighted = np.asarray(residuals) * weights
    return np.min(weighted, axis=0).sum(), np.max(weighted, axis=0).sum()


def wind_warning(row):
    """Opera Omnia X, p. 244. Only the faint armpit star at 6½ hours."""
    return row["night"] == "1583-01-18" and row["session"] == "first" and row["hip"] == "37740"


def campaign_records(laws, campaign, trial):
    rows = log.readings(campaign)
    held = log.LogSky(campaign, held=log.holder(rows))
    bare = log.evaluate(held, rows, None)
    for name, law in laws.items():
        records = []
        for r in bare:
            jd = r["jd"]
            geometry = held.up(jd), held.planet(jd)[0], held.star(r["row"]["hip"], jd)
            zero, probe, small, large = [
                separation(*geometry, p, law) for p in (0, sky.PROBE, 25, trial)
            ]
            records.append(
                dict(
                    r,
                    left=r["observed"] - zero,
                    refraction=zero - r["geocentric"],
                    factor=(probe - zero) / sky.PROBE,
                    small=r["observed"] - small,
                    large=r["observed"] - large,
                )
            )
        yield name, records


def campaign_fit(name, records, trial, cut=0):
    matrix, used, labels = log.design(records)
    trend = matrix[:, :-1]
    sample = [records[i] for i in used]
    fit = log.fit(records)
    error, missing = log.session_error(records)

    def fixed_rms(key):
        y = np.array([r[key] for r in sample])
        return rms(y - trend @ np.linalg.lstsq(trend, y, rcond=None)[0])

    summary = dict(
        law=name,
        floor=cut,
        count=len(sample),
        blocks=len(set(labels)),
        sessions=len({r["key"] for r in sample}),
        parallax=fit["parallax"],
        session_error=error,
        indispensable=missing,
        rms0=fixed_rms("left"),
        rms25=fixed_rms("small"),
    )
    summary[f"rms{trial}"] = fixed_rms("large")
    return summary, sample, matrix, fit["weights"]


def mars_1587(laws):
    """Use the later log's own 302 arcsecond horizon equivalent."""
    for name, records in campaign_records(laws, "1587", 302):
        yield campaign_fit(name, records, 302)[0]


def mars(laws):
    results, scales, inputs = [], [], []
    residuals = {cut: {} for cut in (0, 20, 30)}
    weights = {}
    for name, records in campaign_records(laws, "1582-83", 286):
        for cut in (0, 20, 30):
            kept = [r for r in records if min(r["mars_altitude"], r["star_altitude"]) >= cut]
            summary, sample, matrix, contrast = campaign_fit(name, kept, 286, cut)
            results.append(summary)
            trend = matrix[:, :-1]
            # Fix the contrast before varying the correction, including its sign.
            if name == "none":
                weights[cut] = contrast
            residuals[cut][name] = [[r[key] for r in sample] for key in ("left", "small", "large")]
            if name == "Bennett":
                y = np.array([r["observed"] - r["geocentric"] for r in sample])
                air = np.array([r["refraction"] for r in sample])
                for p in (0, 25, 286):
                    scales.append(dict(floor=cut, **free_air(y, trend, matrix[:, -1], air, p)))
            if cut == 0:
                retained = [r for r in kept if not wind_warning(r["row"])]
                if len(kept) - len(retained) != 4:
                    raise ValueError("Expected four questioned distances on January 18")
                revised = log.fit(retained)
                error, missing = log.session_error(retained)
                results[-1].update(
                    without_flagged_count=len(revised["used"]),
                    without_flagged_parallax=revised["parallax"],
                    without_flagged_session_error=error,
                    without_flagged_indispensable=missing,
                )
                if not inputs:
                    inputs = [
                        dict(
                            id=r["row"]["id"],
                            night=r["row"]["night"],
                            session=r["row"]["session"],
                            hip=r["row"]["hip"],
                            wind_warning=int(wind_warning(r["row"])),
                            mars_height=r["mars_altitude"],
                            star_height=r["star_altitude"],
                            observed=r["observed"],
                            geocentric=r["geocentric"],
                        )
                        for r in sample
                    ]
                for item, r in zip(inputs, sample, strict=True):
                    if item["id"] != r["row"]["id"]:
                        raise ValueError("Different samples")
                    item[name] = r["refraction"]
                    item[name + "_factor"] = r["factor"]
    for row in scales:
        cut = row["floor"]
        index = (0, 25, 286).index(row["assumed"])
        for label, excluded in [("common", {"solar", "midpoint"}), ("all", set())]:
            group = [arr[index] for name, arr in residuals[cut].items() if name not in excluded]
            low, high = envelope(weights[cut], group)
            row[label + "_low"] = low
            row[label + "_high"] = high
    return results, scales, inputs


def greenwich(laws):
    settings = optical.greenwich()
    for name, law in laws.items():
        records = []
        for row in settings:
            up, mars, star, _, ratio = optical.directions(row)
            base = separation(up, mars, star, 0, law)
            shift = separation(up, mars, star, 1 / ratio, law) - base
            records.append(
                dict(
                    row,
                    base=base,
                    refraction=base - sky.angle(mars, star),
                    shift=shift,
                    parallax=1 / ratio,
                )
            )
        intervals = list(dm.fp.intervals(records))
        for field in ("screw_arc", "diagonal"):
            group = [r for r in intervals if r["field"] == field]
            result = dict(law=name, field=field, intervals=len(group), solar=dm.scale(group))
            for p in (0, 10, 180):
                result[f"rms{p}"] = rms([r["remainder"] - p * r["signal"] for r in group])
            yield result


def figure(path, readings, fits, laws):
    """Compare the star measurements and the two trial displacements of Mars."""
    from matplotlib.figure import Figure

    fig = Figure(figsize=(12.8, 5.0), facecolor="white")
    navy = "#172e47"
    teal = "#08766e"
    rust = "#ae4622"
    dots = "#31577c"
    a = fig.add_axes([0.069, 0.19, 0.375, 0.64])
    b = fig.add_axes([0.62, 0.19, 0.338, 0.64])
    for ax in (a, b):
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color("#bac7d1")
        ax.tick_params(colors=navy, labelsize=10, length=0, pad=7)
        ax.set_axisbelow(True)
    a.set_title(
        "Spica at Uraniborg, 1586", loc="left", pad=40, color=navy, weight="bold", fontsize=14
    )
    b.set_title(
        "Mars at Uraniborg, 1582–83", loc="left", pad=40, color=navy, weight="bold", fontsize=14
    )
    a.grid(axis="y", color="#e1e8ec")
    a.scatter(
        [r["height"] for r in readings],
        [r["lift"] / 60 for r in readings],
        color=dots,
        s=24,
        alpha=0.76,
        label="41 sights",
        zorder=4,
    )
    xs = np.linspace(4, 18, 300)
    for key, c, label, style in [
        ("Tycho", teal, "Tycho stars", "-"),
        ("solar", rust, "Tycho Sun", "--"),
        ("Bennett", navy, "Bennett", ":"),
    ]:
        a.plot(xs, [laws[key][0](x) / 60 for x in xs], color=c, lw=2, ls=style, label=label)
    a.set(xlim=(3.7, 18.2), ylim=(0, 16), xticks=np.arange(4, 19, 2))
    a.set_xlabel("Apparent altitude (degrees)", color=navy, labelpad=11)
    a.set_ylabel("Vertical lift (arcminutes)", color=navy, labelpad=9)
    a.legend(
        frameon=False,
        ncol=4,
        loc="lower left",
        bbox_to_anchor=(-0.02, 1.005),
        fontsize=9,
        columnspacing=1.45,
        handlelength=1.8,
        handletextpad=0.55,
    )
    b.grid(axis="x", color="#e1e8ec")
    data = {r["law"]: r for r in fits if r["floor"] == 0}
    labels = {
        "none": "No bending",
        "Tycho": "Tycho stars",
        "readings": "41 Spica sights",
        "Flamsteed": "Flamsteed",
        "Bennett": "Bennett",
        "midpoint": "Midpoint on Mars",
        "solar": "Solar table on Mars",
    }
    for i, key in enumerate(labels):
        row = data[key]
        x1, x2 = row["rms25"], row["rms286"]
        b.plot([x1, x2], [i, i], lw=2.3, color="#c1cfd8")
        for value, c, mark, align, dx, lab in [
            (x1, teal, "o", "right", -2, "25″ Mars parallax"),
            (x2, rust, "D", "left", 2, "286″ Mars parallax"),
        ]:
            b.plot(value, i, marker=mark, ms=7, ls="none", color=c, label=lab if i == 0 else None)
            b.text(
                value + dx,
                i,
                f"{value:.1f}",
                ha=align,
                va="center",
                fontsize=9,
                color=c,
                weight="bold",
            )
    b.set(
        xlim=(58, 133),
        ylim=(len(labels) - 0.5, -0.5),
        yticks=range(len(labels)),
        yticklabels=list(labels.values()),
    )
    b.set_xlabel("RMS residual in 152 separations (arcseconds)", color=navy, labelpad=11)
    b.legend(frameon=False, ncol=2, loc="lower left", bbox_to_anchor=(-0.02, 1.005), fontsize=9)
    fig.savefig(path, dpi=160)


def write(out, plot=False):
    out.mkdir(parents=True, exist_ok=True)
    laws = models()
    readings = list(spica())
    fits, free, inputs = mars(laws)
    if plot:
        figure(out / "air-comparison.png", readings, fits, laws)
    for name, table in [
        ("spica", readings),
        ("bands", spica_bands(readings)),
        ("spica-tests", spica_tests(readings, laws)),
        ("june", june()),
        ("mars", fits),
        ("mars-1587", mars_1587(laws)),
        ("free", free),
        ("directions", inputs),
        ("greenwich", greenwich(laws)),
    ]:
        dm.write(
            out / ("air-" + name + ".csv"),
            [
                {k: f"{v:.7f}" if isinstance(v, (float, np.floating)) else v for k, v in r.items()}
                for r in table
            ],
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--figure", action="store_true")
    args = parser.parse_args()
    write(args.output, args.figure)
