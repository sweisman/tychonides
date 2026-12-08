"""Compare Riccioli's ten tabular solar places with the observations in chapters VIII and XVI."""

import argparse
import csv
import math
import sqlite3
from collections import defaultdict
from contextlib import closing
from datetime import date
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUT = HERE / "san-petronio-inputs.csv"
OUTPUT = HERE.parent / "docs/figures/san-petronio.csv"
SOURCE = "riccioli-astronomia-reformata"
POLE = 44 * 3600 + 30 * 60 + 20
OBLIQUITY = 23 * 3600 + 30 * 60 + 20
SIGN_START = {"♈": 0, "♍": 150, "♎": 180, "♓": 330}


def inputs(db=None):
    sessions = defaultdict(dict)
    seen = set()
    with INPUT.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            field, identifier = row["field"], row["quantity_id"]
            fields = sessions[row["date"]]
            if identifier in seen or field in fields:
                raise ValueError(f"Duplicate source record or field: {identifier}")
            seen.add(identifier)
            if db is not None:
                keys = (
                    "printed_page",
                    "expression",
                    "unit",
                    "value_exact",
                    "signed_value_exact",
                    "role",
                )
                record = db.execute(
                    """SELECT a.printed_page,a.expression,a.unit,a.value_exact,a.signed_value_exact,a.role,
                              json_extract(q.original_json,'$.normalized.zodiac_longitude_degrees'),
                              json_extract(c.value_json,'$.year'),json_extract(c.value_json,'$.month_name'),
                              json_extract(c.value_json,'$.day')
                       FROM catalogue a JOIN quantities q USING(id)
                       LEFT JOIN contexts c ON c.source_id=q.source_id
                         AND c.context_id=json_extract(q.scientific_metadata_json,'$.source_date_claim_ids[0]')
                       WHERE a.source_id=? AND a.id=?""",
                    (SOURCE, identifier),
                ).fetchone()
                if record is None or [str(v) if v is not None else "" for v in record[:6]] != [
                    row[k] for k in keys
                ]:
                    raise ValueError(f"Catalog mismatch for {identifier}")
                if field in ("gnomon_longitude", "prediction", "summary_observed") and Fraction(
                    record[6]
                ) * 3600 != longitude(row):
                    raise ValueError(f"Zodiac longitude mismatch for {identifier}")
                if field in ("summary_observed", "prediction", "printed_difference"):
                    day = date.fromisoformat(row["date"])
                    if record[7:] != (day.year, {3: "March", 9: "September"}[day.month], day.day):
                        raise ValueError(f"Summary date mismatch for {identifier}")
            fields[field] = row
    return sessions


def magnitude(row):
    return Fraction(row["value_exact"])


def longitude(row):
    return SIGN_START[row["qualifier"]] * 3600 + magnitude(row)


def reduce_day(day, fields):
    observed = longitude(fields["summary_observed"])
    prediction = longitude(fields["prediction"])
    gnomon = longitude(fields["gnomon_longitude"])
    declination = Fraction(fields["declination"]["signed_value_exact"])
    z_lower = magnitude(fields["lower_zenith_distance"])
    z_upper = magnitude(fields["upper_zenith_distance"])
    center = magnitude(fields["center_zenith_distance"])
    adopted = magnitude(
        fields.get("revised_center_zenith_distance", fields["center_zenith_distance"])
    )

    # Near Aries take the ascending branch, near Libra the descending branch.
    ratio = math.sin(math.radians(declination / 3600)) / math.sin(math.radians(OBLIQUITY / 3600))
    principal = math.degrees(math.asin(ratio))
    autumn = fields["gnomon_longitude"]["qualifier"] in ("♍", "♎")
    from_declination = ((180 - principal) if autumn else principal) % 360 * 3600
    printed = fields["printed_difference"]
    result = dict(
        date=day,
        signed_printed_difference_arcsec={"d": -1, "e": 1}[printed["qualifier"]]
        * magnitude(printed),
        prediction_minus_summary_arcsec=prediction - observed,
        prediction_minus_ch8_arcsec=prediction - gnomon,
        summary_minus_ch8_arcsec=observed - gnomon,
        limb_midpoint_arcsec=(z_lower + z_upper) / 2,
        printed_center_minus_midpoint_arcsec=center - (z_lower + z_upper) / 2,
        declination_from_adopted_center_minus_printed_arcsec=POLE - adopted - declination,
        longitude_from_printed_declination_minus_ch8_arcsec=round(from_declination - gnomon, 2),
    )
    for limb in ("lower", "upper"):
        tangent = magnitude(fields[f"{limb}_tangent"])
        angle = math.degrees(math.atan(tangent / 100000)) * 3600
        result[f"{limb}_angle_from_tangent_minus_printed_arcsec"] = round(
            angle - magnitude(fields[f"{limb}_zenith_distance"]), 2
        )
    return result


def write(rows, path):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--catalog", type=Path, help="Verify each input against the released SQLite catalog"
    )
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    if args.catalog:
        uri = args.catalog.resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as catalog:
            sessions = inputs(catalog)
    else:
        sessions = inputs()
    write([reduce_day(day, fields) for day, fields in sorted(sessions.items())], args.output)
