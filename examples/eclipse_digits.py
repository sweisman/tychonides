"""Check the diameter, arc and obscured area in Riccioli's eclipse methods."""

import json
import math
from fractions import Fraction

if __package__:
    from .reading_series import run
else:
    from reading_series import run

# Date and body first. The publication does not guarantee the date or the phase.
SOLAR = {
    "1567-04-09": (
        "X, 1567 note 3",
        "Rostock, later accounts",
        "Estimate under seven, differing computational slips",
    ),
    "1579-02-25": ("X, February 25", "Different stages", "Eye at 5:27, instrument on bright part"),
    "1584-04-30": ("X, April 30", "Drawings", "Timed outlines without common angular scale"),
    "1590-07-21": (
        "XII, July 21",
        "Upper limit in log",
        "At most four in conclusion, separate Pegel paper comparison",
    ),
    "1591-07-10": ("XII, July 10", "Mixed estimates", "Slits and direct estimates, about a fifth"),
    "1595-09-23": (
        "XII, September 23",
        "Visual drawings",
        "Timed outlines, distinguish additional account",
    ),
    "1598-02-24": (
        "XIII, February 24",
        "Uncertain maximum",
        "Cloud-limited inference at least eleven, separate Rostock report nine to ten",
    ),
    "1599-07-11": (
        "XIII, July 11",
        "Horizon",
        "End observed, separate Rostock estimate about three at horizon",
    ),
    "1600-06-30": (
        "XIII, June 30",
        "Timed sequence",
        "Five at corrected 1:38:06, adopted middle 1:44 or 1:46",
    ),
}


def reports(db):
    """Compare the Progymnasmata summaries and Riccioli's account of Rome."""
    items = []
    for uid, src, body, page, value, meta in db.execute(
        """SELECT c.id,c.source_id,c.subject,c.printed_page,c.value_exact,q.scientific_metadata_json
        FROM catalogue c JOIN quantities q USING(id)
        WHERE c.quantity='eclipse_extent' AND c.role='recorded_reading'
          AND ((c.source_id='brahe-progymnasmata-erara' AND c.printed_page=2)
            OR (c.source_id='riccioli-almagestum-novum-t1' AND c.printed_page=367))
        ORDER BY c.id"""
    ):
        if src == "brahe-progymnasmata-erara":
            [context] = json.loads(meta)["source_date_claim_ids"]
            d = json.loads(
                db.execute(
                    "SELECT value_json FROM contexts WHERE context_id=?", (context,)
                ).fetchone()[0]
            )
            when = "{year:04}-{month:02}-{day:02}".format(**d)
            if body == "Sun":
                loc, kind, note = SOLAR[when]
            else:
                loc, kind, note = (
                    "Progymnasmata, eclipse table",
                    "Lunar summary",
                    "Method unspecified, see eclipse-shadow comparison",
                )
        else:
            when, loc, kind, note = (
                "0017-02-15",
                "AN I, chapter XX item 5",
                "Attribution disputed",
                "Riccioli attributes to calculation",
            )
        items.append(
            dict(
                id=uid,
                source=src,
                page=page,
                date_as_listed=when,
                body=body,
                digits=value,
                comparison=loc,
                method=kind,
                limit=note,
            )
        )
    if len(items) != 14:
        raise ValueError("Check the extent selection")
    return sorted(items, key=lambda r: r["date_as_listed"])


def from_width(digits, r):
    """Radii 1 (covered body) and r. Diameter penetration is in twelfths."""
    d = 1 + r - digits / 6
    if not 0 <= digits <= 12 * min(r, 1):
        raise ValueError(digits)
    if digits == 0:
        return 0.0, 0.0
    if digits == 12 * min(r, 1):
        return (360.0 if r > 1 else 180.0 if r == 1 else 0.0), min(1, r * r)
    x = (d * d + 1 - r * r) / (2 * d)
    h = math.sqrt(max(0, 1 - x * x))
    a = math.atan2(h, x)
    b = math.atan2(h, d - x)
    return 2 * math.degrees(a), (a + r * r * b - d * h) / math.pi


def from_arc(arc, r):
    # Minor segment of the covering disk, centers on opposite sides of the shared chord.
    t = math.radians(arc / 2)
    x = math.cos(t)
    y = math.sqrt(r * r - math.sin(t) ** 2)
    return 6 * ((1 - x) + (r - y))


def geometry():
    for title, r in [
        ("Equal disks", 1),
        ("Shadow", 3),
        ("Arzet", 0.97),
        ("Riccioli", 894 / 949),
        ("Rome", 1880 / 1928),
    ]:
        limit = 12 * min(r, 1)
        # Resolve the sharp turn near internal tangency, including the limiting arc.
        grid = {i / 10 for i in range(121) if i / 10 < limit}
        grid.update(limit - j / 1000 for j in range(0, 100, 5))
        for digits in sorted(grid):
            arc, area = from_width(digits, r)
            yield dict(
                case=title,
                radius_ratio=round(r, 8),
                digits=round(digits, 8),
                arc_deg=round(arc, 5),
                area_percent=round(100 * area, 5),
            )


def checks():
    for arc in (50, 55, 59, 60, 61, 65, 70):
        digits = from_arc(arc, 3)
        yield dict(
            case="Kepler",
            ratio=3,
            arc_deg=arc,
            digits=round(digits, 6),
            width_arcsec=round(160 * digits, 3),
            area_percent=round(from_width(digits, 3)[1] * 100, 4),
        )
    for name, r in [("Arzet", 0.97), ("Riccioli", 894 / 949), ("Equal disks", 1)]:
        digits = Fraction(6) + Fraction(44, 60)
        arc, area = from_width(float(digits), r)
        yield dict(
            case=name,
            ratio=round(r, 8),
            arc_deg=round(arc, 5),
            digits=str(digits),
            area_percent=round(area * 100, 4),
        )


def study(db):
    return {
        "eclipse-digits-reports": reports(db),
        "eclipse-digits-scales": list(geometry()),
        "eclipse-digits-cases": list(checks()),
    }


def plot(tables, output):
    import matplotlib.pyplot as plt

    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.8), layout="constrained")
    for title, color in [("Shadow", "#26647a"), ("Equal disks", "#753e6a"), ("Arzet", "#b05b10")]:
        rows = [r for r in tables["eclipse-digits-scales"] if r["case"] == title]
        for ax, key in [(left, "arc_deg"), (right, "area_percent")]:
            ax.plot(
                [r["digits"] for r in rows],
                [r[key] for r in rows],
                lw=2.5,
                label=title + " · " + str(rows[0]["radius_ratio"]),
                color=color,
            )
    for ax, key in [(left, "arc_deg"), (right, "area_percent")]:
        for row in tables["eclipse-digits-cases"]:
            if row["case"] == "Arzet" or (row["case"] == "Kepler" and row["arc_deg"] == 60):
                point = (float(Fraction(row["digits"])), row[key])
                ax.scatter(*point, c="black", zorder=3, s=35)
                ax.annotate(
                    row["case"],
                    point,
                    xytext=(9, -13 if ax is left else -6),
                    textcoords="offset points",
                    fontsize=9,
                )
        ax.set(xlabel="Covered width (digits)", xlim=(0, 12), xticks=range(0, 13, 2))
        ax.grid(axis="y", alpha=0.23)
        ax.spines[["right", "top"]].set_visible(False)
    left.set_ylabel("Arc along the obscured rim (degrees)")
    left.legend(title="Covering / covered radius", loc="upper left", frameon=False)
    right.set_ylabel("Area obscured (%)")
    fig.savefig(output / "eclipse-digits.png", dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    run(study, plot)
