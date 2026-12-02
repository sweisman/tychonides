"""Reconstruct late March crossings, check the stellar calibration, and measure the dawn trend."""

import argparse
from collections import defaultdict
from pathlib import Path
from statistics import mean

from later_comets import read, separation, unit, write
from planetary_parallax import declination_parallax_factor, modern, tycho, venus_pair_corrections
from refraction_tables import load
from venus_1590_ephemeris import DAWN, HERE, MARCH, dawn_epochs, march_epochs
from venus_copenhagen import apparent
from venus_reductions import seconds, sphere_declination

FIGURES = HERE.parent / "docs/figures"
COLATITUDE = seconds("34:05:15")  # Shared by all seven complete March recap rows.


def angles(field):
    return [seconds(x) for x in field.split("|")]


def verify_epochs(records, expected):
    """Reject stale coordinates if an input clock or its interpretation changes."""
    if len(records) != len(expected):
        raise ValueError("Wrong number of Venus ephemeris epochs")
    for row, wanted in zip(records, expected, strict=True):
        for key, value in wanted.items():
            if key == "jd_ut":
                if abs(float(row[key]) - value) > 2e-7:
                    raise ValueError("Venus cache epoch mismatch")
            elif row[key] != str(value):
                raise ValueError(f"Venus cache key mismatch for {key}")


def crossings(cached=None):
    observations = defaultdict(dict)
    for r in read(MARCH):
        observations[r["day"]][r["phase"]] = r
    if cached is None:
        cached = read(HERE / "venus-1590-late-ephemeris.csv")
    verify_epochs(cached, march_epochs())
    coords = {(r["day"], r["phase"], r["basis"]): r for r in cached}
    result = []
    for day, phases in observations.items():
        earlier, later = phases["meridian"], phases["evening"]
        ring_change = mean(angles(later["declinations"])) - mean(angles(earlier["declinations"]))
        motion = {}
        for basis in ("nightly", "recap"):
            for key in ("geocentric_dec", "topocentric_dec"):
                motion[basis, key] = 3600 * (
                    float(coords[day, "evening", basis][key])
                    - float(coords[day, "meridian", basis][key])
                )
        portable_meridian = mean(seconds(earlier[k]) for k in ("steel", "revolving"))
        portable_evening = mean(seconds(later[k]) for k in ("steel", "revolving"))
        for label, high, low in (
            ("steel", seconds(earlier["steel"]), seconds(later["steel"])),
            ("revolving", seconds(earlier["revolving"]), seconds(later["revolving"])),
            ("portable mean", portable_meridian, portable_evening),
            (
                "mural meridian and portable evening",
                mean(angles(earlier["mural"])),
                portable_evening,
            ),
        ):
            dec_high = sphere_declination(high, "meridian", COLATITUDE)
            dec_low = sphere_declination(low, "evening", COLATITUDE)
            change = dec_low - dec_high
            result.append(
                dict(
                    day=day,
                    instruments=label,
                    meridian_altitude_arcsec=high,
                    evening_altitude_arcsec=low,
                    altitude_change_in_declination_arcsec=round(change, 2),
                    ring_change_in_declination_arcsec=ring_change,
                    difference_of_changes_arcsec=round(ring_change - change, 2),
                    modeled_geocentric_change_arcsec=round(motion["nightly", "geocentric_dec"], 2),
                    modeled_topocentric_change_arcsec=round(
                        motion["nightly", "topocentric_dec"], 2
                    ),
                    modeled_diurnal_parallax_change_arcsec=round(
                        motion["nightly", "topocentric_dec"] - motion["nightly", "geocentric_dec"],
                        2,
                    ),
                    recap_minus_nightly_modeled_motion_arcsec=round(
                        motion["recap", "geocentric_dec"] - motion["nightly", "geocentric_dec"], 2
                    ),
                    reconstructed_evening_minus_recap_altitude_declination_arcsec=round(
                        dec_low - seconds(later["recap_altitude_declination"]), 2
                    ),
                    nightly_evening_ring_mean_minus_recap_arcsec=mean(angles(later["declinations"]))
                    - seconds(later["recap_ring_declination"]),
                )
            )
    return result


def late_pair_terms():
    """Return the four nightly reductions per date, using each crossing's own clock."""
    cached = read(HERE / "venus-1590-late-ephemeris.csv")
    nightly = {(r["day"], r["phase"]): r for r in cached if r["basis"] == "nightly"}
    tables = load()
    dates = defaultdict(dict)
    for r in crossings(cached):
        day = r["day"]
        noon, dusk = (nightly[day, phase] for phase in ("meridian", "evening"))
        first_jd, last_jd = float(noon["jd_ut"]), float(dusk["jd_ut"])
        geo_high, geo_low = float(noon["geocentric_dec"]), float(dusk["geocentric_dec"])
        topo_high, topo_low = float(noon["topocentric_dec"]), float(dusk["topocentric_dec"])
        high, low = r["meridian_altitude_arcsec"], r["evening_altitude_arcsec"]
        first = sphere_declination(high, "meridian", COLATITUDE)
        second = sphere_declination(low, "evening", COLATITUDE)
        alt_change, ring_change = second - first, r["ring_change_in_declination_arcsec"]
        dates[int(day)][r["instruments"]] = dict(
            meridian_altitude_arcsec=high,
            evening_altitude_arcsec=low,
            meridian_jd_ut=first_jd,
            evening_jd_ut=last_jd,
            interval_minutes=(last_jd - first_jd) * 1440,
            change_from_altitudes=alt_change,
            change_by_armillae=ring_change,
            altitude_minus_armillae_change=alt_change - ring_change,
            modern_motion=(geo_low - geo_high) * 3600,
            modern_parallax=((topo_low - geo_low) - (topo_high - geo_high)) * 3600,
            factor=declination_parallax_factor(geo_low, low / 3600)
            - declination_parallax_factor(geo_high, high / 3600),
            **venus_pair_corrections(
                high / 3600,
                low / 3600,
                first / 3600,
                second / 3600,
                tables["Tycho", "Sun", ""],
                tables["Tycho", "fixed stars", ""],
            ),
        )
    return dict(dates)


def calibration():
    result = []
    for r in read(HERE / "venus-1590-calibration-stars.csv"):
        readings = angles(r["rings"])
        offsets = (
            [v - seconds(r["meridian_declination"]) for v in readings]
            if r["meridian_declination"]
            else []
        )
        result.append(
            dict(
                **r,
                ring_spread_arcsec=max(readings) - min(readings),
                ring_minus_meridian_min_arcsec=min(offsets) if offsets else "",
                ring_minus_meridian_max_arcsec=max(offsets) if offsets else "",
                ring_minus_meridian_mean_arcsec=round(mean(offsets), 2) if offsets else "",
            )
        )
    return result


def dawn():
    observations = {r["clock"]: r for r in read(DAWN)}
    records = read(HERE / "venus-1590-dawn-ephemeris.csv")
    verify_epochs(records, dawn_epochs())
    tables = load()

    def stellar(height):
        return tycho(tables["Tycho", "fixed stars", ""], height)

    def mean_table(height):
        return (stellar(height) + tycho(tables["Tycho", "Sun", ""], height)) / 2

    rules = [
        ("airless", lambda h: 0, lambda h: 0),
        ("Tycho stellar", stellar, stellar),
        ("mean for Venus and stellar for Jupiter", mean_table, stellar),
        ("Bennett standard", modern, modern),
    ]
    first = {}
    result = []
    for r in records:
        reading = observations[r["clock"]]
        observed = seconds(reading["venus_jupiter_distance"])
        logged_height = seconds(reading["venus_altitude"]) / 3600
        venus_az, venus_alt, jupiter_az, jupiter_alt = (
            float(r[k]) for k in ("venus_az", "venus_alt", "jupiter_az", "jupiter_alt")
        )
        for name, venus_law, jupiter_law in rules:
            hv, hj = apparent(venus_alt, venus_law), apparent(jupiter_alt, jupiter_law)
            predicted = float(separation(unit(venus_az, hv), unit(jupiter_az, hj))) * 60
            # Change the argument to Venus's table alone, keeping the airless directions fixed.
            height_from_logged_lift = venus_alt + venus_law(logged_height) / 3600
            using_logged_lift = (
                float(separation(unit(venus_az, height_from_logged_lift), unit(jupiter_az, hj)))
                * 60
            )
            starting_model, starting_reading, starting_logged_lift = first.setdefault(
                (r["offset_seconds"], name), (predicted, observed, using_logged_lift)
            )
            observed_change = observed - starting_reading
            model_change = predicted - starting_model
            result.append(
                dict(
                    clock=r["clock"],
                    reading_id=reading["distance_quantity_id"],
                    offset_seconds=r["offset_seconds"],
                    law=name,
                    jd_ut=r["jd_ut"],
                    venus_logged_altitude_deg=round(logged_height, 6),
                    venus_modeled_altitude_deg=round(hv, 6),
                    jupiter_modeled_altitude_deg=round(hj, 6),
                    observed_distance_arcsec=observed,
                    modeled_distance_arcsec=round(predicted, 3),
                    modeled_minus_observed_arcsec=round(predicted - observed, 3),
                    observed_change_arcsec=observed_change,
                    modeled_change_arcsec=round(model_change, 3),
                    modeled_minus_observed_change_arcsec=round(model_change - observed_change, 3),
                    change_using_logged_venus_height_for_lift_arcsec=round(
                        using_logged_lift - starting_logged_lift, 3
                    ),
                )
            )
    return result


def plot_dawn(rows, output):
    import matplotlib.pyplot as plt

    nominal = [r for r in rows if r["offset_seconds"] == "0"]
    fig, axis = plt.subplots(figsize=(7, 3.7), layout="constrained")
    for law, label, style, color in (
        ("airless", "Airless", "--", "#596775"),
        ("Tycho stellar", "Tycho, stellar", "-", "#007873"),
        ("mean for Venus and stellar for Jupiter", "Mean for Venus", ":", "#a75517"),
        ("Bennett standard", "Bennett", "-.", "#78558a"),
    ):
        curve = [r for r in nominal if r["law"] == law]
        minutes = [(seconds(r["clock"]) - seconds(curve[0]["clock"])) / 60 for r in curve]
        axis.plot(
            minutes,
            [r["modeled_change_arcsec"] / 60 for r in curve],
            style,
            color=color,
            label=label,
        )
    points = [r for r in nominal if r["law"] == "airless"]
    axis.scatter(
        [(seconds(r["clock"]) - seconds(points[0]["clock"])) / 60 for r in points],
        [r["observed_change_arcsec"] / 60 for r in points],
        s=26,
        color="#252525",
        zorder=5,
        label="Recorded angle",
    )
    axis.set(xlabel="Minutes after the first reading", ylabel="Change in separation (arcmin)")
    axis.spines[["top", "right"]].set_visible(False)
    axis.legend(frameon=False, ncols=2, fontsize=9)
    fig.savefig(output / "venus-1590-jupiter-dawn.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=FIGURES)
    out = parser.parse_args().output
    out.mkdir(parents=True, exist_ok=True)
    for filename, study in [
        ("late-crossings", crossings),
        ("stellar-calibration", calibration),
    ]:
        write(out / f"venus-1590-{filename}.csv", study())
    dawn_rows = dawn()
    write(out / "venus-1590-jupiter-dawn.csv", dawn_rows)
    plot_dawn(dawn_rows, out)
