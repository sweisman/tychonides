"""Historical motion predictions using only printed angles, clocks and tables."""

import argparse
import csv
from collections import Counter, defaultdict
from datetime import date, timedelta
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar

import four_planets
import jupiter_scales as js
import mars_scale_geometry as geom
import mars_sessions as sessions
import optical_baseline as base
from archive_angles import save
from mars_scale_geometry import lm, mm

FIG = Path(__file__).resolve().parents[1] / "docs/figures"


def read(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def arc(x, y):
    return float(np.rad2deg(np.arctan2(np.linalg.norm(np.cross(x, y)), x @ y)) * 60)


def direction(lon, lat):
    a, b = np.deg2rad([lon, lat])
    return np.array([np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)])


def rotation(x, y):
    """Proper orthogonal least squares mapping row vectors x onto y."""
    u, _, v = np.linalg.svd(x.T @ y)
    return u @ np.diag([1, 1, np.sign(np.linalg.det(u @ v))]) @ v


def star_positions():
    earlier = {
        (r["abbr"], r["ordinal"]): r
        for r in read(FIG / "crosswalk-earlier.csv")
        if r["author"] == "brahe" and r["grade"] == "strict"
    }
    for r in read(FIG / "crosswalk-stars.csv"):
        if r["grade"] != "strict":
            continue
        a = earlier[r["abbr"], r["earlier_ordinals"]]
        if a["riccioli_ranks"] != r["rank"]:
            raise ValueError("Nonreciprocal match")
        if all(x[k] for x in (a, r) for k in ("lon", "lat")):
            yield a, r


def rotations(stars):
    x, y = (
        np.array([direction(float(s[i]["lon"]), float(s[i]["lat"])) for s in stars])
        for i in range(2)
    )
    groups = defaultdict(list)
    for i, (a, _r) in enumerate(stars):
        groups[a["abbr"]].append(i)
    results, distances = [], []
    for constellation, indices in groups.items():
        fit = np.ones(len(x), dtype=bool)
        fit[indices] = False
        R = rotation(x[fit], y[fit])
        # Sensitivity to extreme catalog differences. Geometric L1 loss,
        # solved by reweighting chords. Keep every star in the training sample.
        robust = R
        for _ in range(80):
            radii = np.linalg.norm(x[fit] @ robust - y[fit], axis=1)
            update = rotation(x[fit] / np.maximum(1e-10, radii[:, None]), y[fit])
            if np.max(abs(update - robust)) < 1e-11:
                robust = update
                break
            robust = update
        median = np.median(
            mm.wrapped(
                np.array(
                    [
                        float(b["lon"]) - float(a["lon"])
                        for (a, b), keep in zip(stars, fit, strict=True)
                        if keep
                    ]
                )
            )
        )
        c = np.conj(x[fit, 0] + 1j * x[fit, 1]) * (y[fit, 0] + 1j * y[fit, 1])
        theta = np.angle(sum(c))
        for i in indices:
            a, r = stars[i]
            shift = direction(float(a["lon"]) + np.rad2deg(theta), float(a["lat"]))
            tycho = direction(float(a["lon"]) + 51 * 100 / 3600, float(a["lat"]))
            results.append(
                dict(
                    constellation=constellation,
                    earlier=a["key"],
                    later=r["key"],
                    grade=r["catalog_certainty"],
                    shift_minutes=float(np.rad2deg(theta) * 60),
                    unchanged=arc(x[i], y[i]),
                    tycho=arc(tycho, y[i]),
                    fitted=arc(shift, y[i]),
                    rotation=arc(x[i] @ R, y[i]),
                    median_shift=arc(direction(float(a["lon"]) + median, float(a["lat"])), y[i]),
                    robust=arc(x[i] @ robust, y[i]),
                    median_deg=float(median),
                    pole_change=float((float(a["lat"]) - float(r["lat"])) * 60),
                    earlier_lon=a["lon_id"],
                    earlier_lat=a["lat_id"],
                    later_lon=r["lon_id"],
                    later_lat=r["lat_id"],
                )
            )
        for i, j in combinations(indices, 2):
            before = arc(x[i], x[j])
            after = arc(y[i], y[j])
            distances.append(
                dict(
                    constellation=constellation,
                    a=stars[i][0]["key"],
                    b=stars[j][0]["key"],
                    before=before,
                    after=after,
                    change=after - before,
                )
            )
    return results, distances


def mars_samples():
    train, test = [], []
    for r in lm.observations():
        if "1580" <= r["julian_date"] < "1595" and r["time_basis"].startswith("printed"):
            train.append(r)
        elif r["opposition"] == "VIII":
            test.append(r)
    counts = Counter(r["julian_date"] for r in train + test)
    for r in train + test:
        r["weight"] = 1 / counts[r["julian_date"]]
        r["observed"] = float(Fraction(r["longitude_degrees_exact"]))
    return train, test


def loop(train, test):
    model = geom.Fit(train)
    delta, _ = model.solve(np.array([r["observed"] for r in train]))
    # X p. 387 explicitly disputes the two determinations. Leave out the
    # whole date, preserving the unit weight of every remaining date.
    subset = [r for r in train if r["julian_date"] != "1585-01-24"]
    alternate, _ = geom.Fit(subset).solve(np.array([r["observed"] for r in subset]))
    start = mm.jd_ut(date(1595, 8, 1), 0)
    rows, turns = [], []
    for method, change, size in (
        ("printed", [0.0, 0.0], 0),
        ("earlier", delta, len(train)),
        ("omit_1585_01_24", alternate, len(subset)),
    ):
        positions = model.predicted(change, [lm.table_days(r["jd_ut"]) for r in test])
        for r, p in zip(test, positions, strict=True):
            rows.append(
                dict(
                    method=method,
                    date=r["julian_date"],
                    basis=r["time_basis"],
                    weight=r["weight"],
                    observed=r["observed"],
                    predicted=p,
                    error=float(mm.wrapped(p - r["observed"]) * 60),
                    id=r["longitude_id"],
                )
            )

        def value(t):
            return model.theory.place(lm.table_days(start + t))["longitude"]

        # Find both reversals by scanning the entire interval, then refine independently.
        curve = np.array([value(t) for t in range(153)])
        extrema = np.where(np.diff(np.sign(np.diff(curve))))[0] + 1
        if len(extrema) != 2 or curve[extrema[0]] <= curve[extrema[1]]:
            raise ValueError("Expected one westward interval")
        hi, lo = [
            minimize_scalar(
                lambda t, sign=s: sign * value(t), bounds=(i - 1, i + 1), method="bounded"
            ).x
            for i, s in zip(extrema, (-1, 1), strict=True)
        ]
        turns.append(
            dict(
                method=method,
                train=size,
                mean_delta_deg=change[0],
                apogee_delta_deg=change[1],
                first_day=hi,
                last_day=lo,
                first_lon=value(hi),
                last_lon=value(lo),
                duration=lo - hi,
                arc_deg=value(hi) - value(lo),
            )
        )
    return rows, turns


def jupiter():
    """Minimum angle to Aldebaran at a predicted longitude, over every latitude."""
    star = next(a for a, r in star_positions() if a["key"] == "Tau 14")
    reports = [r for r in read(FIG / "jupiter-reports.csv") if r["earlier_ids"]]
    params = [
        r
        for r in read(FIG / "optical/jupiter-scales.csv")
        if r["clock"] == "full" and r["sun"] == "eccentric"
    ]
    sun, _ = js.clocks("full")
    orb = js.orb
    for r in reports:
        sept = r["source_item"] == "7"
        day = date(1597, 9, 13) if sept else date(1597, 10, 2)
        # Use the hour labels as local time in the original forecast convention.
        h = 2.75 if sept else 12 - 74 / 60
        for offset in (-11, -10, -1, 0, 1):
            label = mm.jd_ut(day, h) + offset
            jd = label
            for _ in range(4):
                jd = label - js.minutes("full", sun.longitude(jd)) / 1440
            m, b = orb.sun_terms(sun, jd)
            danish_lon, lat = four_planets.place("Jupiter", jd)
            for a in params:
                k = float(a["k"])
                p = [
                    np.deg2rad(float(a["epoch_deg"])),
                    np.deg2rad(float(a["deg_per_year"])),
                    float(a["x"]),
                    float(a["y"]),
                    k,
                ]
                z = orb.vector((jd - orb.EPOCH) / 365.25, p, True) + k * (m + b)
                lon = float(np.angle(z, deg=True) % 360)
                # Tycho's published position at 1600. Explicit uniform epoch trial.
                star_lon = float(star["lon"]) - 3 * 51 / 3600
                target = direction(star_lon, float(star["lat"]))
                delta = np.deg2rad(lon - star_lon)
                if np.cos(delta) < 0:
                    raise ValueError("Closest point is on the other meridian")
                floor = (
                    np.rad2deg(
                        np.arcsin(abs(np.sin(delta) * np.cos(np.deg2rad(float(star["lat"])))))
                    )
                    * 60
                )
                for key, d in zip(
                    r["earlier_ids"].split(), r["earlier_arcsec"].split(), strict=True
                ):
                    yield dict(
                        day=day,
                        offset=offset,
                        scale=a["scale"],
                        k=k,
                        longitude=lon,
                        distance_minutes=float(d) / 60,
                        minimum=floor,
                        excess=floor - float(d) / 60,
                        ecliptic_plane_gap=arc(target, direction(lon, 0)) - float(d) / 60,
                        danish_lat=lat,
                        gap_with_lat=arc(target, direction(lon, lat)) - float(d) / 60,
                        danish_gap=arc(target, direction(danish_lon, lat)) - float(d) / 60,
                        id=key,
                    )


def rays():
    log = sessions.log
    near_level = [
        r for r in log.readings("1587") if r["hip"] == "65474" and r["night"] == "1587-03-10"
    ]
    rules = ("Tycho", "readings", "solar")
    for _, _, result in project_rays(
        sessions.selected("1587") + near_level, "tycho", rules, sessions.ref.models()
    ):
        yield result


def project_rays(rows, scale, rules, laws):
    """Return the sight, geocentric separation and shifts on the measured arc."""
    log = sessions.log
    sky = sessions.sky
    ctx = log.LogSky("1587")
    for r in rows:
        up, mars, star = sessions.sight(ctx, r)
        p = sessions.angles(sessions.plan.spatial_ratio(log.theory_place(round(log.local(r), 6))))[
            scale
        ]
        local = base.unit(mars - up * np.sin(p / sky.ARCSECONDS))
        true = sky.angle(mars, star)
        near = sky.angle(local, star)
        for name in rules:
            m, s = laws[name]
            planet = sky.raised(local, up, m)
            ref = sky.raised(star, up, s)
            apparent = sky.angle(planet, ref)
            yield (
                r,
                true,
                dict(
                    night=r["night"],
                    session=r["session"],
                    hip=r["hip"],
                    page=r["printed_page"],
                    id=r["id"],
                    law=name,
                    measured=r["separation_arcseconds_exact"],
                    parallax=near - true,
                    mars_height=float(np.rad2deg(np.arcsin(local @ up))),
                    star_height=float(np.rad2deg(np.arcsin(star @ up))),
                    mars_lift=sky.angle(planet, local),
                    star_lift=sky.angle(ref, star),
                    mars_effect=sky.angle(planet, star) - near,
                    star_effect=apparent - sky.angle(planet, star),
                    net=apparent - true,
                ),
            )


def controls():
    """Fixed-star checks XI pp. 185–186. The two untimed Spica readings stay untimed."""
    ctx = sessions.log.LogSky("1587")
    laws = sessions.ref.models()
    noon = mm.julian_day_number(date(1587, 3, 10))
    # The order and column assignments come from the two printed tables, independent
    # of the model. Zenith follows from the LOW star's printed height on its rising arc.
    for low, high, values in [
        (
            "69673",
            "57632",
            [(127350, 49380, 26940), (127335, 50040, 27010), (127320, 51180, 27150)],
        ),
        (
            "65474",
            "49669",
            [
                (194430, 45900, None),
                (194445, 47040, None),
                (194420, 48000, 35100),
                (194420, 49140, 35280),
            ],
        ),
    ]:
        yield from stellar_angles(
            ctx, laws, noon, low, high, values, sessions.log.LATITUDE, branch=-1
        )


def danzig():
    """Hevelius Book II p. 654. Pair each arc with the next quadrant setting."""
    # New style Gregorian date at noon. Use Tycho's positions only for the
    # projection. An absolute zero for the sextant is unnecessary for changes.
    noon = date(1674, 6, 12).toordinal() + 1721425
    values = [
        (215115, 61200, 34200),
        (215085, 59400, None),
        (215085, 57600, None),
        (215080, 55200, None),
    ]
    yield from stellar_angles(
        sessions.log.LogSky("1587"),
        sessions.ref.models(),
        noon,
        "49669",
        "69673",
        values,
        np.deg2rad(54 + 21 / 60 + 15 / 3600),
        branch=1,
    )


def stellar_angles(ctx, laws, noon, low, high, values, latitude, branch):
    """Infer the zenith from the lower star, rising (-1) or setting (+1)."""
    sky = sessions.sky
    a, b = ctx.star(low, noon), ctx.star(high, noon)
    dec = np.arcsin(a[2])
    ra = np.arctan2(a[1], a[0])
    for index, (separation, height, hour) in enumerate(values, 1):
        for law in ("Tycho", "readings", "Flamsteed", "Bennett"):
            bend = laws[law][0]
            altitude = (height - bend(height / 3600)) / sky.ARCSECONDS
            hour_angle = branch * np.arccos(
                (np.sin(altitude) - np.sin(latitude) * np.sin(dec))
                / (np.cos(latitude) * np.cos(dec))
            )
            up = sky.unit(ra + hour_angle, latitude)
            true = sky.angle(a, b)
            apparent = sky.angle(sky.raised(a, up, bend), sky.raised(b, up, bend))
            yield dict(
                low=low,
                high=high,
                index=index,
                seconds_after_noon=hour,
                law=law,
                height=height,
                observed=separation,
                high_altitude=float(np.rad2deg(np.arcsin(b @ up))),
                catalog=true,
                add=true - apparent,
                corrected=separation + true - apparent,
                discrepancy=separation - apparent,
            )


def rehearse(distortion):
    """Hold out each of nine interior stars at both sites. No random noise."""
    xy = np.array(list(product(range(-2, 3), repeat=2)), dtype=float)
    stars = base.unit(np.c_[xy * 0.003, np.ones(len(xy))])
    pixels = xy * 500
    shifted = pixels @ np.array([[0.0, 1.0], [-1.0, 0.0]]) + [1200, 1300]
    shifted[:, 1] += distortion * (xy[:, 0] ** 2 + xy[:, 1] ** 2) / 8
    results = []
    for i, (x, y) in enumerate(xy):
        if max(abs(x), abs(y)) >= 2:
            continue
        use = np.arange(len(stars)) != i
        rays = [base.plate(p[use], stars[use], p[i], [0, 0, 1])[0] for p in (pixels, shifted)]
        shift = base.signed_pair([[-0.25, 0, np.sqrt(15) / 4], [0.25, 0, np.sqrt(15) / 4]], rays)
        results.append(dict(pixels=distortion, x=x, y=y, **shift))
    return results


def contacts():
    for a, b in combinations(read(FIG / "optical/contacts.csv"), 2):
        x, y = int(a["duration"]), int(b["duration"])
        yield dict(
            first=a["station"],
            second=b["station"],
            gap=x - y,
            opposing_contact_seconds=abs(x - y) / 4,
            opposing_rate_seconds_per_day=86400 * abs(x - y) / (x + y),
        )


def shadow():
    """Angular cone approximation in the published shadow study. All angles in arcseconds."""
    for moon, solar, limb, edge in product(
        (56, 60), (1150, 1288, 23000), (-30, 0, 30), (-30, 0, 30)
    ):
        pm, ps = [np.rad2deg(np.arcsin(1 / d)) * 3600 for d in (moon, solar)]
        apparent = 44 * 60 + 10 + edge
        predicted = pm + ps - (930 + limb)
        yield dict(
            moon=moon,
            sun=solar,
            limb_change=limb,
            edge_change=edge,
            predicted=predicted,
            observed=apparent,
            difference=predicted - apparent,
            implied_solar=apparent + 930 + limb - pm,
        )


def greenwich():
    """Match divisions and instrument. Each dated fixed-star group supplies one median."""
    rows = read(Path(__file__).with_name("greenwich-pairs.csv"))
    stars = defaultdict(list)
    for r in rows:
        if r["body"] == "Fixed stars" and r["day"]:
            stars[r["instrument"], r["degree"], r["day"]].append(float(r["gap"]))
    medians = defaultdict(dict)
    for (instrument, degree, day), values in stars.items():
        medians[instrument, degree][day] = float(np.median(values))
    for r in rows:
        if not r["day"]:
            continue
        same = medians[r["instrument"], r["degree"]]
        prior = [v for d, v in same.items() if d[:4] < r["day"][:4]]
        if len(prior) < 3:
            continue
        level = float(np.median(prior))
        yield dict(
            line=r["line"],
            id=r["diagonal_id"],
            day=r["day"],
            printed_check=r["printed"],
            body=r["body"],
            instrument=r["instrument"],
            degree=r["degree"],
            dates=len(prior),
            gap=float(r["gap"]),
            predicted=level,
            remainder=float(r["gap"]) - level,
        )


def noons():
    # Historical clocks. Use the same eccentric solar path in both trials.
    sun, _ = js.clocks("full")

    def crossing(day, law):
        label = mm.jd_ut(day, 12)
        jd = label
        for _ in range(4):
            jd = label - js.minutes(law, sun.longitude(jd)) / 1440
        return jd

    for i in range(365):
        day = date(1587, 1, 1) + timedelta(days=i)
        row = {"julian": day}
        for law in ("full", "second"):
            row[law] = 86400 * (crossing(day + timedelta(days=1), law) - crossing(day, law) - 1)
        yield dict(row, difference=row["full"] - row["second"])


def reductions():
    # Paired places with the same stated hour. No temporal interpolation.
    source = {r["longitude_id"][-8:]: r for r in lm.observations()}
    for first, last, term in [
        ("cfb0216c", "3f18ab6a", 60),
        ("686f3e85", "a6d0426b", 70),
        ("fe84b251", "dd6ad508", 315),
        ("a71c0f71", "a41a51ca", 143),
        ("52684f3f", "d701b270", 60),
    ]:
        a, b = source[first], source[last]
        if a["jd_ut"] != b["jd_ut"]:
            raise ValueError("Check epochs")
        x, y = (float(Fraction(r["longitude_degrees_exact"])) for r in (a, b))
        predicted = lm.theories()["as directed"].place(lm.table_days(a["jd_ut"]))["longitude"]
        yield dict(
            date=a["julian_date"],
            page=a["printed_page"],
            before_id=a["longitude_id"],
            after_id=b["longitude_id"],
            before=x,
            after=y,
            printed_add=term,
            change=3600 * (y - x),
            closure=3600 * (y - x) - term,
            before_error=float(mm.wrapped(predicted - x) * 60),
            after_error=float(mm.wrapped(predicted - y) * 60),
        )


def eros():
    # Greenwich Tables I & X, printed pp. 3 & 149. RA in milliseconds of time,
    # north declination in hundredths of an arcsecond. Signs repeated down columns.
    for plate, exposures, ra, dec, other_ra, other_dec in [
        (5183, 4, -227, 132, -217, 115),
        (5184, 4, -224, 158, -236, 133),
        (5185, 4, -225, 135, -212, 115),
        (5186, 4, -244, 111, -239, 125),
        (5187, 4, -244, 125, -239, 130),
        (5189, 4, -217, 111, -221, 112),
        (5190, 2, -242, 144, -247, 159),
    ]:
        yield dict(
            plate=plate,
            exposures=exposures,
            ref_ra=ra,
            ref_dec=dec,
            comp_ra=other_ra,
            comp_dec=other_dec,
            diff_ra_time_ms=other_ra - ra,
            diff_dec_arcsec=(other_dec - dec) / 100,
            on_sky_arcsec=float(
                np.hypot(
                    (other_ra - ra) * 0.015 * np.cos(np.deg2rad(52.8)), (other_dec - dec) / 100
                )
            ),
        )


def write(out):
    save(out, "solar-noons", noons())
    save(out, "mars-steps", reductions())
    save(out, "eros-plates", eros())
    stars = list(star_positions())
    positions, arcs = rotations(stars)
    save(out, "star-rotation", positions)
    save(out, "star-arcs", arcs)
    # Preserve the full crosswalk. Try a separate reading-quality rule, based
    # only on explicitly incomplete expressions in the two earlier columns.
    unbroken = [
        pair
        for pair in stars
        if all("…" not in a[k] for a in pair for k in ("lon_expression", "lat_expression"))
    ]
    clean, _ = rotations(unbroken)
    save(
        out,
        "star-sensitivity",
        [
            dict(
                sample=name,
                stars=len(data),
                **{
                    k: float(np.median([r[k] for r in data]))
                    for k in ("unchanged", "tycho", "fitted", "rotation", "median_shift", "robust")
                },
            )
            for name, data in [("all", positions), ("without_ellipsis", clean)]
        ],
    )
    for name, rows in zip(("loop-1595", "loop-stations"), loop(*mars_samples()), strict=True):
        save(out, name, rows)
    save(out, "jupiter-1597", jupiter())
    save(out, "march-rays", rays())
    save(out, "march-controls", controls())
    save(out, "danzig-controls", danzig())
    save(out, "plate-controls", rehearse(0) + rehearse(1))
    save(out, "contact-limits", contacts())
    save(out, "shadow-limits", shadow())
    save(out, "greenwich-transfer", greenwich())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    write(parser.parse_args().output)
