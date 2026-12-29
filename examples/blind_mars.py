"""Measure two-site fields without reading predictions, then compare a frozen run."""

import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from datetime import datetime
from io import StringIO
from pathlib import Path

import numpy as np
from scipy.spatial import QhullError
import optical_baseline as ob

FIELDS = ["group", "station", "epoch", "x", "y", "z", "role", "object", "u", "v", "dx", "dy", "dz"]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def table(data, fields):
    reader = csv.DictReader(StringIO(data.decode("utf-8-sig")))
    if reader.fieldnames != fields:
        raise ValueError("Expected columns " + ",".join(fields))
    for row in reader:
        if None in row or None in row.values() or not row["group"].strip():
            raise ValueError("Malformed row or missing group")
        yield row


def vector(row, fields):
    a = np.array([float(row[key]) for key in fields.split()])
    if not np.all(np.isfinite(a)):
        raise ValueError("Nonfinite input")
    return a


def field(rows):
    if len({r["epoch"] for r in rows}) != 1:
        raise ValueError("Mismatched epochs")
    stamp = datetime.fromisoformat(rows[0]["epoch"])
    if stamp.tzinfo is None:
        raise ValueError("Specify time zone")
    stations = defaultdict(dict)
    sites = {}
    for r in rows:
        side = r["station"]
        key = (r["role"], r["object"])
        if side not in ("A", "B") or key[0] not in ("fit", "check", "target") or not key[1].strip():
            raise ValueError("Invalid station, role or identifier")
        if any(k[1] == key[1] for k in stations[side]):
            raise ValueError("Repeated object")
        pos = vector(r, "x y z")
        if not np.array_equal(sites.setdefault(side, pos), pos):
            raise ValueError("Site moved within exposure")
        stations[side][key] = r
    if set(stations) != {"A", "B"} or stations["A"].keys() != stations["B"].keys():
        raise ValueError("Unmatched objects or stations")

    def keys(role):
        return sorted(k for k in stations["A"] if k[0] == role)

    fit, check, targets = map(keys, ("fit", "check", "target"))
    if len(fit) < 5 or len(check) < 3 or len(targets) != 1:
        raise ValueError("Require five fit stars, three checks and one target")
    directions = []
    for k in fit:
        a, b = [vector(stations[s][k], "dx dy dz") for s in "AB"]
        if not np.array_equal(a, b) or np.linalg.norm(a) == 0:
            raise ValueError("Mismatched reference axes")
        directions.append(a)
    axis = ob.unit(ob.unit(directions).sum(axis=0))
    pairs = defaultdict(list)
    quality = []
    for station in stations.values():
        coords = {k: vector(r, "u v") for k, r in station.items()}
        if len(set(map(tuple, coords.values()))) != len(coords):
            raise ValueError("Coincident image centers")
        stars = np.array([coords[k] for k in fit])
        for k in targets + check:
            ray, rms = ob.plate(stars, directions, coords[k], axis)
            pairs[k].append(ray)
        quality.append(rms)

    def signed(k):
        return ob.signed_pair([sites["A"], sites["B"]], pairs[k])

    result = signed(targets[0])
    controls = {k[1]: signed(k) for k in check}
    result.update(
        epoch=rows[0]["epoch"],
        fit_count=len(fit),
        rms=max(quality),
        checks=controls,
        worst_check=max(math.hypot(p["along"], p["cross"]) for p in controls.values()),
    )
    return result


def measure(data, limit):
    if not math.isfinite(limit) or limit <= 0:
        raise ValueError("Predeclare a positive control tolerance")
    groups = defaultdict(list)
    for row in table(data, FIELDS):
        groups[row["group"]].append(row)
    if not groups:
        raise ValueError("No groups")
    results = {}
    for label, rows in groups.items():
        try:
            r = field(rows)
            flags = [key for key in ("rms", "worst_check", "cross") if abs(r[key]) > limit]
            r["status"] = "review" if flags else "pass"
            r["reason"] = " ".join(flags)
        except (ValueError, QhullError, np.linalg.LinAlgError) as exc:
            r = dict(status="invalid", reason=str(exc).splitlines()[0])
        results[label] = r
    return dict(input_sha256=digest(data), limit_arcsec=limit, groups=results)


def freeze(data, limit):
    return (
        json.dumps(measure(data, limit), sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()


def reveal(frozen, receipt, key):
    if digest(frozen) != receipt:
        raise ValueError("Receipt mismatch")
    groups = json.loads(frozen)["groups"]
    forecasts = defaultdict(dict)
    for row in table(key, ["group", "model", "along_arcsec"]):
        group, label = row["group"], row["model"]
        number = float(row["along_arcsec"])
        if not label.strip() or label in forecasts[group] or not math.isfinite(number):
            raise ValueError("Invalid prediction")
        forecasts[group][label] = number
    if groups.keys() != forecasts.keys():
        raise ValueError("Missing or extra group in forecast file")
    if len({frozenset(models) for models in forecasts.values()}) != 1:
        raise ValueError("Each group needs the same candidate set")
    out = StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(
        [
            "group",
            "status",
            "reason",
            "along",
            "cross",
            "worst_check",
            "projected",
            "model",
            "prediction",
            "residual",
        ]
    )
    for group, r in groups.items():
        for label, prediction in forecasts[group].items():
            error = r["along"] - prediction if "along" in r else None
            w.writerow(
                [
                    group,
                    r["status"],
                    r["reason"],
                    r.get("along"),
                    r.get("cross"),
                    r.get("worst_check"),
                    r.get("projected"),
                    label,
                    prediction,
                    error,
                ]
            )
    return out.getvalue().encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    first = modes.add_parser("measure")
    first.add_argument("fields", type=Path)
    first.add_argument("output", type=Path)
    first.add_argument("--limit", type=float, required=True)
    second = modes.add_parser("reveal")
    second.add_argument("frozen", type=Path)
    second.add_argument("receipt")
    second.add_argument("predictions", type=Path)
    second.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.mode == "measure":
        payload = freeze(args.fields.read_bytes(), args.limit)
    else:
        payload = reveal(args.frozen.read_bytes(), args.receipt, args.predictions.read_bytes())
    with args.output.open("xb") as stream:
        stream.write(payload)
    print(digest(payload))
