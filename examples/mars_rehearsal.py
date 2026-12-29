"""How a two-camera Mars signal responds to air, registration and a center error.

Distances and rates for the synthetic tests come from the Danish February trial.
Run with one positional argument, the output directory for tables and diagram.
"""

import argparse
import csv
from functools import cache
from pathlib import Path

import numpy as np

import optical_baseline as ob
import refraction_parallax as ref

ASSETS = Path(__file__).resolve().parents[1] / "docs/figures/optical"
AXIS = np.array([0.0, 0.0, 1.0])
RADIUS = 0.25
PIXEL = 1.0  # arcseconds per pixel at field center
SCALES = {"near": "tycho adopted mean", "far": "20 times Tycho"}


def read(name):
    with (ASSETS / name).open(encoding="utf8", newline="") as f:
        yield from csv.DictReader(f)


@cache
def forecast():
    return {
        (name, int(r["gregorian"][-2:])): r
        for r in read("mars-2027.csv")
        for name, scale in SCALES.items()
        if r["path"] == "as directed" and r["scale"] == scale
    }


def direction(row):
    a, b = np.radians([float(row["longitude"]), float(row["latitude"])])
    return np.array([np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)])


def rates():
    # A two-day average of the Danish angular path, for a timing illustration.
    a, b = (direction(forecast()["near", day]) for day in (18, 20))
    trial = ref.sky.angle(a, b) / (2 * 86400)
    log = [r for r in read("march-shifts.csv") if r["law"] == "none" and r["scale"] == "tycho"]
    if len(log) != 10:
        raise ValueError("Expected ten Mars–Arcturus readings")
    first, *_, last = sorted(log, key=lambda r: int(r["clock"]))
    observed = (float(last["measured"]) - float(first["measured"])) / (
        float(last["clock"]) - float(first["clock"])
    )
    return trial, observed


def scene(height, case):
    # Camera centers lie on a unit sphere. Both see the field axis at height h.
    z = np.sin(np.radians(height))
    y = np.sqrt(1 - RADIUS**2 - z**2)
    sites = np.array([[-RADIUS, y, z], [RADIUS, y, z]])
    if case == "null":
        rays = np.tile(AXIS, (2, 1))
    else:
        d = float(forecast()[case, 19]["mars_radii"])
        rays = ob.unit(d * AXIS - sites)
    return sites, rays


def pixels(rays):
    return rays[..., :2] / rays[..., 2:] * ob.ARC / PIXEL


@cache
def stars():
    # A half-degree square, with the center reserved for Mars.
    return ob.unit(
        [
            [x * 450 / ob.ARC, y * 450 / ob.ARC, 1.0]
            for x in range(-2, 3)
            for y in range(-2, 3)
            if x or y
        ]
    )


@cache
def rules():
    return {k: v[0] for k, v in ref.models().items()}


def image(sites, rays, air, extra=0.0, bias=0.0, turn=0.0):
    """Add fractional target-only lift at both sites and detector x error at A."""
    out = []
    unregistered = []
    residual = []
    for i, (site, mars, name) in enumerate(zip(sites, rays, air, strict=True)):
        law = rules()[name]
        field = np.array([ref.sky.raised(star, site, law) for star in stars()])
        disk = ref.sky.raised(mars, site, lambda h, fn=law: fn(h) * (1 + extra))
        unregistered.append(disk)
        a = np.radians(turn if i == 0 else 0.0)
        rotate = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
        target = pixels(disk) @ rotate
        if i == 0:
            target[0] += bias
        ray, rms = ob.plate(pixels(field) @ rotate, stars(), target, AXIS)
        out.append(ray)
        residual.append(rms)
    fitted = ob.signed_pair(sites, out)
    return dict(
        vacuum=ob.signed_pair(sites, rays)["along"],
        direct=ob.signed_pair(sites, unregistered)["along"],
        registered=fitted["along"],
        cross=fitted["cross"],
        star_rms_a=residual[0],
        star_rms_b=residual[1],
    )


def atmosphere():
    for h in (10, 13, 20, 30, 60):
        for case in ("null", "far", "near"):
            sites, rays = scene(h, case)
            for a, b in (
                ("none", "none"),
                ("Tycho", "Tycho"),
                ("readings", "readings"),
                ("Flamsteed", "Flamsteed"),
                ("Bennett", "Bennett"),
                ("warm", "cold"),
            ):
                for extra in (0.0, -0.01, 0.01) if a == "Bennett" else (0.0,):
                    yield dict(
                        height=h,
                        case=case,
                        air_a=a,
                        air_b=b,
                        extra=extra,
                        **image(sites, rays, (a, b), extra=extra),
                    )


def thresholds():
    speed, historical = rates()
    for first, last in (("null", "far"), ("far", "near"), ("near", "far"), ("null", "near")):
        p, q = [
            float(forecast()[c, 19]["mars_parallax"]) if c != "null" else 0.0 for c in (first, last)
        ]
        for baseline in (0.1, 0.5, 1.0):
            change = (q - p) * baseline
            yield dict(
                start=first,
                end=last,
                baseline=baseline,
                shift_in=p * baseline,
                shift_out=q * baseline,
                change=change,
                opposed_per_site=abs(change) / 2,
                scale_factor=q / p if p else None,
                assumed_baseline=baseline * p / q if p else None,
                rate_danish=speed,
                rate_log=historical,
                seconds_danish=abs(change) / speed,
                seconds_log=abs(change / historical),
            )


def detector():
    for case in ("null", "near", "far"):
        sites, rays = scene(30, case)
        for bias in (0.0, 2.0, 6.5, 124.0):
            for turn in (0, 90, 180):
                yield dict(
                    case=case,
                    height=30,
                    pixels=bias,
                    turn=turn,
                    **image(sites, rays, ("Bennett", "Bennett"), bias=bias, turn=turn),
                )


def save(out, name, rows):
    records = list(rows)
    with (out / ("mars-rehearsal-" + name + ".csv")).open("w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        w.writeheader()
        for r in records:
            w.writerow({k: f"{v:.9f}" if isinstance(v, float) else v for k, v in r.items()})


def diagram(out, records):
    """Plot the simulated near-scale field at the deliberately low angle."""
    names = {
        "Tycho": "Tycho's table",
        "readings": "Spica readings",
        "Flamsteed": "Flamsteed",
        "Bennett": "Standard air",
    }
    selected = [
        r
        for r in records
        if r["height"] == 13 and r["case"] == "near" and r["air_a"] in names and r["extra"] == 0
    ]
    brown = "#963908"
    teal = "#06645e"
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="820" height="352" '
        'viewBox="0 0 820 352" role="img" aria-labelledby="title desc">',
        '<title id="title">A simulated 130 arcsecond shift at 13 degrees altitude</title>',
        '<desc id="desc">Comparing only planet directions gives 1 to 46 arcseconds. '
        "Fitting 24 ideal stars recovers about 130 for all four rules.</desc>",
        '<rect width="820" height="352" fill="#fffefa"/>',
        '<g font-family="sans-serif" font-size="18" fill="#17354a">',
        '<text x="22" y="33" font-size="23" font-weight="bold">How much of the shift survives at 13°?</text>',
        '<text x="22" y="63">Simulation · 130.19″ before bending · half an Earth radius across the view</text>',
        f'<circle cx="30" cy="94" r="6" fill="{brown}"/>',
        '<text x="48" y="100">Mars directions alone</text>',
        f'<rect x="316" y="88" width="12" height="12" fill="{teal}"/>',
        '<text x="344" y="100">Mars against the same 24 stars</text>',
    ]
    for tick in range(0, 141, 20):
        x = 194 + 4 * tick
        parts.extend(
            (
                f'<path d="M{x} 119V308" stroke="#d0d9d8"/>',
                f'<text x="{x}" y="334" text-anchor="middle">{tick}″</text>',
            )
        )
    for i, r in enumerate(selected):
        label = names[r["air_a"]]
        y = 144 + 46 * i
        a, b = r["direct"], r["registered"]
        x1, x2 = 194 + 4 * a, 194 + 4 * b
        parts.extend(
            (
                f'<text x="22" y="{y + 6}">{label}</text>',
                f'<path d="M{x1 + 82:.2f} {y}H{x2:.2f}" stroke="#acbbbc" stroke-width="2"/>',
                f'<circle cx="{x1:.2f}" cy="{y}" r="7" fill="{brown}"/>',
                f'<text x="{x1 + 12:.2f}" y="{y + 6}" fill="{brown}">{a:.2f}″</text>',
                f'<rect x="{x2 - 6:.2f}" y="{y - 6}" width="12" height="12" fill="{teal}"/>',
                f'<text x="{x2 + 13:.2f}" y="{y + 6}" fill="{teal}">{b:.2f}″</text>',
            )
        )
    parts.append("</g></svg>")
    (out / "mars-rehearsal-air.svg").write_text("\n".join(parts) + "\n", encoding="utf8")


def write(out):
    out.mkdir(exist_ok=True, parents=True)
    air = list(atmosphere())
    save(out, "air", air)
    diagram(out, air)
    save(out, "errors", thresholds())
    save(out, "detector", detector())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    write(parser.parse_args().output)
