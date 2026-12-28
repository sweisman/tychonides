"""Reconstruct the annual-orb examples and the latitude tables in Astronomia Danica."""

import argparse
import json
import math
import sqlite3
from collections import defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path

from danica_readings import reading, revisions
import longomontanus_mars as mars
from lunar_inequalities import read, write

HERE = Path(__file__).resolve().parent
INPUT = HERE / "longomontanus-mars-table-inputs.csv"
OUTPUT = HERE.parent / "docs/figures"


def select(db):
    rows = []
    for key, page, expression, current, role, data in db.execute(
        "SELECT c.id,c.printed_page,c.expression,c.value_exact,c.role,s.value_json FROM catalogue c "
        "JOIN quantity_contexts q ON q.id=c.id JOIN contexts s USING(context_id,scope_id) "
        "WHERE c.source_id='longomontanus-astronomia-danica' AND "
        "json_extract(s.value_json,'$.study')='mars-orb-tables'"
    ):
        ctx = json.loads(data)
        value = ctx["reviewed_value_exact"]
        if key in revisions():
            if (ctx["table_section"], ctx["column_meaning"], ctx["reviewed_unit"]) != (
                "latitude table",
                "south",
                "arcsecond",
            ):
                raise ValueError(f"Unexpected Mars table revision for {key}")
            # The context identifies the original selection. Its stored value
            # predates the new reading of the southern limit on page 394.
            argument = ctx["row_argument"].removeprefix("0.")
            expression, value = reading(key, expression, current, page, argument, role)
        rows.append(
            dict(
                section=ctx["table_section"],
                argument=ctx["row_argument"],
                item=ctx["column_meaning"],
                id=key,
                page=page,
                expression=expression,
                value_exact=value,
                unit=ctx["reviewed_unit"],
            )
        )
    if len(rows) != 602:
        raise ValueError("Expected the reviewed 602 table cells and source arguments")
    return sorted(rows, key=lambda r: (r["section"], r["argument"], r["item"]))


def orb_rows(groups):
    for day, r in sorted(groups.items()):
        obs, ecc, solar = (
            float(r[k]) for k in ("observed longitude", "eccentric longitude", "solar longitude")
        )
        distance = float(r["eccentric distance"]) / 1e6
        turn = math.radians(obs - ecc)
        # Resolve the printed elongation directly also when it goes through zero longitude.
        from_obs = distance * math.sin(turn) / math.sin(math.radians(solar - obs))
        signed = math.copysign(float(r["commutation"]), math.sin(turn))
        from_table = (
            distance
            * math.sin(math.radians(signed))
            / math.sin(math.radians(float(r["annual anomaly"]) - signed))
        )
        days = mars.ls.day_count(date.fromisoformat(day))
        mean, anomaly = mars.sun().mean(days)
        result = dict(
            julian_date=day,
            printed_radius=int(r["printed semidiameter"]),
            radius_from_observed_longitude=round(from_obs * 100000, 2),
            radius_from_printed_angles=round(from_table * 100000, 2),
        )
        for name, theory in mars.theories().items():
            radius = theory.semidiameter(solar - (mean - anomaly), ecc - theory.apogee(days))
            result["radius_" + name.replace(" ", "_")] = round(radius * 100000, 2)
        yield result


def table_latitudes(groups, geometry):
    table = {}
    results = []
    inc = math.radians(float(geometry["inclination"]) / 3600)
    annual = geometry["mean annual semidiameter"] / 1e6
    for arg, columns in sorted(groups.items()):
        panel, degree = map(int, arg.split("."))
        angle = 30 * panel + degree
        # At a shared boundary use the head of the later panel for lookup.
        # Both printed rows are retained in the recomputation below.
        table[panel, degree] = columns
        for side in ("north", "south"):
            radius = geometry[f"distance at {side}ern limit"] / 1e5
            projected = radius * math.cos(inc)
            a = math.radians(angle)
            line_of_sight = math.hypot(projected + annual * math.cos(a), annual * math.sin(a))
            computed = math.degrees(math.atan2(radius * math.sin(inc), line_of_sight)) * 60
            printed = float(columns[side]) / 60
            results.append(
                dict(
                    panel=panel,
                    degree=degree,
                    annual_anomaly=angle,
                    latitude=side,
                    printed_arcmin=printed,
                    geometry_arcmin=round(computed, 3),
                    printed_minus_geometry_arcmin=round(printed - computed, 3),
                )
            )
    if set(table) != {(panel, degree) for panel in range(6) for degree in range(31)}:
        raise ValueError("The latitude table does not cover the full arc")
    return table, results


def interpolate(table, degrees, column):
    arc = degrees % 360
    arg = min(arc, 360 - arc)
    panel = min(5, int(arg // 30))
    local = arg - 30 * panel
    start, end = math.floor(local), math.ceil(local)
    return float(table[panel, start][column]) + (local - start) * float(
        table[panel, end][column] - table[panel, start][column]
    )


def latitude(table, from_node, anomaly):
    side = "north" if from_node % 360 < 180 else "south"
    maximum = interpolate(table, anomaly, side) / 60
    proportion = interpolate(table, from_node, "proportion")
    return maximum * proportion * (1 if side == "north" else -1)


def calculate(rows):
    groups = defaultdict(lambda: defaultdict(dict))
    for row in rows:
        group = groups[row["section"]][row["argument"]]
        if row["item"] in group:
            raise ValueError("Repeated table cell")
        group[row["item"]] = Fraction(row["value_exact"])
    orbs = list(orb_rows(groups["annual orb"]))
    table, comparisons = table_latitudes(groups["latitude table"], groups["geometry"][""])
    ex = groups["worked latitude"]["1587-01-15"]
    anomaly, node = float(ex["annual anomaly"]) / 3600, float(ex["from node"]) / 3600
    worked = [
        dict(
            calculation="interpolated north limit in arcminutes",
            value=round(interpolate(table, anomaly, "north") / 60, 4),
        ),
        dict(
            calculation="interpolated proportional minutes",
            value=round(interpolate(table, node, "proportion") * 60, 4),
        ),
        dict(
            calculation="interpolated latitude in arcminutes",
            value=round(latitude(table, node, anomaly), 4),
        ),
        dict(
            calculation="printed factors multiplied in arcminutes",
            value=float(ex["maximum north"] * ex["proportion"] / 60),
        ),
        dict(
            calculation="printed final latitude in arcminutes",
            value=round(float(ex["published latitude"]) / 60, 4),
        ),
    ]
    pair = groups["Kepler pair"]["1585 and 1590"]
    worked.append(
        dict(
            calculation="scaled difference of Kepler's radii in parts",
            value=float(
                (pair["first radius"] - pair["second radius"]) * pair["eccentric distance"] / 100000
            ),
        )
    )
    log_rows = []
    theo = mars.theories()["as directed"]
    for row in mars.observations():
        if not row["latitude_arcseconds_exact"]:
            continue
        pos = theo.place(mars.table_days(row["jd_ut"]))
        observed = float(Fraction(row["latitude_arcseconds_exact"])) / 60
        tabular = latitude(table, pos["eccentric"] - pos["node"], pos["annual_anomaly"])
        geometrical = 60 * pos["latitude"]
        log_rows.append(
            dict(
                julian_date=row["julian_date"],
                latitude_id=row["latitude_id"],
                time_basis=row["time_basis"],
                observed_arcmin=round(observed, 4),
                tabular_arcmin=round(tabular, 4),
                geometry_arcmin=round(geometrical, 4),
                tabular_minus_log_arcmin=round(tabular - observed, 4),
                geometry_minus_log_arcmin=round(geometrical - observed, 4),
            )
        )
    return {
        "annual-orb": orbs,
        "latitude-canon": comparisons,
        "latitude-worked": worked,
        "latitude-logs": log_rows,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--select", type=Path, metavar="CATALOG")
    args = parser.parse_args()
    if args.select:
        with sqlite3.connect(args.select.resolve().as_uri() + "?mode=ro", uri=True) as db:
            write(INPUT, select(db))
    for name, rows in calculate(read(INPUT)).items():
        write(OUTPUT / f"mars-{name}.csv", rows)
