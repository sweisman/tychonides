"""Change solar parallax alone and compare the contacts with the historical durations."""

import argparse
import sqlite3
from collections import defaultdict
from contextlib import closing
from fractions import Fraction
from pathlib import Path

import eclipse_shadow as shadow

PHASES = ("beginning", "immersion", "emersion", "end")
INTERVALS = (("whole", "beginning", "end"), ("total", "immersion", "emersion"))
SCENARIOS = ("zero", "dated modern", "Tycho 3 arcminutes")


def seconds_text(value):
    return "" if value is None else f"{value:.2f}"


def circumstances():
    rows, durations = [], {}
    calendars = dict(shadow.eclipses())
    for day, track in sorted(shadow.tracks().items()):
        modern_parallax = track.at["sun_parallax"]
        durations[day] = {}
        for scenario, solar in zip(SCENARIOS, (0, modern_parallax, 180), strict=True):
            radius = (track.at["moon_parallax"] - track.at["sun"] + solar) * (
                1 + shadow.ENLARGEMENT
            )
            contacts = track.contacts(radius)
            row = dict(
                eclipse=day,
                calendar=calendars[day],
                scenario=scenario,
                solar_parallax_arcsec=f"{solar:.4f}",
                shadow_radius_arcsec=f"{radius:.3f}",
                greatest_jd_ut=f"{track.middle:.7f}",
            )
            for phase in PHASES:
                offset = (contacts[phase] - track.middle) * 86400 if phase in contacts else None
                row[phase + "_from_greatest_s"] = seconds_text(offset)
            spans = {}
            for name, first, last in INTERVALS:
                # A zero-length total phase has neither an immersion nor an emersion.
                spans[name] = (
                    (contacts[last] - contacts[first]) * 86400 if first in contacts else 0.0
                )
                row[name + "_s"] = seconds_text(spans[name])
            durations[day][scenario] = spans
            rows.append(row)
    return rows, durations


def supplement(db):
    groups = defaultdict(dict)
    for r in shadow.read("eclipse-contact-1584-inputs.csv"):
        if db is not None:
            saved = db.execute(
                "SELECT printed_page,expression FROM catalogue WHERE source_id='tycho-oo-10' AND id=?",
                (r["id"],),
            ).fetchone()
            if saved != (int(r["printed_page"]), r["expression"]):
                raise ValueError(f"Source mismatch for {r['id']}")
        secs = sum(
            int(r[k]) * factor for k, factor in (("hours", 3600), ("minutes", 60), ("seconds", 1))
        )
        groups[(r["site"], r["series"])][r["phase"]] = (secs, r["id"])
    return groups


def measured(db=None):
    # Keep accounts distinct even when they reduce the same observer's sightings.
    accounts = defaultdict(dict)
    for r in shadow.read("eclipse-phases-inputs.csv"):
        if r["account"] and r["body"] == "Moon":
            included = (r["eclipse"], r["account"]) not in shadow.STRUCK_OUT
            key = (
                r["eclipse"],
                r["place"] or "Hven",
                r["account"],
                "included" if included else "struck out",
            )
            accounts[key][r["phase"]] = (Fraction(r["value_exact"]), r["id"])
    for r in shadow.read("eclipse-shadow-inputs.csv"):
        if r["group"] == "eclipse of 1642":
            observer = r["row"]
            key = (
                shadow.TIMED,
                shadow.OBSERVERS[observer],
                "Riccioli's table",
                "queried end" if observer == shadow.QUERIED else "included",
            )
            accounts[key][r["panel"]] = (Fraction(r["value_exact"]), r["id"])
    for (site, series), readings in supplement(db).items():
        accounts[("1584-11-07", site, series, "additional reduction")] = readings
    for (day, site, account, status), readings in sorted(accounts.items()):
        for name, first, last in INTERVALS:
            if name == "total" and "total_duration" in readings:
                value, source = readings["total_duration"]
                ids = source
            elif first in readings and last in readings:
                t1, id1 = readings[first]
                t2, id2 = readings[last]
                value = shadow.length(t1, t2)
                ids = f"{id1} {id2}"
            else:
                continue
            yield dict(
                eclipse=day,
                site_or_observer=site,
                account=account,
                status=status,
                interval=name,
                input_ids=ids,
                measured_seconds_exact=str(value),
            )


def reports(durations, db=None):
    rows = []
    for r in measured(db):
        models = durations[r["eclipse"]]
        value = float(Fraction(r["measured_seconds_exact"]))
        for case, prefix in zip(SCENARIOS, ("zero", "modern", "tycho"), strict=True):
            r["observed_minus_" + prefix + "_s"] = seconds_text(value - models[case][r["interval"]])
        rows.append(r)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--catalog", type=Path, help="verify the five supplementary source expressions"
    )
    parser.add_argument("--output", type=Path, default=shadow.HERE.parent / "docs/figures")
    args = parser.parse_args()
    contact_rows, durations = circumstances()
    if args.catalog:
        with closing(sqlite3.connect(args.catalog.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            observed = reports(durations, db)
    else:
        observed = reports(durations)
    args.output.mkdir(exist_ok=True, parents=True)
    for name, rows in (("scenarios", contact_rows), ("observations", observed)):
        shadow.write_csv(args.output / f"eclipse-contact-{name}.csv", list(rows[0]), rows)


if __name__ == "__main__":
    main()
