"""Checks of optical observations in Earth radii and arcseconds.

No planetary or lunar ephemeris file is used. Run with an output directory.
--catalog checks the two public input tables against a release database.
"""

import argparse
import csv
import json
import re
import sqlite3
from collections import defaultdict
from contextlib import closing
from fractions import Fraction
from pathlib import Path
from statistics import median

import numpy as np

import diurnal_mars as dm
from diurnal_mars import fp, log, sky

HERE = Path(__file__).parent
PAIRS = HERE / "greenwich-pairs.csv"
DERBY = HERE / "derby-micrometer.csv"
HEADINGS = HERE / "greenwich-headings.csv"
TARGETS = (
    ("1582-12-29", "first"),
    ("1583-01-18", "first"),
    ("1583-01-18", "fourth"),
    ("1583-02-07", "first"),
)


def check_headings(pairs, *, apply=False):
    """Verify the narrow selection of printed Part II years against its original claims."""
    spans = read(HEADINGS, dict(first_line=int, last_line=int, pairs=int))
    checked = set()
    for span in spans:
        group = [r for r in pairs if span["first_line"] <= r["line"] <= span["last_line"]]
        if len(group) != span["pairs"]:
            raise ValueError(f"Review headings on Part II p. {span['part_ii_page']}")
        for r in group:
            if (
                r["line"] in checked
                or r["body"] != "Fixed stars"
                or r["claim"][:4] != span["catalog_year"]
            ):
                raise ValueError(f"Check date claim on line {r['line']}")
            checked.add(r["line"])
            printed = span["printed_year"] + r["claim"][4:]
            if apply:
                r.update(printed=printed, day=printed)
            if r["printed"] != printed:
                raise ValueError(f"Check printed date on line {r['line']}")
    for r in pairs:
        if bool(r["printed"]) != (r["line"] in checked) or r["day"] != (r["printed"] or r["claim"]):
            raise ValueError(f"Unexpected date on line {r['line']}")


def select(path):
    """Only compare settings on one printed line. Do not supply missing degrees or hours."""
    indexed = defaultdict(dict)
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        verify_neighbors(db)
        dates = {
            k: json.loads(s)
            for k, s in db.execute(
                "SELECT id,data_json FROM dates WHERE id LIKE ?", ("context-s" + fp.SOURCE + "-%",)
            )
        }
        for uid, loc, expr, val, obj, metadata in db.execute(
            """SELECT c.id,c.locator,c.expression,c.value_exact,c.subject,q.scientific_metadata_json
             FROM catalogue c JOIN quantities q ON c.id=q.id WHERE c.source_id=?""",
            (fp.SOURCE,),
        ):
            m = json.loads(metadata)
            n = int(re.search(r"line (\d+)", loc)[1])
            field = m["field"]
            derby = 1087 <= n <= 1091 or 1100 <= n <= 1103 or 1114 <= n <= 1120
            if field not in (
                ("micrometer", "marked") if derby else ("diagonal", "screw_arc", "apparent")
            ):
                continue
            if not derby and m.get("site") != "Greenwich":
                continue
            if not val or (field in ("diagonal", "screw_arc") and "°" not in expr):
                continue
            if field == "apparent" and not re.match(r"^\d+\^h\^", expr):
                continue
            if field in indexed[n]:
                raise ValueError(loc)
            indexed[n][field] = uid, Fraction(val), obj, m, loc
    pairs = []
    mic = []
    for n, parts in sorted(indexed.items()):
        if "micrometer" in parts and "marked" in parts:
            uid, count, _, m, _ = parts["micrometer"]
            aid, arc, *_ = parts["marked"]
            if count.denominator != 1 or arc.denominator != 1:
                raise ValueError(f"Keep fractions in the Derby reading on line {n}")
            mic.append(
                dict(
                    line=n,
                    label=m["pair_label"],
                    parts=int(count),
                    arc=int(arc),
                    micrometer_id=uid,
                    angle_id=aid,
                )
            )
        if not {"screw_arc", "diagonal"} <= parts.keys():
            continue
        d, diag, body, m, loc = parts["diagonal"]
        s, screw, other, meta, _ = parts["screw_arc"]
        if other != body or meta.get("instrument") != m.get("instrument"):
            raise ValueError(loc)
        day = side = clock = ""
        claims = m.get("source_date_claim_ids", [])
        if len(claims) == 1 and claims == meta.get("source_date_claim_ids"):
            dt = dates[claims[0]]
            if all(dt.get(k) for k in ("year", "month", "day")):
                day = "{year:04d}-{month:02d}-{day:02d}".format(**dt)
                if "apparent" in parts:
                    clock, sec, _, t, _ = parts["apparent"]
                    if t.get("source_date_claim_ids") != claims:
                        raise ValueError(loc)
                    side = "early" if sec < 43200 else "late"
        if body == "Fixed stars" and not loc.startswith("Part II"):
            raise ValueError(loc)
        pairs.append(
            dict(
                line=n,
                table=int(m["table_line"]),
                body=body,
                claim=day,
                printed="",
                instrument=m.get("instrument", ""),
                day=day,
                side=side,
                degree=int(diag // 3600),
                diagonal=str(diag),
                screw_arc=str(screw),
                gap=float(screw - diag),
                diagonal_id=d,
                screw_arc_id=s,
                clock_id=clock,
            )
        )
    check_headings(pairs, apply=True)
    return pairs, mic


def read(file, types):
    with file.open(encoding="utf8", newline="") as f:
        return [dict(row, **{k: t(row[k]) for k, t in types.items()}) for row in csv.DictReader(f)]


def read_pairs():
    pairs = read(PAIRS, dict(line=int, table=int, degree=int, gap=float))
    check_headings(pairs)
    return pairs


def read_derby():
    return read(DERBY, dict(line=int, parts=int, arc=int))


def predict(rows, row, dated=True):
    control = [
        r["gap"]
        for r in rows
        if r["body"] == "Fixed stars"
        and r["degree"] == row["degree"]
        and (not dated or (r["day"] and r["day"] != row["day"]))
        and ("table" not in row or r["table"] != row["table"])
    ]
    return median(control) if control else None


def drifts(rows):
    by_day = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["day"] and r["side"]:
            by_day[r["day"], r["body"]][r["side"]].append(r["gap"])
    for (day, body), group in sorted(by_day.items()):
        early, late = group["early"], group["late"]
        if min(len(early), len(late)) >= 2:
            yield dict(
                day=day,
                body=body,
                early_n=len(early),
                late_n=len(late),
                early=median(early),
                late=median(late),
                change=median(late) - median(early),
            )


def groups(rows):
    sets = defaultdict(list)
    for r in rows:
        sets["body", r["body"]].append(r)
        if r["body"] == "Fixed stars":
            sets["date_screen", r["day"][:4] or "unknown"].append(r)
            sets["degree", r["degree"]].append(r)
    for (kind, label), subset in sorted(sets.items()):
        gaps = [r["gap"] for r in subset]
        yield dict(
            group=kind,
            label=label,
            count=len(gaps),
            signed=median(gaps),
            absolute=median(map(abs, gaps)),
            large=sum(abs(x) > 60 for x in gaps),
            minimum=min(gaps),
            maximum=max(gaps),
        )


def controls(rows, dated=True):
    grouped = defaultdict(list)
    for r in rows:
        if not dated or r["day"]:
            grouped[r["degree"]].append(r)
    memo = {}
    for group in grouped.values():
        for r in group:
            key = r["table"], r["day"], r["degree"]
            if key not in memo:
                memo[key] = predict(group, r, dated)
            if memo[key] is not None:
                yield dict(
                    line=r["line"],
                    body=r["body"],
                    gap=r["gap"],
                    predicted=memo[key],
                    residual=r["gap"] - memo[key],
                )


def micrometer(rows):
    for r in rows:
        # Withhold one conversion, allowing a different scale on each date.
        # "minori Tubo" is attached only to the final line on printed p. 16.
        if r["line"] == 1120:
            yield dict(line=r["line"], scale=r["arc"] / r["parts"], predicted="", difference="")
            continue
        same = [
            t
            for t in rows
            if (t["line"] < 1114) == (r["line"] < 1114) and t["line"] not in {r["line"], 1120}
        ]
        rate = median(t["arc"] / t["parts"] for t in same)
        yield dict(
            line=r["line"],
            scale=r["arc"] / r["parts"],
            predicted=rate * r["parts"],
            difference=r["arc"] - rate * r["parts"],
        )


def directions(r):
    greenwich = r["field"] != "arc"
    moment, p = dm.place(r["day"], r["seconds"], greenwich, "as directed")
    sun = log.ecliptic(p["sun"] + p["equinox"], 0)
    turn = np.arctan2(sun[1], sun[0]) + 2 * np.pi * r["seconds"] / 86400
    up = sky.unit(turn, np.deg2rad(51 + 28.6 / 60) if greenwich else log.LATITUDE)
    mars = log.ecliptic(p["longitude"], p["latitude"])
    hip = fp.HIP[r["star"]] if greenwich else r["hip"]
    star = log.LogSky("1582-83").star(str(hip), moment)
    return up, mars, star, sun, p["seen_distance"] / dm.orb()


def greenwich():
    with fp.INPUTS.open(encoding="utf8", newline="") as f:
        obs = fp.pointings(fp.settings(csv.DictReader(f)))
        return [r for r in fp.paired_settings(obs) if r["body"] == "Mars"]


def frame_test():
    """Translate the origin and rotate the entire sky and observer together."""
    errors = []
    for r in greenwich():
        if r["field"] != "diagonal":
            continue
        up, mars, star, sun, ratio = directions(r)
        a = np.arctan2(up[1], up[0])
        rot = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])
        for par in (5, 10, 180):
            radius = np.sin(par / sky.ARCSECONDS)
            local = ratio * mars - radius * up
            planet_from_sun = ratio * mars - sun
            site_from_sun = radius * up - sun
            other = rot @ (planet_from_sun - site_from_sun)
            errors.append(
                abs(
                    sky.angle(local / np.linalg.norm(local), star)
                    - sky.angle(other / np.linalg.norm(other), rot @ star)
                )
            )
    return max(errors)


def gravity(rows):
    gaps = {r["line"]: r["gap"] for r in rows}
    for r in greenwich():
        if r["field"] != "diagonal":
            continue
        up, mars, star, *_ = directions(r)

        def component(fixed, moving, up=up):
            tangent = (fixed @ moving) * moving - fixed
            return (-up @ tangent) / np.linalg.norm(tangent)

        yield dict(
            line=r["line"],
            day=r["day"],
            star=r["star"],
            gap=gaps[r["line"]],
            mars_moving=component(star, mars),
            star_moving=component(mars, star),
            plane=abs(up @ np.cross(mars, star)) / np.linalg.norm(np.cross(mars, star)),
        )


def loading_tests(points):
    for day in sorted({r["day"] for r in points}):
        train = [r for r in points if r["day"] != day]
        check = [r for r in points if r["day"] == day]
        for key in ("mars_moving", "star_moving", "plane"):
            x = np.array([[1, r[key]] for r in train])
            intercept, slope = np.linalg.lstsq(x, [r["gap"] for r in train], rcond=None)[0]

            def rms(coef, check=check, intercept=intercept, key=key):
                return np.sqrt(
                    np.mean([(r["gap"] - intercept - coef * r[key]) ** 2 for r in check])
                )

            baseline = np.mean([r["gap"] for r in train])
            yield dict(
                held=day,
                model=key,
                train=len(train),
                test=len(check),
                intercept=intercept,
                slope=slope,
                rms=rms(slope),
                constant_rms=np.sqrt(np.mean([(r["gap"] - baseline) ** 2 for r in check])),
                zero_rms=np.sqrt(np.mean([r["gap"] ** 2 for r in check])),
            )


def comparison_stars():
    """Preserve the original endpoint settings within each interval."""
    air = sky.tycho_table()
    for campaign in log.CAMPAIGNS:
        readings = []
        spans = defaultdict(list)
        for r in dm.tycho_settings(campaign):
            up, mars, *_ = directions(r)
            altitude = np.rad2deg(np.arcsin(mars @ up))
            spans[r["day"], r["star"]].append((r["seconds"], r["value"], altitude))
            readings.append(dict(r, **dm.projection(r, "as directed", air)))
        for row in fp.intervals(readings):
            times, arcs, heights = np.array(spans[row["day"], row["star"]]).T
            difference = np.mean(heights[times >= 43200]) - np.mean(heights[times < 43200])
            yield dict(
                campaign=campaign,
                **row,
                longest_degree=max(arcs) / 3600,
                altitude_change=difference,
            )


def interval_tests(intervals):
    """Fit one solar parallax per campaign and selection with the Danish ratios."""
    for campaign in log.CAMPAIGNS:
        all_rows = [r for r in intervals if r["campaign"] == campaign]
        for rule in ("all", "short", "matched", "both"):
            subset = [
                r
                for r in all_rows
                if (rule in ("all", "matched") or r["longest_degree"] < 13)
                and (rule in ("all", "short") or abs(r["altitude_change"]) <= 5)
            ]
            omitted = dm.omissions(subset).values()
            yield dict(
                campaign=campaign,
                rule=rule,
                settings=sum(r["evening"] + r["morning"] for r in subset),
                intervals=len(subset),
                nights=len({r["day"] for r in subset}),
                solar=dm.scale(subset) if subset else "",
                omit_low=min(omitted, default=""),
                omit_high=max(omitted, default=""),
            )


def tycho():
    rows = log.readings("1582-83")
    return log.evaluate(log.LogSky("1582-83", held=log.holder(rows)), rows, sky.tycho_table())


def tycho_injection(p):
    records = tycho()
    x, _, _ = log.design(records)
    return np.linalg.pinv(x)[-1] @ (x[:, -1] * p + x[:, :-1] @ np.arange(x.shape[1] - 1))


def influence():
    records = tycho()
    for exclude in [(), *((key,) for key in TARGETS), TARGETS]:
        keep = [r for r in records if (r["row"]["night"], r["row"]["session"]) not in exclude]
        fit = log.fit(keep)
        se, required = log.session_error(keep)
        yield dict(
            omit=" ".join("/".join(k) for k in exclude) or "none",
            count=len(fit["used"]),
            blocks=fit["blocks"],
            parallax=fit["parallax"],
            scatter=fit["scatter"],
            session_error=se,
            indispensable=required,
        )


def recovery():
    """Wild residual sign trials. The unit of resampling is a whole session."""
    records = tycho()
    fit = log.fit(records)
    influence = defaultdict(float)
    for i, w, r in zip(fit["used"], fit["weights"], fit["remains"], strict=True):
        influence[records[i]["key"]] += w * r
    rng = np.random.default_rng(1583)
    signs = rng.choice([-1, 1], size=(40000, len(influence)))
    noise = signs @ np.array(list(influence.values()))
    cutoff = np.quantile(noise[:20000], 0.95)
    for injected in (0, 10, 25, 60, 120, 286):
        trial = noise[20000:] + injected
        low, high = np.quantile(trial, [0.025, 0.975])
        yield dict(
            injected=injected,
            sessions=len(influence),
            cutoff=cutoff,
            low=low,
            high=high,
            positive=np.mean(trial > cutoff),
        )


def reviewed_sessions(rows):
    offsets = {r["line"]: r for r in rows}
    with fp.INPUTS.open(encoding="utf8", newline="") as f:
        timed = fp.paired_settings(fp.pointings(fp.settings(csv.DictReader(f))))
    dates = []
    for r in timed:
        if r["field"] != "diagonal":
            continue
        row = offsets[r["line"]]
        dates.append(dict(row, day=r["day"], side="early" if r["seconds"] < 43200 else "late"))
    yield from drifts(dates)


def contacts():
    """Internal contacts in local apparent time, Mignard table 10. No orbit inputs."""

    def seconds(clock):
        h, m, s = map(int, clock.split(":"))
        return h * 3600 + m * 60 + s

    for station, a, b in [
        ("Vardö", "21:33:54", "03:27:08"),
        ("Kola", "21:45:47", "03:39:06"),
        ("Hudson Bay", "13:15:23", "19:00:47"),
        ("St Joseph", "12:17:27", "17:54:50"),
        ("Tahiti", "09:44:04", "15:14:08"),
    ]:
        yield dict(station=station, second=a, third=b, duration=(seconds(b) - seconds(a)) % 86400)


def cassini():
    """Conditional calculations from Cassini sections XXXIII and XXXIV."""
    paris, cayenne = np.deg2rad([59 + 40 / 60 + 15 / 3600, 15 + 47 / 60 + 5 / 3600])
    k = np.sin(paris) - np.sin(cayenne)
    before, after = np.deg2rad([15 * (4 + 24 / 60), 15 * (3 + 37 / 60)])
    # Equatorial projection at a colatitude of 41°10′, September 17.
    projected_baseline = np.sin(np.deg2rad(41 + 10 / 60)) * (np.sin(before) + np.sin(after))
    diff = (22.5 - 20.5) * 15
    return dict(
        factor=k,
        projected=15 / k,
        per_second=1 / k,
        paris_diurnal=diff * np.cos(np.deg2rad(11)) / projected_baseline,
        per_second_time=15 * np.cos(np.deg2rad(11)) / projected_baseline,
    )


# Opera Omnia XI pp. 181–183. February 21 is a conditional evening reading.
EXTRA = {
    21: [("1e65089d2c8ede5387d1", 32100, 14640), ("5ce6f7e09f38b6a22e4e", 31440, 14680)],
    27: [
        ("4d5bd92426b445569b07", 28380, 21690),
        ("749eb49218c63ef8d15e", 28080, 21720),
        ("d316e0301eb03f374649", 28230, 21690),
    ],
}


def verify_neighbors(db):
    import mars_parallax_select as late

    _, left = late.select(db)
    found = {
        r["id"]: (
            str(r["julian_date"]),
            str(r["hip"]),
            str(r["clock_seconds"]),
            str(r["separation_arcseconds_exact"]),
            r["daypart"],
        )
        for r in left
    }
    for day, items in EXTRA.items():
        for suffix, clock, arc in items:
            if found["assertion-v11-" + suffix] != (
                f"1587-02-{day}",
                "61941",
                str(clock),
                str(arc),
                "evening" if day == 27 else "",
            ):
                raise ValueError("Check February readings")


def february():
    """Wider neighboring nights, without changing the published three-day rule."""
    core = [r for r in log.readings("1587") if r["hip"] == "61941" and r["night"] == "1587-02-23"]
    middle = int(log.local(core[0])) + 0.5
    held = log.LogSky("1587", held=lambda moment: middle)
    for dates in [(21,), (27,), (21, 27)]:
        extra = [
            dict(
                id="assertion-v11-" + suffix,
                night=f"1587-02-{day}",
                hip="61941",
                clock_seconds=clock,
                separation_arcseconds_exact=arc,
                session="evening",
                clock_origin="noon",
            )
            for day in dates
            for suffix, clock, arc in EXTRA[day]
        ]
        records = log.evaluate(held, core + extra, sky.tycho_table())
        t = np.array([r["jd"] - middle for r in records])
        matrix = np.column_stack(
            [*(t**j for j in range(len(dates) + 1)), [r["factor"] for r in records]]
        )
        weights = np.linalg.pinv(matrix)[-1]
        yield dict(
            neighbors=" ".join(map(str, dates)),
            degree=len(dates),
            readings=len(t),
            parallax=weights @ np.array([r["left"] for r in records]),
            gain=np.linalg.norm(weights),
            extra_ids=" ".join(r["id"] for r in extra),
        )


def write_tables(out, rows, micro):
    out.mkdir(exist_ok=True, parents=True)
    points = list(gravity(rows))
    intervals = list(comparison_stars())
    for name, table in [
        ("offsets", groups(rows)),
        ("sessions", drifts(rows)),
        ("control", controls(rows)),
        ("table-control", controls(rows, dated=False)),
        ("micrometer", micrometer(micro)),
        ("inclination", points),
        ("prediction", loading_tests(points)),
        ("tycho", influence()),
        ("stars", intervals),
        ("star-tests", interval_tests(intervals)),
        ("february", february()),
        ("recovery", recovery()),
        ("reviewed", reviewed_sessions(rows)),
        ("contacts", contacts()),
        ("cassini", [cassini()]),
    ]:
        dm.write(
            out / (name + ".csv"),
            [
                {k: f"{v:.8f}" if isinstance(v, (float, np.floating)) else v for k, v in r.items()}
                for r in table
            ],
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--catalog", type=Path)
    parser.add_argument("--save-inputs", action="store_true")
    args = parser.parse_args()
    if args.save_inputs and not args.catalog:
        parser.error("Supply a catalog")
    if args.catalog:
        selected = select(args.catalog)
        if args.save_inputs:
            for path, table in zip([PAIRS, DERBY], selected, strict=True):
                dm.write(path, table)
        if selected != (read_pairs(), read_derby()):
            parser.error("Recheck optical inputs")
    write_tables(args.output, read_pairs(), read_derby())
    print("Frame difference (arcseconds)", frame_test())
