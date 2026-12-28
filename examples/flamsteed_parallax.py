"""Repeated distances in Flamsteed's Historia Coelestis Britannica, volume I.

The position cache contains JPL Horizons geocentric ICRF astrometry, DE441.
For each Julian date use 06 UT to the following 12 UT at six-hour intervals,
the settings of mars_ephemeris with quantities 1,20 and targets 4 and 301.
"""

import argparse
import csv
import hashlib
import json
import re
import sqlite3
from collections import defaultdict
from contextlib import closing
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline

import hevelius_parallax as hv
import mars_parallax_1587 as sky
from solar_theory import equation_of_time

HERE = Path(__file__).resolve().parent
SOURCE = "flamsteed-historia-coelestis-vol1"
# Each interval starts with a written hour, or an explicit earlier anchor
# for a continued column. A new hour overrides the anchor.
PANELS = [
    ("1676-12-19", 9734, 9740, 7),
    ("1676-12-19", 9752, 9757, 16),
    ("1679-01-14", 9868, 9878, 7),
    ("1679-01-14", 9880, 9887, 16),
    ("1681-03-09", 10016, 10027, 8),
    ("1681-03-09", 10029, 10035, 15),
    ("1681-01-23", 17352, 17363, 8),
    ("1681-01-23", 17378, 17390, 16),
]
HIP = {
    "southern Horn of Taurus": 26451,
    "northern Horn of Taurus": 25428,
    "Capella": 24608,
    "Regulus": 49669,
    "γ Leonis": 50583,  # noqa: RUF001
    "η Leonis": 49583,
    "β Leonis": 57632,
    "σ Leonis": 55434,  # noqa: RUF001
    "ε Leonis": 47908,
}


INPUTS = HERE / "flamsteed-inputs.csv"


def selected(n, key):
    if n == 1793:
        return key == "marked:159"
    if n == 1799:
        return key in {"marked:418", "marked:491", "native:567", "marked:597"}
    if 25387 <= n <= 25392:
        return key in {"observed", "refracted", "comparison_epoch"}
    if n in (25905, 25906):
        return key in {"limb_distance", "center", "comparison_epoch"}
    if 2755 <= n < 7649:
        return key in ("diagonal", "screw_arc")
    if 24407 <= n <= 24816:
        return key.startswith(("argument_minute:", "revolutions:", "hundredths:"))
    if n == 8263:
        return key in ("screw", "diagonal", "screw_arc")
    if n == 24828:
        return key in (
            "marked:131",
            "marked:227",
            "marked:306",
            "marked:359",
            "native:295",
            "screw:183",
            "screw:209",
            "screw:276",
        )
    if any(start <= n <= stop for _, start, stop, _ in PANELS):
        return key in ("apparent", "corrected", "screw_arc", "diagonal", "screw")
    if 7792 <= n <= 7795 or 8069 <= n <= 8077:
        return key in ("screw_arc", "diagonal")
    if n in (1060, 1061, 1062):
        return key.startswith(("micrometer:", "marked:"))
    if n in (1128, 1129):
        return key in ("native", "marked:38")
    if n in (13008, 13014):
        return key == "corrected"
    return key.startswith("marked:") and n in (
        1087,
        1088,
        1090,
        1091,
        1100,
        1101,
        1102,
        1103,
        1105,
        13026,
        13027,
        13032,
    )


def inventory(path):
    path = Path(path).resolve()
    manifest = json.loads(path.with_name("manifest.json").read_text())
    expected = manifest.get("sqlite_sha256") or manifest["output_hashes"][path.name]
    with path.open("rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != expected:
            raise ValueError("Catalog differs from manifest")
    inputs = []
    scale = {}
    controls = defaultdict(dict)
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        for uid, loc, val, meta, obj, ref, expression in db.execute(
            """SELECT c.id,c.locator,c.value_exact,q.scientific_metadata_json,
                      c.subject,c.reference_object,c.expression
               FROM catalogue c JOIN quantities q ON q.id=c.id WHERE c.source_id=?""",
            (SOURCE,),
        ):
            n = int(re.search(r"line (\d+)", loc)[1])
            if 24407 <= n <= 24816:
                scale[loc.split(", line ")[1]] = (uid, val)
                continue
            if not (
                n in (1793, 1799, 8263, 24828, 25905, 25906)
                or 25387 <= n <= 25392
                or 1053 <= n <= 1132
                or 2755 <= n < 7649
                or 7792 <= n <= 7795
                or 8069 <= n <= 8077
                or 9734 <= n <= 10035
                or 12999 <= n <= 13032
                or 17340 <= n <= 17390
            ):
                continue
            fields = json.loads(meta)
            key = fields["field"]
            if key == "limb":
                key = "limb_distance"
            if "character " in loc:
                key += ":" + loc.split("character ")[1]
            if not selected(n, key):
                continue
            if 2755 <= n < 7649:
                if obj != "Fixed stars" or not loc.startswith(("Part II p.", "Part II,")):
                    raise ValueError("Unexpected comparison block")
                if val and "°" in expression:
                    if key in controls[n]:
                        raise ValueError("Repeated field on a fixed-star row")
                    controls[n][key] = (uid, val)
                continue
            anchor = (
                re.match(r"^(\d+)\^h\^", expression) if key in ("corrected", "apparent") else None
            )
            # The heading over Tycho's southern latitudes reads h and a prime.
            # Only the study tests a degree and minute interpretation.
            if key == "native:567" and (expression != "4¼" or val != "15300"):
                raise ValueError("Check the interval on page 27")
            if key == "native:295" and (expression != "12" or val != "12"):
                raise ValueError("Check the screw example on page 396")
            if key == "native" and (expression != {1128: "3 58 1/2", 1129: "4 10 1/2"}[n] or val):
                raise ValueError("Check the southern latitudes on page 16")
            inputs.append(
                dict(
                    line=n,
                    field=key,
                    id=uid,
                    value=val,
                    body=obj,
                    ref=ref,
                    unscaled=expression if key.startswith("native") else "",
                    limb=fields.get("limb"),
                    written_hour=anchor[1] if anchor else "",
                )
            )
    # Define the comparison band from the diagonals alone. Do not select
    # on the difference between scales or require a modern star identity.
    for n, pair in controls.items():
        if len(pair) == 2 and 9 * 3600 <= Fraction(pair["diagonal"][1]) < 13 * 3600:
            for key, (uid, val) in pair.items():
                inputs.append(
                    dict(
                        line=n,
                        field=key,
                        id=uid,
                        value=val,
                        body="Fixed stars",
                        ref="",
                        unscaled="",
                        limb="",
                        written_hour="",
                    )
                )
    if not inputs:
        raise ValueError("Flamsteed I is absent")
    # Select the minute from the reported arc, never by proximity to a
    # screw count. The worked example uses this whole-minute reference.
    for minute in {
        round(Fraction(r["value"]) / 60)
        for r in inputs
        if r["field"] == "screw_arc" and r["value"] and (r["line"] == 8263 or r["line"] >= 9868)
    }:
        anchor = lookup(minute)
        if anchor is None:
            continue
        n, col = anchor
        for j, key in [(1, "argument_minute"), (col, "revolutions"), (col + 1, "hundredths")]:
            uid, val = scale[f"{n}, column {j}"]
            if j == 1 and int(val) != minute % 60:
                raise ValueError("Check the scale row")
            if j == 1 and any(r["id"] == uid for r in inputs):
                continue
            inputs.append(
                dict(
                    line=n,
                    field=f"{key}:{j}",
                    id=uid,
                    value=val,
                    body="Sextant scale",
                    ref="",
                    limb="",
                    written_hour="",
                    unscaled="",
                )
            )
    return sorted(inputs, key=lambda r: (r["line"], r["field"]))


def settings(inputs):
    out = defaultdict(dict)
    for record in inputs:
        n, field = int(record["line"]), record["field"]
        row = out[n]
        if field in row or not selected(n, field):
            raise ValueError((n, field))
        value = record["value"]
        if field == "native:567" and (record["unscaled"], value) != ("4¼", "15300"):
            raise ValueError("Expected a printed interval of four and a quarter hours")
        if field == "native:295" and (record["unscaled"], value) != ("12", "12"):
            raise ValueError("Expected twelve hundredths of a revolution")
        if field == "native":
            degrees, minutes, fraction = map(Fraction, record["unscaled"].split())
            value = (degrees * 60 + minutes + fraction) * 60
        row[field] = (float(Fraction(value)) if value else None, record["id"])
        if record["written_hour"]:
            row["written_hour"] = int(record["written_hour"])
        for key in ("body", "ref", "limb"):
            v = record[key] or None
            if row.setdefault(key, v) != v:
                raise ValueError((n, key))
    return dict(out)


def lookup(minute):
    degree, offset = divmod(minute, 60)
    # The second leaf begins at 10° (BSB bsb10485039, canvas 465).
    # Each page repeats the preceding endpoint. Use its own zero row.
    if degree == 61 and offset > 5:
        return None
    for start, stop, line in (
        (0, 9, 24407),
        (10, 20, 24476),
        (21, 31, 24545),
        (32, 41, 24616),
        (42, 51, 24685),
        (52, 61, 24756),
    ):
        if start <= degree <= stop:
            return line + offset, 2 + (degree - start) * 2
    return None


def conversions(data):
    example = data[24828]
    parts = Fraction(example["native:295"][0])
    step = example["marked:306"][0] / float(parts)
    for n, row in sorted(data.items()):
        if n != 8263 and not any(a <= n <= b for _, a, b, _ in PANELS[2:]):
            continue
        arc = row.get("screw_arc", (None,))[0]
        turns = row.get("screw", (None,))[0]
        if arc is None or turns is None:
            continue
        minute = round(arc / 60)
        if not (anchor := lookup(minute)):
            continue
        line, col = anchor
        base = data[line]
        rev, whole = base[f"revolutions:{col}"]
        hundredths, part = base[f"hundredths:{col + 1}"]
        if rev is None or hundredths is None:
            continue
        delta = round(100 * turns) - (100 * rev + hundredths)
        result = minute * 60 + delta * step
        if n == 8263 and (
            delta != parts
            or result != example["marked:359"][0]
            or minute * 60 != example["marked:227"][0]
            or row["diagonal"][0] != example["marked:131"][0]
            or turns != example["screw:183"][0]
            or turns != example["screw:276"][0]
            or 100 * rev + hundredths != round(100 * example["screw:209"][0])
        ):
            raise ValueError("Check the Saturn example")
        yield dict(
            line=n,
            setting=row["screw"][1],
            minute=minute,
            whole_id=whole,
            parts_id=part,
            delta_parts=delta,
            recomputed=result,
            logged=arc,
            difference=result - arc,
        )


def positions():
    by_day = defaultdict(list)
    with (HERE / "flamsteed-positions.csv").open() as stream:
        for row in csv.DictReader(stream):
            by_day[row["old_style"]].append(row)
    result = {}
    for day, rows in by_day.items():
        epochs = [float(r["jd"]) for r in rows]
        vectors = [
            sky.unit(*np.deg2rad([float(r["ra"]), float(r["dec"])])) * float(r["au"]) for r in rows
        ]
        result[day] = CubicSpline(epochs, vectors, extrapolate=False)
    return result


def prediction(spline, day, seconds, hip, air=sky.STANDARD):
    # Noon-based apparent hours at Greenwich. Julian to Gregorian is ten
    # days for these observations. The mean epoch is in UT.
    t = hv.midnight(day) + 10.5 + seconds / 86400
    t -= equation_of_time(t)
    z = sky.unit(sky.sidereal(t, 0), np.deg2rad(51 + 28.6 / 60))
    r = spline(t)
    au = np.linalg.norm(r)
    u = sky.of_date(r / au, t)
    star = hv.star(hip, t)
    if not au > 0 or min(u @ z, star @ z) <= 0:
        raise ValueError((day, seconds, hip))

    def separation(p, bend=air):
        v = u - z * np.sin(p / hv.ARC)
        v /= np.linalg.norm(v)
        if bend:
            return sky.angle(sky.raised(v, z, bend), sky.raised(star, z, bend))
        return sky.angle(v, star)

    p = hv.ARC * np.arcsin(1 / (sky.AU_IN_EARTH_RADII * au))
    base = separation(0)
    return dict(
        base=base,
        refraction=base - separation(0, None),
        shift=separation(p) - base,
        parallax=p,
        au=au,
    )


def pointings(data):
    """Read the timed instrument settings independently of a planetary theory."""
    for day, start, stop, hour in PANELS:
        previous = None
        for n in range(start, stop + 1):
            r = data[n]
            # An uncertain minute does not cancel an explicitly printed hour.
            hour = r.get("written_hour", hour)
            lunar = r["body"] == "Moon"
            time, clock_id = r.get("corrected" if lunar else "apparent", (None, None))
            if time is None:
                continue
            seconds = 3600 * hour + time % 3600
            if previous is not None and seconds < previous:
                raise ValueError(f"Check clock continuity on line {n}")
            previous = seconds
            if r["ref"] not in HIP:
                continue
            for field in ("screw_arc", "diagonal"):
                value, uid = r.get(field, (None, None))
                if value is None:
                    continue
                yield dict(
                    day=day,
                    line=n,
                    body=r["body"],
                    star=r["ref"],
                    field=field,
                    seconds=seconds,
                    setting=uid,
                    clock=clock_id,
                    value=value,
                    limb={"near": -1, "far": 1, None: 0}[r["limb"]],
                )


def observations(data, shift=0, air=sky.STANDARD):
    cache = positions()
    for r in pointings(data):
        day = r["day"]
        g = prediction(cache[day], day, r["seconds"] + shift, HIP[r["star"]], air)
        yield dict(r, **g)


def intervals(observations):
    """Difference means within a star. Give both lunar limbs equal weight."""
    groups = defaultdict(lambda: [[], []])
    for r in observations:
        key = r["day"], r["star"], r["field"]
        groups[key][int(r["seconds"] >= 12 * 3600)].append(r)
    for (day, star, field), pair in groups.items():
        limbs = [-1, 1] if day == "1681-01-23" else [0]
        if any(not any(r["limb"] == limb for r in panel) for limb in limbs for panel in pair):
            continue

        def mean(panel, key, limbs=limbs):
            return np.mean(
                [np.mean([r[key] for r in panel if r["limb"] == limb]) for limb in limbs]
            )

        def diff(key, pair=pair):
            return mean(pair[1], key) - mean(pair[0], key)

        p = np.mean([mean(panel, "parallax") for panel in pair])
        yield dict(
            day=day,
            star=star,
            field=field,
            evening=len(pair[0]),
            morning=len(pair[1]),
            observed=diff("value"),
            motion=diff("base") - diff("refraction"),
            air=diff("refraction"),
            signal=diff("shift"),
            reference=p,
            remainder=diff("value") - diff("base"),
        )


def fit(rows):
    """One scale for model parallax with a free constant per comparison star."""
    x = np.array([r["signal"] / r["reference"] for r in rows])
    y = np.array([r["remainder"] for r in rows])
    if len(rows) < 2 or x @ x < 1e-8:
        raise ValueError("Insufficient independent contrasts")
    p = x @ y / (x @ x)
    se = np.linalg.norm(y - x * p) / np.sqrt((len(y) - 1) * (x @ x))
    return p, se


def paired_settings(rows):
    """Compare the two scales on the very same settings only."""
    rows = list(rows)
    both = defaultdict(set)
    for row in rows:
        both[row["line"]].add(row["field"])
    return [row for row in rows if len(both[row["line"]]) == 2]


def scale_offsets(data, obs):
    """Subtract readings of the same pointing without modeling its motion."""
    groups = {n: "Fixed stars" for n, r in data.items() if r["body"] == "Fixed stars"}
    for r in paired_settings(obs):
        if r["day"] == "1679-01-14":
            groups[r["line"]] = "Mars evening" if r["seconds"] < 43200 else "Mars morning"
    for n, group in sorted(groups.items()):
        d, did = data[n]["diagonal"]
        s, sid = data[n]["screw_arc"]
        if not 9 * 3600 <= d < 13 * 3600:
            raise ValueError("Pointing outside the comparison band")
        yield dict(
            sample=group,
            line=n,
            diagonal_id=did,
            screw_arc_id=sid,
            diagonal=d,
            screw_arc=s,
            difference=s - d,
        )


def other_comparisons(data):
    """Use the stated contacts, including the separate Oxford first contact."""

    def v(n, key):
        return data[n][key][0]

    predicted = v(1799, "marked:418")
    quadrature = v(1799, "marked:491")
    for label, difference in [
        ("from interval minus stated prediction", quadrature - v(1799, "native:567") - predicted),
        ("concave at 9:30 minus prediction", v(1793, "marked:159") - predicted),
        ("still concave about 10 minus prediction", v(1799, "marked:597") - predicted),
    ]:
        yield dict(
            comparison="Dichotomy",
            target="Moon",
            field=label,
            lines="1793–1799",
            result=difference,
            unit="seconds of time",
        )

    # These epochs are the summary table's, independent of the journal settings.
    for n, label in [(25387, "Regulus"), (25388, "Leo n"), (25389, "Leo gamma")]:
        for field in ("observed", "refracted"):
            evening = v(n, field)
            morning = v(n + 3, field)
            yield dict(
                comparison="Mars in the places table",
                target=label,
                field=field,
                lines=f"{n}, {n + 3}",
                result=None if evening is None else morning - evening,
                unit="arcsec",
            )
    for n, label in [(25905, "Regulus"), (25906, "Leo epsilon")]:
        yield dict(
            comparison="Limb minus center",
            target=label,
            field="far limb",
            lines=str(n),
            result=v(n, "limb_distance") - v(n, "center"),
            unit="arcsec",
        )
    for n, pair, parts, arc in [
        (1060, "Mars–S", 37, 44),
        (1061, "Mars–A", 18, 25),
        (1062, "A–S", 11, 18),
    ]:
        yield dict(
            comparison="Towneley conversion",
            target=pair,
            field="micrometer",
            lines=str(n),
            result=v(n, f"marked:{arc}") / v(n, f"micrometer:{parts}"),
            unit="arcsec per part",
        )
    for key, author in [("native", "Tycho (conditional)"), ("marked:38", "Hevelius")]:
        yield dict(
            comparison="Southern latitude difference",
            target="28 S minus 27 P",
            field=author,
            lines="1128–1129",
            result=v(1129, key) - v(1128, key),
            unit="arcsec",
        )
    semidiameter = v(1105, "marked:325")
    if 2 * semidiameter != v(1105, "marked:460"):
        raise ValueError("Check the remote-limb correction")
    for n, star, offset in [
        (1087, "p", 25),
        (1088, "s", 37),
        (1090, "p", 18),
        (1091, "s", 41),
        (1100, "p", 45),
        (1101, "s", 38),
        (1102, "s", 38),
        (1103, "p", 38),
    ]:
        yield dict(
            comparison="Derby center",
            target=star,
            field="remote limb",
            lines=str(n),
            result=v(n, f"marked:{offset}") - semidiameter,
            unit="arcsec",
        )
    for star, a, b in [
        ("δ Andromedae", 7792, 7794),
        ("bright Side of Perseus", 8069, 8074),
        ("α Ursae Majoris", 8071, 8076),  # noqa: RUF001
    ]:
        for field in ("diagonal", "screw_arc"):

            def pair(n, field=field):
                return (v(n, field) + v(n + 1, field)) / 2

            yield dict(
                comparison="Comet distance change",
                target=star,
                field=field,
                lines=f"{a}-{a + 1}, {b}-{b + 1}",
                result=pair(b) - pair(a),
                unit="arcsec",
            )

    greenwich = (12 * 3600 + v(13008, "corrected"), 13 * 3600 + v(13014, "corrected"))
    oxford = (12 * 3600 + v(13026, "marked:3"), v(13027, "marked:3"))
    danzig = (v(13032, "marked:76"), v(13032, "marked:115"))
    for site, contacts, offsets, sign in [
        ("Oxford", oxford, (341, 491), -1),
        ("Danzig", danzig, (389, 440), 1),
    ]:
        for j, phase in enumerate(("immersion", "emersion")):
            raw = sign * (contacts[j] - greenwich[j])
            reduced = v(13032, f"marked:{offsets[j]}")
            for kind, value in [
                ("clock difference", raw),
                ("meridian difference", reduced),
                ("implied adjustment", reduced - raw),
            ]:
                yield dict(
                    comparison=kind,
                    target=site,
                    field=phase,
                    lines="13008–13032",
                    result=value,
                    unit="seconds of time",
                )


def main(path, output, save_inputs=None):
    if path:
        inputs = inventory(path)
    else:
        with INPUTS.open(encoding="utf-8", newline="") as source:
            inputs = list(csv.DictReader(source))
    data = settings(inputs)
    obs = list(observations(data))
    pairs = list(intervals(obs))
    output.mkdir(exist_ok=True, parents=True)
    hv.write(output / "settings.csv", obs)
    hv.write(output / "offsets.csv", list(scale_offsets(data, obs)))
    calibration = list(conversions(data))
    hv.write(output / "conversion.csv", calibration)
    converted = {r["line"]: r["recomputed"] for r in calibration}
    hv.write(output / "intervals.csv", pairs)
    hv.write(output / "comparisons.csv", list(other_comparisons(data)))
    estimates = []
    for scenario, shift, air in [
        ("standard", 0, sky.STANDARD),
        ("early", -60, sky.STANDARD),
        ("late", 60, sky.STANDARD),
        ("no refraction", 0, None),
        ("paired", 0, sky.STANDARD),
        ("from turns", 0, sky.STANDARD),
        ("gamma at 08h16m", 0, sky.STANDARD),
        ("gamma at 08h17m", 0, sky.STANDARD),
    ]:
        grouped = defaultdict(list)
        if scenario == "from turns":
            selection = [
                dict(r, value=converted[r["line"]])
                for r in obs
                if r["field"] == "screw_arc" and r["line"] in converted
            ]
        elif scenario.startswith("gamma at "):
            # The denominator at 08h16m on p. 149 is damaged in both copies.
            # Test both ends of that minute without changing the source clock.
            time, uid = data[9873]["apparent"]
            if time is not None or data[9873]["ref"] != "γ Leonis":  # noqa: RUF001
                raise ValueError("Recheck the queried January setting")
            minute = 16 if scenario.endswith("16m") else 17
            trial = {**data, 9873: dict(data[9873], apparent=(60 * minute, uid))}
            selection = (r for r in observations(trial) if r["day"] == "1679-01-14")
        elif scenario == "paired":
            selection = paired_settings(obs)
        else:
            selection = observations(data, shift, air)
        for r in intervals(selection):
            grouped[r["day"], r["field"]].append(r)
        for (day, field), rows in grouped.items():
            if len(rows) < 2:
                continue
            p, se = fit(rows)
            reference = np.mean([r["reference"] for r in rows])
            # Small-angle conversion to 1 AU, conditional on the adopted
            # modern ratio of the two distances. Negative slopes remain signed.
            solar = p * hv.ARC / sky.AU_IN_EARTH_RADII / reference if day != "1681-01-23" else ""
            estimates.append(
                dict(
                    day=day,
                    field=field,
                    scenario=scenario,
                    stars=len(rows),
                    arcsec=p,
                    formal_se=se,
                    reference=reference,
                    solar=solar,
                )
            )
            if scenario == "standard":
                print(day, field, len(rows), round(p, 2), round(se, 2), round(reference, 2))
    hv.write(output / "fits.csv", estimates)
    if save_inputs:
        hv.write(save_inputs, inputs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--catalog", type=Path, help="select from a catalog with manifest.json")
    parser.add_argument("--save-inputs", type=Path, help="save the selected catalog rows")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.save_inputs and not args.catalog:
        parser.error("--save-inputs requires --catalog")
    main(args.catalog, args.output, args.save_inputs)
