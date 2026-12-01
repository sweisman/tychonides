"""Reconstruct the calendars and observing nights of the tenth Mars opposition."""

import argparse
from datetime import date, timedelta
from fractions import Fraction
from math import sqrt
from pathlib import Path
from statistics import mean

import mars_model as mm
from mars_ephemeris import fetch
from printed_predictions import read, write_csv

# Longitudes on the historical scale. Apply only their differences from Uraniborg.
MERIDIANS = {"Uraniborg": 36.75, "Benátky": 38 + 5 / 6, "Resterhafe": 29.5}
CACHE = "mars-1600-ephemeris.csv"


def sessions():
    original = {r["longitude_id"]: r for r in mm.load_observations("X")}
    review = read("mars-1600-epochs.csv")
    used = [r[k] for r in review for k in ("longitude_id", "repeat_id") if r[k]]
    if sorted(used) != sorted(original):
        raise ValueError("The review must account for each selected Mars row once")
    result = []
    for row in review:
        src = original[row["longitude_id"]]
        repeat = row["repeat_id"]
        if repeat and any(
            original[repeat][k] != src[k] for k in ("longitude_degrees_exact", "julian_date")
        ):
            raise ValueError(f"Recapitulation differs on {src['julian_date']}")
        label = date.fromisoformat(src["julian_date"])
        primary = row["calendar"]
        calendars = [primary]
        if row["calendar_evidence"] == "inherited Benátky series":
            calendars.append("Julian")
        for calendar in calendars:
            shift = {"Gregorian": -10, "Julian": 0}[calendar]
            day = label + timedelta(days=shift + int(row["day_offset"]))
            start, end = (float(Fraction(row[k])) for k in ("start_hour", "end_hour"))
            meridian = (MERIDIANS[row["meridian"]] - MERIDIANS["Uraniborg"]) / 360
            instants = [mm.jd_ut(day, h) - meridian for h in (start, (start + end) / 2, end)]
            result.append(
                {
                    **row,
                    "printed_date": src["julian_date"],
                    "printed_page": src["printed_page"],
                    "calendar": calendar,
                    "julian_epoch_date": day.isoformat(),
                    "scenario": "source reading"
                    if calendar == primary
                    else "alternative March style",
                    "observed_degrees": src["longitude_degrees_exact"],
                    "instants": instants,
                }
            )
    return sorted(result, key=lambda r: (r["scenario"] != "source reading", r["instants"][1]))


def cache_positions(records):
    stamps = sorted({round(jd, 6) for r in records for jd in r["instants"]})
    positions = fetch(stamps, source="DE441")
    rows = [
        dict(jd_ut=f"{jd:.6f}", longitude_degrees=f"{p[0]:.7f}", latitude_degrees=f"{p[1]:.7f}")
        for jd, p in zip(stamps, positions, strict=True)
    ]
    write_csv(mm.HERE / CACHE, rows[0].keys(), rows)


def compare(records, cache):
    positions = {r["jd_ut"]: float(r["longitude_degrees"]) for r in cache}
    opposition = mm.load_oppositions()["X"]
    output = []
    for r in records:
        start, mid, end = r["instants"]
        observed = float(Fraction(r["observed_degrees"]))
        line = {k: v for k, v in r.items() if k != "instants"}
        line.update(jd_start=f"{start:.6f}", jd_mid=f"{mid:.6f}", jd_end=f"{end:.6f}")
        for name, jd in zip(("start", "mid", "end"), r["instants"], strict=True):
            delta = mm.wrapped(positions[f"{jd:.6f}"] - observed) * 60
            line[f"de441_minus_log_{name}_arcmin"] = f"{delta:.3f}"
        for track in mm.models([mid - opposition.jd], opposition):
            delta = mm.wrapped(track.longitude[0] - observed) * 60
            line[track.key + "_minus_log_arcmin"] = f"{delta:.3f}"
        output.append(line)
    return output


def table_predictions(records):
    """The observed column and the two calculations on XIII p. 224."""
    observed = {
        r["printed_date"]: r
        for r in records
        if r["repeat_id"] and r["scenario"] == "source reading"
    }
    output = []
    for p in mm.load_predictions("X"):
        r = observed[p["julian_date"]]
        difference = 60 * (Fraction(p["longitude_degrees_exact"]) - Fraction(r["observed_degrees"]))
        output.append(
            dict(
                printed_date=p["julian_date"],
                julian_date=r["julian_epoch_date"],
                model=p["model"],
                prediction_id=p["longitude_id"],
                observation_id=r["repeat_id"],
                prediction_minus_log_arcmin=str(difference),
            )
        )
    return output


def timed_summary(rows):
    timed = [
        r for r in rows if r["scenario"] == "source reading" and r["epoch_basis"] == "printed hour"
    ]
    result = []
    for model in (*mm.KEYS, "de441"):
        key = "de441_minus_log_mid_arcmin" if model == "de441" else model + "_minus_log_arcmin"
        residuals = [float(r[key]) for r in timed]
        result.append(
            dict(
                model=model,
                observations=len(timed),
                mean_arcmin=f"{mean(residuals):.2f}",
                rms_arcmin=f"{sqrt(mean(delta**2 for delta in residuals)):.2f}",
            )
        )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--ephemeris", action="store_true", help="Refresh the JPL Horizons cache")
    args = parser.parse_args()
    records = sessions()
    if args.ephemeris:
        cache_positions(records)
    rows = compare(records, read(CACHE))
    tables = table_predictions(records)
    args.output.mkdir(parents=True, exist_ok=True)
    for filename, data in [
        ("mars-1600.csv", rows),
        ("mars-1600-predictions.csv", tables),
        ("mars-1600-summary.csv", timed_summary(rows)),
    ]:
        write_csv(args.output / filename, data[0].keys(), data)


if __name__ == "__main__":
    main()
