"""Separate synthetic coordinator for the two-stage Mars exercise."""

import argparse
import csv
from io import StringIO
from pathlib import Path

import numpy as np

import blind_mars as blind
import mars_rehearsal as sim

# Trial, underlying geometry, disk bias in A pixels, camera turn, atmosphere, fault.
CASES = [
    ("F01", "far", 0, 0, "Bennett", ""),
    ("F02", "null", 6.5, 0, "none", ""),
    ("F03", "near", 0, 0, "Bennett", ""),
    ("F04", "null", 0, 0, "none", ""),
    ("F05", "null", 6.5, 180, "none", ""),
    ("F06", "near", -123.47, 0, "none", ""),
    ("F07", "far", 0, 0, "none", "distortion"),
    ("F08", "null", 0, 0, "none", "late"),
    ("F09", "far", 0, 0, "none", "bad check"),
    ("F10", "near", -123.47, 180, "none", ""),
    ("F11", "far", 6.5, 90, "none", ""),
    ("F12", "far", 0, 0, "none", "outside"),
]


def exercise():
    fields = StringIO()
    forecasts = StringIO()
    data = csv.writer(fields, lineterminator="\n")
    key = csv.writer(forecasts, lineterminator="\n")
    data.writerow(blind.FIELDS)
    key.writerow(["group", "model", "along_arcsec"])
    shifts = {}
    for case in ("null", "near", "far"):
        sites, rays = sim.scene(10, case)
        shifts[case] = sim.ob.signed_pair(sites, rays)["along"]
    for group, case, bias, turn, air, fault in CASES:
        sites, rays = sim.scene(10, case)
        for model, shift in shifts.items():
            key.writerow([group, model, shift])
        for j, station in enumerate("AB"):
            # Fixed dummy epoch for testing the paired timestamp check.
            stamp = "2000-01-01T00:00:00Z"
            if fault == "late" and j:
                stamp = "2000-01-01T00:00:02Z"
            theta = np.deg2rad(turn if j == 0 else 0)
            rotation = np.array([[np.cos(theta), np.sin(theta)], [-np.sin(theta), np.cos(theta)]])
            for i, ray in enumerate([*sim.stars(), rays[j]]):
                name = f"S{i:02d}"
                role = "fit" if max(abs(sim.pixels(ray))) > 700 else "check"
                if i == len(sim.stars()):
                    name, role = "disk", "target"
                pixel = sim.pixels(sim.ref.sky.raised(ray, sites[j], sim.rules()[air])) @ rotation
                if j == 0:
                    if role == "target":
                        pixel[0] += bias if fault != "outside" else 1800
                    if role == "check" and fault == "bad check":
                        pixel[0] += 3
                    if fault == "distortion":
                        pixel[0] += 6.5 * (pixel[0] / 900) ** 2
                data.writerow(
                    [
                        group,
                        station,
                        stamp,
                        *sites[j],
                        role,
                        name,
                        *pixel,
                        *(ray if role == "fit" else [""] * 3),
                    ]
                )
    return fields.getvalue().encode(), forecasts.getvalue().encode()


def write(out):
    out.mkdir(parents=True, exist_ok=True)
    fields, forecasts = exercise()
    frozen = blind.freeze(fields, 1)
    revealed = blind.reveal(frozen, blind.digest(frozen), forecasts)
    for name, payload in (("fields", fields), ("key", forecasts), ("results", revealed)):
        (out / ("blind-" + name + ".csv")).write_bytes(payload)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    write(parser.parse_args().output)
