"""Ask whether each star's run of nights in 1582 and 1583 rests on one session.

mars_parallax_log.py gives each star's run of nights its own parallax of Mars
with the error of its fit. This script leaves out each session of a night in
turn, block by block:

    python examples/mars_parallax_log_sessions.py --output docs/figures

The rules were fixed before any result was read.

Blocks. The ten blocks of the campaign of 1582 and 1583 as mars_parallax_log.py
forms them, with Mars held at one place in each run and the refractions of the
log's table. Each block is fitted alone, as in the block table.

Sessions. Each session of a night is left out in turn and the block fitted
again. A session without which the block no longer fixes a parallax is counted
as required and gives no value.

Session error. The spread of those values, as mars_parallax_log.py computes it
for a campaign.

One session. Among the values with one session left out, the session whose
value stands farthest from their mean is the heaviest. Its share is its squared
distance from that mean over the sum for all the sessions. A block rests on one
session where that share is above one half. Three values always give a share of
one half or more, so a block with fewer than four is too small for the
question. The table also counts the sessions without which the value of the
block changes sign.

Agreement. The blocks are compared by the errors of their fits and by their
session errors: the weighted mean, and the sum of the squared differences from
it in units of the errors. Where leaving out a session cannot give an error,
the error of the fit stands in. A third comparison keeps the blocks that do
not rest on one session.

Estimates. The campaign is fitted with every block, and again with the blocks
that do not rest on one session.

The tables need NumPy. The script runs offline.
"""

import argparse
import csv
from pathlib import Path

import mars_parallax_1587 as base
import mars_parallax_log as log
import numpy as np

HERE = Path(__file__).parent
CAMPAIGN = "1582-83"
ENOUGH = 4  # Values with one session left out, below which the question is not put.
HALF = 0.5
EVERY = "all blocks"
STEADY = "blocks that do not rest on one session"
BLOCK_FIELDS = [
    "star",
    "first_night",
    "nights",
    "sessions",
    "readings",
    "trend",
    "implied_parallax_arcsec",
    "fit_error_arcsec",
    "session_error_arcsec",
    "sessions_required",
    "least_without_one_arcsec",
    "greatest_without_one_arcsec",
    "sign_changes",
    "heaviest_night",
    "heaviest_session",
    "without_heaviest_arcsec",
    "heaviest_share",
    "rests_on_one_session",
]
LEFT_FIELDS = [
    "star",
    "first_night",
    "night",
    "session",
    "first_clock",
    "readings",
    "parallax_factor",
    "parallax_without_session_arcsec",
]
AGREEMENT_FIELDS = [
    "blocks_compared",
    "errors",
    "blocks",
    "weighted_mean_arcsec",
    "mean_error_arcsec",
    "squared_differences",
    "degrees_of_freedom",
]
ESTIMATE_FIELDS = [
    "blocks_fitted",
    "blocks",
    "sessions",
    "readings",
    "implied_parallax_arcsec",
    "fit_error_arcsec",
    "session_error_arcsec",
    "sessions_required",
]


def campaign_records():
    """Every distance of the campaign as the block table takes it."""
    rows = log.readings(CAMPAIGN)
    sky = log.LogSky(CAMPAIGN, held=log.holder(rows))
    return log.evaluate(sky, rows, base.tycho_table())


def blocks(records):
    """The distances of each block, in the order of the block table."""
    found = log.fit(records)
    members = {}
    for index, label in zip(found["used"], found["labels"], strict=True):
        members.setdefault(label, []).append(records[index])
    return members


def left_out(members):
    """Each session of a block in order of time, with the block's parallax without it."""
    keys = sorted(
        {member["key"] for member in members},
        key=lambda key: min(member["jd"] for member in members if member["key"] == key),
    )
    return [
        (key, log.fit([member for member in members if member["key"] != key])["parallax"])
        for key in keys
    ]


def block_line(members):
    """One line for a block, and what the comparisons need from it."""
    found = log.fit(members)
    spread, required = log.session_error(members)
    nights = sorted({member["key"][0] for member in members})
    line = dict.fromkeys(BLOCK_FIELDS, "")
    line.update(
        star=members[0]["row"]["star"],
        first_night=nights[0],
        nights=len(nights),
        sessions=len({member["key"] for member in members}),
        readings=len(members),
        trend="line" if len(nights) == 2 else "parabola",
        sessions_required=required,
    )
    if not np.isfinite(found["parallax"]):
        return line, None
    line.update(
        implied_parallax_arcsec=log.whole(found["parallax"]),
        fit_error_arcsec=log.whole(found["error"]) if np.isfinite(found["error"]) else "",
        session_error_arcsec=log.whole(spread) if np.isfinite(spread) else "",
    )
    kept = [(key, value) for key, value in left_out(members) if np.isfinite(value)]
    verdict = "too few sessions"
    if len(kept) >= 2:
        each = np.array([value for _key, value in kept])
        away = (each - each.mean()) ** 2
        heavy = int(np.argmax(away))
        share = float(away[heavy] / away.sum()) if away.sum() > 0 else float("nan")
        line.update(
            least_without_one_arcsec=log.whole(each.min()),
            greatest_without_one_arcsec=log.whole(each.max()),
            sign_changes=int(np.sum(each * found["parallax"] < 0)),
            heaviest_night=kept[heavy][0][0],
            heaviest_session=kept[heavy][0][1],
            without_heaviest_arcsec=log.whole(each[heavy]),
            heaviest_share=f"{share:.2f}",
        )
        if len(kept) >= ENOUGH:
            verdict = "yes" if share > HALF else "no"
    line["rests_on_one_session"] = verdict
    return line, {
        "value": found["parallax"],
        "fit": found["error"],
        "session": spread if np.isfinite(spread) else found["error"],
        "verdict": verdict,
    }


def left_lines(members):
    """One line for each session of a block."""
    nights = sorted({member["key"][0] for member in members})
    lines = []
    for key, without in left_out(members):
        own = sorted(
            (member for member in members if member["key"] == key),
            key=lambda member: member["jd"],
        )
        lines.append(
            {
                "star": members[0]["row"]["star"],
                "first_night": nights[0],
                "night": key[0],
                "session": key[1],
                "first_clock": own[0]["row"]["clock_expression"],
                "readings": len(own),
                "parallax_factor": f"{float(np.mean([member['factor'] for member in own])):.3f}",
                "parallax_without_session_arcsec": (
                    log.whole(without) if np.isfinite(without) else ""
                ),
            }
        )
    return lines


def agreement(compared, errors, pairs):
    """How far the blocks stand from their weighted mean, in units of the errors."""
    pairs = [(value, error) for value, error in pairs if np.isfinite(error) and error > 0]
    line = dict.fromkeys(AGREEMENT_FIELDS, "")
    line.update(blocks_compared=compared, errors=errors, blocks=len(pairs))
    if len(pairs) < 2:
        return line
    value = np.array([pair[0] for pair in pairs])
    weight = 1 / np.array([pair[1] for pair in pairs]) ** 2
    mean = float(weight @ value / weight.sum())
    line.update(
        weighted_mean_arcsec=log.whole(mean),
        mean_error_arcsec=log.whole(1 / np.sqrt(weight.sum())),
        squared_differences=f"{float(weight @ (value - mean) ** 2):.1f}",
        degrees_of_freedom=len(pairs) - 1,
    )
    return line


def estimate_line(fitted, records):
    """The campaign's parallax from the blocks named."""
    line = dict.fromkeys(ESTIMATE_FIELDS, "")
    line["blocks_fitted"] = fitted
    found = log.fit(records) if records else {"parallax": float("nan")}
    if not np.isfinite(found["parallax"]):
        return line
    spread, required = log.session_error(records)
    line.update(
        blocks=found["blocks"],
        sessions=len({records[index]["key"] for index in found["used"]}),
        readings=len(found["used"]),
        implied_parallax_arcsec=log.whole(found["parallax"]),
        fit_error_arcsec=log.whole(found["error"]),
        session_error_arcsec=log.whole(spread) if np.isfinite(spread) else "",
        sessions_required=required,
    )
    return line


def study():
    records = campaign_records()
    block_lines, session_lines, kept = [], [], []
    for members in blocks(records).values():
        line, found = block_line(members)
        block_lines.append(line)
        session_lines += left_lines(members)
        if found is not None:
            kept.append((members, found))
    steady = [(members, found) for members, found in kept if found["verdict"] == "no"]
    agreement_lines = [
        agreement(EVERY, "errors of the fits", [(f["value"], f["fit"]) for _m, f in kept]),
        agreement(EVERY, "session errors", [(f["value"], f["session"]) for _m, f in kept]),
        agreement(STEADY, "session errors", [(f["value"], f["session"]) for _m, f in steady]),
    ]
    estimates = [
        estimate_line(EVERY, records),
        estimate_line(STEADY, [member for members, _f in steady for member in members]),
    ]
    return {
        "blocks": (BLOCK_FIELDS, block_lines),
        "left-out": (LEFT_FIELDS, session_lines),
        "agreement": (AGREEMENT_FIELDS, agreement_lines),
        "estimates": (ESTIMATE_FIELDS, estimates),
    }


def write_tables(output):
    tables = study()
    output.mkdir(parents=True, exist_ok=True)
    for label, (fields, lines) in tables.items():
        with (output / f"mars-parallax-log-sessions-{label}.csv").open(
            "w", encoding="utf-8", newline=""
        ) as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(lines)
    return tables


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, default=HERE.parent / "docs" / "figures")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args()
    tables = write_tables(args.output)
    if args.quiet:
        return
    for label in ("blocks", "agreement", "estimates"):
        fields, lines = tables[label]
        print(label)
        for line in lines:
            print("  " + " | ".join(str(line[field]) for field in fields))


if __name__ == "__main__":
    main()
