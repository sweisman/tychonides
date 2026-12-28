"""Simultaneous sight lines and single-site distance tests, with no ephemeris.

Positions in Earth radii and optical directions must use the same axes.
The CLI accepts corrected sight lines, not uncalibrated detector pixels.
"""

import argparse
import csv
from collections import defaultdict
from pathlib import Path
import numpy as np

ARC = 180 * 3600 / np.pi


def unit(v):
    a = np.asarray(v, dtype=float)
    length = np.linalg.norm(a, axis=-1, keepdims=True)
    if np.any(length == 0) or not np.isfinite(length).all():
        raise ValueError("Direction is undefined")
    return a / length


def plate(pixels, directions, center, axis):
    """Fit a local affine plate in gnomonic coordinates. Leave each star out once."""
    from scipy.spatial import Delaunay

    pixels = np.asarray(pixels, dtype=float)
    stars = unit(directions)
    if len(stars) < 5 or pixels.shape != (len(stars), 2) or stars.shape != (len(stars), 3):
        raise ValueError("Use at least five matched stars")
    z = unit(axis)
    x = unit(np.cross(np.eye(3)[np.argmin(abs(z))], z))
    basis = np.column_stack((x, np.cross(z, x)))
    if np.any(stars @ z <= 0):
        raise ValueError("Star behind plate")
    plane = stars @ basis / (stars @ z)[:, None]
    design = np.c_[pixels, np.ones(len(pixels))]

    def solve(keep):
        coeff, _, rank, _ = np.linalg.lstsq(design[keep], plane[keep], rcond=None)
        if rank < 3:
            raise ValueError("Degenerate calibration")
        return coeff

    full = solve(slice(None))
    if Delaunay(pixels).find_simplex(center) < 0:
        raise ValueError("Outside reference field")
    residuals = []
    for i, vec in enumerate(stars):
        held = unit(z + basis @ (design[i] @ solve(np.arange(len(stars)) != i)))
        residuals.append(np.arctan2(np.linalg.norm(np.cross(vec, held)), vec @ held) * ARC)
    ray = unit(z + basis @ (np.r_[center, 1] @ full))
    return ray, float(np.sqrt(np.mean(np.square(residuals))))


def signed_pair(sites, rays):
    """First-order angular displacement parallel and perpendicular to a two-site baseline."""
    sites = np.asarray(sites, dtype=float)
    rays = unit(rays)
    if sites.shape != (2, 3) or rays.shape != (2, 3) or not np.isfinite(sites).all():
        raise ValueError("Use exactly two sites and two directions")
    if rays[0] @ rays[1] <= 0:
        raise ValueError("Directions must share a field")
    center = unit(rays[0] + rays[1])
    chord = sites[1] - sites[0]
    projected = chord - (chord @ center) * center
    length = np.linalg.norm(projected)
    if length < 1e-10:
        raise ValueError("No transverse baseline")
    tangent = projected / length
    delta = rays[0] - rays[1]
    # Convert the chord on the unit sphere to its angle. Keep zero and either sign.
    angle = 2 * np.arctan2(np.linalg.norm(delta), np.linalg.norm(rays[0] + rays[1]))
    shift = delta * (ARC / np.sinc(angle / (2 * np.pi)))
    along = shift @ tangent
    return dict(
        projected=length,
        along=along,
        cross=shift @ np.cross(center, tangent),
        parallax=along / length,
    )


def intersect(sites, rays):
    """Solve all line projections by SVD. A physical solution is forward on every ray."""
    sites = np.asarray(sites, dtype=float)
    rays = unit(rays)
    if (
        len(sites) < 2
        or sites.shape != (len(sites), 3)
        or rays.shape != sites.shape
        or not np.isfinite(sites).all()
    ):
        raise ValueError("Need paired positions and directions")
    if len(np.unique(sites, axis=0)) != len(sites):
        raise ValueError("One direction per site")
    proj = np.eye(3) - rays[:, :, None] * rays[:, None, :]
    b = np.einsum("ijk,ik->ij", proj, sites)
    point, _, rank, s = np.linalg.lstsq(proj.reshape(-1, 3), b.ravel(), rcond=None)
    delta = point - sites
    if rank != 3 or s[-1] / s[0] < 1e-10 or np.any(np.sum(delta * rays, axis=1) <= 0):
        raise ValueError("Parallel or divergent sight lines")
    distance = np.linalg.norm(point)
    if distance <= 1:
        raise ValueError("Intersection inside Earth")
    miss = np.linalg.norm(np.cross(delta, rays), axis=1)
    return dict(
        point=point,
        distance=distance,
        parallax=np.arcsin(1 / distance) * ARC,
        miss=max(miss),
        condition=s[0] / s[-1],
    )


def single(hours, factors, angles):
    """Fit smooth local angular motion and signed parallax in one tangent coordinate."""
    t = np.asarray(hours, dtype=float)
    x = np.asarray(factors, dtype=float)
    y = np.asarray(angles, dtype=float)
    if len(np.unique(t)) < 5 or not np.isfinite([t, x, y]).all():
        raise ValueError("Need five distinct epochs")
    t = (t - np.mean(t)) / np.ptp(t)
    design = np.column_stack((np.ones_like(t), t, t * t, x))
    fit, _, rank, s = np.linalg.lstsq(design, y, rcond=None)
    if rank < 4:
        raise ValueError("Motion and parallax are inseparable")
    residual = y - design @ fit
    return dict(
        parallax=fit[-1],
        rms=np.sqrt(np.mean(residual**2)),
        noise_gain=np.linalg.norm(np.linalg.pinv(design)[-1]),
        condition=s[0] / s[-1],
    )


def trials():
    """Symmetric synthetic sites. One arcsecond independent noise in the baseline direction."""
    rng = np.random.default_rng(271828)
    for baseline in (0.1, 0.5, 1.0):
        a = baseline / 2
        h = np.sqrt(1 - a * a)
        sites = np.array([[-a, 0, h], [a, 0, h]])
        for injected in (5, 10, 20, 180):
            distance = 1 / np.sin(injected / ARC)
            rays = np.array([0, 0, distance]) - sites
            fitted = intersect(sites, rays)
            half = np.arctan2(a, distance - h)
            draws = half + rng.normal(size=(20000, 2)).mean(axis=1) / ARC
            # Keep negative angular disparities when computing quantiles.
            p = ARC * np.arcsin(np.sin(draws) / (a * np.cos(draws) + h * np.sin(draws)))
            lower, upper = np.quantile(p, [0.025, 0.975])
            yield dict(
                baseline=baseline,
                injected=injected,
                split=2 * half * ARC,
                recovered=fitted["parallax"],
                miss=fitted["miss"],
                condition=fitted["condition"],
                low=lower,
                high=upper,
                nonpositive=np.mean(p <= 0),
            )


def reduce_groups(file, kind):
    groups = defaultdict(list)
    with file.open(encoding="utf8", newline="") as f:
        for row in csv.DictReader(f):
            if not row["group"].strip():
                raise ValueError("Missing group")
            groups[row["group"]].append(row)
    for group, rows in groups.items():

        def columns(names, rows=rows):
            return np.array([[float(r[k]) for k in names.split()] for r in rows])

        if kind in ("sites", "pair"):
            if len({r["epoch"] for r in rows}) != 1 or not rows[0]["epoch"].strip():
                raise ValueError("Use one synchronized epoch per group")
            solve = signed_pair if kind == "pair" else intersect
            result = solve(columns("x y z"), columns("dx dy dz"))
            result.pop("point", None)
        else:
            result = single(*columns("hour factor angle").T)
        yield dict(group=group, **result)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--synthetic", action="store_true")
    mode.add_argument("--sites", type=Path)
    mode.add_argument("--pair", type=Path)
    mode.add_argument("--single", type=Path)
    args = p.parse_args()
    if args.synthetic:
        rows = list(trials())
    else:
        kind = next(k for k in ("pair", "sites", "single") if getattr(args, k))
        rows = list(reduce_groups(getattr(args, kind), kind))
    if not rows:
        p.error("No groups found")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
