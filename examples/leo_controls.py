"""Check Flamsteed's star settings against printed years and apparent times."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path
from statistics import median

import numpy as np

import optical_scale as optical
import refraction_parallax as ref
from optical_scale import dm, log, sky

# Part II page, inclusive selected line range, year printed in the left column.
# Apply only to paired star settings with month and day in the previous screen.
HEADINGS = (
    (8, 3145, 3168, 1680),
    (20, 3816, 3823, 1680),
    (50, 5253, 5264, 1680),
    (56, 5508, 5514, 1681),
    (56, 5516, 5543, 1682),
    (57, 5553, 5553, 1686),
    (58, 5604, 5636, 1680),
    (58, 5637, 5643, 1681),
    (61, 5764, 5766, 1680),
    (61, 5779, 5788, 1682),
    (96, 7418, 7444, 1681),
    (98, 7499, 7504, 1680),
    (98, 7506, 7509, 1681),
    (98, 7511, 7515, 1682),
    (100, 7587, 7618, 1682),
    (100, 7620, 7621, 1688),
)
MARCH = "1681-03-09"
STARS = "Fixed stars"
RULES = ("none", "Tycho", "readings", "Flamsteed", "Bennett", "warm", "cold")
# Apparent times after noon supplied by the hour and minute columns together.
LEPUS = (
    (7, 46, "delta", 27654),
    (7, 49, "gamma", 27072),
    (7, 53, "small preceding beta", None),
    (7, 56, "zeta", 27288),
    (7, 59, "uncertain letter", None),
    (8, 1, "theta", 28910),
    (8, 4, "below preceding", None),
    (8, 8, "following lambda", None),
    (8, 15, "preceding beta", None),
    (8, 21, "following lambda", None),
    (8, 25, "below theta", None),
)
# Alpha Ophiuchi and alpha Aquilae. Only timed entries on four 1681 dates.
REPEATS = {
    7418: (96, 18, 38.5),
    5508: (56, 17, 56),
    5513: (56, 15, 28),
    5514: (56, 15, 29),
    7422: (96, 14, 20),
}


def review(rows):
    corrected = {r["line"]: r.copy() for r in rows}
    changes = []
    for page, start, end, year in HEADINGS:
        for line in range(start, end + 1):
            r = corrected.get(line)
            if not r or r["body"] != STARS or not r["day"]:
                continue
            old = r["day"]
            r["day"] = str(year) + old[4:]
            changes.append(
                dict(
                    page=page,
                    image=page + 64,
                    first=start,
                    last=end,
                    line=line,
                    screen=old,
                    revised=r["day"],
                    diagonal_id=r["diagonal_id"],
                )
            )
    return list(corrected.values()), changes


def earlier(rows):
    """Reapply optical_records.greenwich's earlier-year rule to an in-memory screen."""
    stars = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["body"] == STARS and r["day"]:
            stars[r["instrument"], r["degree"]][r["day"]].append(r["gap"])
    for r in rows:
        dates = stars[r["instrument"], r["degree"]]
        prior = [median(g) for d, g in dates.items() if d[:4] < r["day"][:4]]
        if len(prior) >= 3:
            yield dict(line=r["line"], body=r["body"], residual=r["gap"] - median(prior))


def impact(original, revised):
    for test in (earlier, optical.controls):
        a, b = [list(test(rows)) for rows in (original, revised)]
        for body in sorted({r["body"] for r in a + b}):
            x, y = [
                {r["line"]: r["residual"] for r in rows if r["body"] == body} for rows in (a, b)
            ]
            yield dict(
                test=test.__name__,
                body=body,
                before=len(x),
                after=len(y),
                removed=len(x.keys() - y.keys()),
                added=len(y.keys() - x.keys()),
                changed=sum(x[k] != y[k] for k in x.keys() & y.keys()),
                median_abs_before=median(map(abs, x.values())),
                median_abs_after=median(map(abs, y.values())),
            )


def sightlines(day, seconds, hips):
    moment, p = dm.place(day, seconds, True, "as directed")
    longitude = p["sun"] + p["equinox"]
    sun = log.ecliptic(longitude, 0)
    turn = np.arctan2(sun[1], sun[0]) + 2 * np.pi * seconds / 86400
    up = sky.unit(turn, np.deg2rad(51 + 28.6 / 60))
    catalog = log.LogSky("1582-83")
    a, b = (catalog.star(str(hip), moment) for hip in hips)
    # First-order relative separation shift from a hypothetical circular annual term.
    velocity = log.ecliptic(longitude - 90, 0)
    annual = -20.5 * (velocity @ (a + b)) * np.tan(sky.angle(a, b) / (2 * sky.ARCSECONDS))
    return up, a, b, annual


def effects(up, a, b, laws):
    return {
        "height_a": np.rad2deg(np.arcsin(up @ a)),
        "height_b": np.rad2deg(np.arcsin(up @ b)),
        **{k: ref.separation(up, a, b, 0, laws[k]) - sky.angle(a, b) for k in RULES},
    }


def settings(rows, laws):
    lookup = {r["line"]: r for r in rows}
    schedule = dict(REPEATS)
    for line, (h, m, _, _) in enumerate(LEPUS, 6615):
        schedule[line] = (79, h, m)
    for line, (page, hour, minute) in sorted(schedule.items()):
        r = lookup[line]
        seconds = int(3600 * hour + 60 * minute)
        if page == 79:
            _, _, label, hip = LEPUS[line - 6615]
            first = "Procyon" if line <= 6622 else "Aldebaran"
            hips = (37279 if first == "Procyon" else 21421, hip)
        else:
            first, label, hips = "Rasalhague", "Altair", (86032, 97649)
        row = dict(
            page=page,
            line=line,
            day=r["day"],
            seconds=seconds,
            a=first,
            b=label,
            hip_a=hips[0],
            hip_b=hips[1],
            diagonal=float(r["diagonal"]),
            screw_arc=float(r["screw_arc"]),
            diagonal_id=r["diagonal_id"],
            screw_arc_id=r["screw_arc_id"],
            clock_id=r["clock_id"],
        )
        if hips[1]:
            up, a, b, annual = sightlines(r["day"], seconds, hips)
            row.update(annual=annual, **effects(up, a, b, laws))
        yield row


def predictions(stars):
    repeat = [r for r in stars if r["line"] in REPEATS]
    (target,) = [r for r in repeat if r["day"] == MARCH]
    for field in ("diagonal", "screw_arc"):
        for law in RULES:
            for annual in (False, True):

                def shift(r, key=law, include=annual):
                    return r[key] + (r["annual"] if include else 0)

                by_date = defaultdict(list)
                for r in repeat:
                    if r["day"] != MARCH:
                        by_date[r["day"]].append(r[field] - shift(r))
                trials = [median(g) + shift(target) for g in by_date.values()]
                yield dict(
                    field=field,
                    law=law,
                    annual=annual,
                    observed=target[field],
                    predicted=median(trials),
                    minimum=min(trials),
                    maximum=max(trials),
                    residual=target[field] - median(trials),
                )


def mars(laws):
    for r in optical.greenwich():
        if r["field"] == "diagonal":
            up, planet, star, _, _ = optical.directions(r)
            yield dict(
                day=r["day"],
                line=r["line"],
                seconds=r["seconds"],
                star=r["star"],
                **effects(up, planet, star, laws),
            )


def write(out):
    initial = optical.read_pairs()
    updated, headings = review(initial)
    laws = ref.models()
    stars = list(settings(updated, laws))
    for name, items in (
        ("headings", headings),
        ("impact", impact(initial, updated)),
        ("stars", stars),
        ("predictions", predictions(stars)),
        ("mars", mars(laws)),
    ):
        rows = list(items)
        with (out / f"leo-controls-{name}.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            for r in rows:
                writer.writerow(
                    {
                        k: round(float(v), 6) if isinstance(v, (float, np.floating)) else v
                        for k, v in r.items()
                    }
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    write(parser.parse_args().output)
