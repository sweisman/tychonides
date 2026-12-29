"""Check named Flamsteed repeats against historical tables and a trial annual term."""

import argparse
import csv
from datetime import date
from itertools import combinations
from pathlib import Path

import numpy as np

import leo_controls as leo


# The page and time entries below apply to the public paired sextant extract.
# HIP numbers are identifiers for Tycho's directions. Yed is delta on pp. 96–97.
YED = 79593
EPSILON = 79882
TARGETS = {"beta": 73555, "delta": 74666, "gamma": 71075, "Spica": 65474}
MARCH = "1681-03-09"
SEPTEMBER = "1682-09-09"
# Part II, printed date (Old Style), weekday (Monday 0), apparent hour and minute.
SCHEDULE = {
    5687: (59, MARCH, 2, 17, 32, "gamma"),
    5688: (59, MARCH, 2, 17, 37, "beta"),
    5693: (59, MARCH, 2, 17, 49, "delta"),
    5739: (60, SEPTEMBER, 5, 8, 5, "delta"),
    5740: (60, SEPTEMBER, 5, 8, 8, "beta"),
    5741: (60, SEPTEMBER, 5, 8, 11, "gamma"),
    7415: (96, "1679-12-21", 6, 18, 54, "Spica"),
    7416: (96, "1679-12-21", 6, None, None, "Spica"),
    4165: (27, "1681-04-30", 5, 10, 30, "Spica"),
    4166: (27, "1681-04-30", 5, 10, 33, "Spica"),
    7465: (97, "1682-05-15", 0, 10, 15, "Spica"),
}


def projection(day, seconds, target, laws):
    up, a, b, annual = leo.sightlines(day, seconds, (YED, TARGETS[target]))
    # Page 97 names epsilon separately. Test a possible change of endpoint
    # without assigning the unqualified label by the size of the angle.
    _, alternate, _, _ = leo.sightlines(day, seconds, (EPSILON, TARGETS[target]))
    separation = leo.sky.angle(a, b)
    return dict(
        vacuum=separation,
        epsilon_vacuum=leo.sky.angle(alternate, b),
        max_annual_change=4 * 20.5 * np.sin(separation / (2 * leo.sky.ARCSECONDS)),
        annual=annual,
        **leo.effects(up, a, b, laws),
    )


def settings():
    lookup = {r["line"]: r for r in leo.optical.read_pairs()}
    laws = leo.ref.models()
    for line, (page, day, weekday, hour, minute, target) in SCHEDULE.items():
        r = lookup[line]
        if r["body"] != "Fixed stars" or r["instrument"] != "sextant":
            raise ValueError(f"Unexpected instrument or subject at {line}")
        if leo.log.mm.julian_day_number(date.fromisoformat(day)) % 7 != weekday:
            raise ValueError(f"Weekday differs at line {line}")
        seconds = (60 * hour + minute) * 60 if hour is not None else None
        result = dict(
            page=page,
            line=line,
            day=day,
            screen=r["day"],
            seconds=seconds,
            target=target,
            yed_hip=YED,
            target_hip=TARGETS[target],
            diagonal=int(r["diagonal"]),
            screw_arc=int(r["screw_arc"]),
            gap=r["gap"],
            diagonal_id=r["diagonal_id"],
            screw_arc_id=r["screw_arc_id"],
            clock_id=r["clock_id"],
        )
        if seconds is not None:
            result.update(projection(day, seconds, target, laws))
        yield result


def changes(rows):
    for target in TARGETS:
        timed = sorted(
            (r for r in rows if r["target"] == target and r["seconds"] is not None),
            key=lambda r: (r["day"], r["seconds"]),
        )
        for early, late in combinations(timed, 2):
            delta = {
                k: late[k] - early[k]
                for k in ("diagonal", "screw_arc", "gap", "annual", *leo.RULES)
            }
            # Test independent choices of either illustrative temperature at each epoch.
            trials = [late[k] - early[j] for k in ("warm", "cold") for j in ("warm", "cold")]
            yield dict(
                target=target,
                first=early["line"],
                last=late["line"],
                early=early["day"],
                late=late["day"],
                **delta,
                min_weather=min(trials),
                max_weather=max(trials),
            )


def write(out):
    out.mkdir(parents=True, exist_ok=True)
    sights = list(settings())
    for tag, table in (("settings", sights), ("changes", list(changes(sights)))):
        with (out / f"bootes-controls-{tag}.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(table[0]), lineterminator="\n")
            writer.writeheader()
            for row in table:
                writer.writerow(
                    {
                        k: round(float(v), 6) if isinstance(v, (float, np.floating)) else v
                        for k, v in row.items()
                    }
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    write(parser.parse_args().output)
