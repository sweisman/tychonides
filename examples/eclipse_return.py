"""Compare Riccioli's dated eclipse list with global and site-specific geometric events."""

from collections import Counter, defaultdict
from datetime import date, timedelta

if __package__:
    from .reading_series import run
    from .sky_measurements import HERE, eclipse_rows, read
else:
    from reading_series import run
    from sky_measurements import HERE, eclipse_rows, read

# Almagestum Novum I, p. 389, canon of ephemerides. Inclusive end dates.
CANON = [
    (1506, "unknown", "unknown"),
    (1553, "Ulm", "Alphonsine"),
    (1576, "Antwerp", "Prutenic"),
    (1585, "Tübingen", "Prutenic"),
    (1594, "Venice", "Prutenic"),
    (1600, "Frankfurt (Oder)", "Prutenic"),
    (1640, "Frankfurt (Oder)", "Tychonic"),
    (1660, "Bologna", "Lansbergian"),
    (1700, "Rome", "Tychonic"),
]
START, END = 1485, 1700


def places():
    towns = {
        r["identification"]: (float(r["latitude"]), float(r["longitude"]))
        for r in read(HERE / "geographical-places-identities.csv")
        if r["latitude"] and r["longitude"]
    }
    towns["Rome"] = (41.9, 12.5)  # Explicit, rounded trial site
    return {s: towns[s] for _, s, _ in CANON if s != "unknown"}


def source(year):
    if not START <= year <= END:
        return "outside", "outside"
    return next((s, t) for y, s, t in CANON if y >= year)


def convert(year, month, day, julian):
    if not julian:
        return date(year, month, day)
    # Gregorian displacement for the Julian label. Start from the first
    # of the month so that Julian 1500-02-29 remains representable.
    y = year - (month <= 2)
    return date(year, month, 1) + timedelta(days=day - 1 + y // 100 - y // 400 - 2)


def day_of(t):
    return date(*t.Calendar()[:3])


def global_series(a, body):
    t = a.Time.Make(START - 1, 12, 22, 0, 0, 0)
    search = a.SearchGlobalSolarEclipse if body == "Sun" else a.SearchLunarEclipse
    while True:
        e = search(t)
        if day_of(e.peak) > date(END + 1, 1, 10):
            return
        yield e
        t = e.peak.AddDays(10)


def lunar_altitudes(a, event, observer):
    import numpy as np

    def altitude(minutes):
        t = event.peak.AddDays(minutes / 1440)
        eq = a.Equator(a.Body.Moon, t, observer, True, True)
        return a.Horizon(t, observer, eq.ra, eq.dec, a.Refraction.Normal).altitude

    # Which parts of the umbral phase can an observer see? Keep
    # penumbral-only eclipses out of the umbral count.
    window = event.sd_partial or event.sd_penum
    offsets = np.linspace(-window, window, 2 * int(np.ceil(window / 5)) + 1)
    heights = [altitude(x) for x in offsets]
    return heights[len(heights) // 2], max(heights)


def reference():
    import astronomy as a

    stations = {name: a.Observer(lat, lon) for name, (lat, lon) in places().items()}
    local = defaultdict(dict)
    for place, obs in stations.items():
        years = [y for y in range(START, END + 1) if source(y)[0] == place]
        t = a.Time.Make(min(years) - 1, 12, 20, 0, 0, 0)
        while True:
            e = a.SearchLocalSolarEclipse(t, obs)
            d = day_of(e.peak.time)
            if d > date(max(years) + 1, 1, 10):
                break
            local[place][d] = e
            t = e.peak.time.AddDays(10)
    rows = []
    for body in ("Moon", "Sun"):
        for e in global_series(a, body):
            d = day_of(e.peak)
            place, table = source(d.year)
            r = dict(
                body=body,
                peak_ut=str(e.peak)[:16],
                date=d.isoformat(),
                kind=e.kind.name,
                site=place,
                table=table,
                local_kind="",
                local_peak_alt_deg="",
                highest_sample_deg="",
                local="unknown",
            )
            if place in stations:
                if body == "Moon":
                    peak, high = lunar_altitudes(a, e, stations[place])
                    r.update(
                        local_peak_alt_deg=round(peak, 3),
                        highest_sample_deg=round(high, 3),
                        local="yes" if high > 0 else "no",
                        local_kind=e.kind.name if high > 0 else "",
                    )
                else:
                    # Local peak can fall on the adjacent UT day.
                    candidates = [v for day, v in local[place].items() if abs((d - day).days) <= 1]
                    if len(candidates) > 1:
                        raise ValueError(d)
                    r["local"] = "no"
                    if candidates:
                        event = candidates[0]
                        r.update(
                            local="yes",
                            local_kind=event.kind.name,
                            local_peak_alt_deg=round(event.peak.altitude, 3),
                            highest_sample_deg=round(
                                max(
                                    x.altitude
                                    for x in [event.partial_begin, event.peak, event.partial_end]
                                ),
                                3,
                            ),
                        )
            rows.append(r)
    return sorted(rows, key=lambda r: r["date"])


def compare(historical, modern):
    lookup = defaultdict(list)
    for e in modern:
        d = date.fromisoformat(e["date"])
        for lag in (-1, 0, 1):
            lookup[e["body"], d + timedelta(days=lag)].append((lag, e))
    for r in historical:
        y = r["year"]
        site, table = source(y)
        base = dict(
            id=r["context_id"],
            year=y,
            printed_date=r["date_as_printed"],
            body=r["body"],
            site=site,
            table=table,
            clock=bool(r["clock_id"]),
            extent=bool(r["extent_id"]),
        )
        if site == "outside" or not r["day"]:
            yield dict(
                **base,
                basis="unassigned",
                status="outside" if site == "outside" else "uncertain day",
            )
            continue
        bases = (
            ["Gregorian"] if r["calendar"] == "Gregorian" else ["Julian trial", "Gregorian trial"]
        )
        for basis in bases:
            day = convert(y, r["month"], r["day"], basis == "Julian trial")
            row = dict(**base, basis=basis, converted_day=day.isoformat())
            candidates = lookup[r["body"], day]
            if len(candidates) != 1:
                yield dict(**row, status="ambiguous" if candidates else "no date coincidence")
                continue
            lag, e = candidates[0]
            yield dict(
                **row,
                status="coincidence",
                listed_minus_peak_days=lag,
                peak_ut=e["peak_ut"],
                kind=e["kind"],
                local=e["local"] if site == e["site"] else "site boundary",
            )


def annual(historical, modern, matches):
    totals = defaultdict(Counter)
    for r in historical:
        totals[r["year"]][r["body"]] += 1
    for r in modern:
        count = totals[int(r["date"][:4])]
        category = "penumbral" if r["kind"] == "Penumbral" else r["body"]
        count["global_" + category] += 1
        if r["local"] == "yes":
            count["local_" + category] += 1
    for r in matches:
        if r["basis"] == "Gregorian" and r["status"] == "coincidence":
            totals[r["year"]]["coincidences"] += 1
    for y in range(START, END + 1):
        count = totals[y]
        place, table = source(y)
        row = dict(
            year=y,
            site=place,
            table=table,
            calendar="Gregorian" if y >= 1582 else "unspecified",
            listed_sun=count["Sun"],
            listed_moon=count["Moon"],
            coincidences=count["coincidences"] if y >= 1582 else "",
        )
        for category in ("Sun", "Moon", "penumbral"):
            row["global_" + category] = count["global_" + category]
            row["local_" + category] = count["local_" + category] if place != "unknown" else ""
        yield row


def study(db):
    import sqlite3

    db.row_factory = sqlite3.Row
    historical = eclipse_rows(db)
    modern = reference()
    matches = list(compare(historical, modern))
    return {
        "eclipse-return-reference": modern,
        "eclipse-return-comparison": matches,
        "eclipse-return-years": list(annual(historical, modern, matches)),
    }


def plot(tables, output):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator

    years = tables["eclipse-return-years"]
    dates = [r["year"] for r in years]
    fig, axes = plt.subplots(3, 1, figsize=(11.6, 8), layout="constrained")
    for ax, body in zip(axes[:2], ["Sun", "Moon"], strict=True):
        short = body.lower()
        for key, tone, label in [
            ("global_" + body, "#cad5d7", "Worldwide"),
            ("local_" + body, "#1e7480", "At the stated town"),
        ]:
            ax.bar(dates, [r[key] or 0 for r in years], color=tone, width=1, label=label)
        ax.scatter(
            dates,
            [r["listed_" + short] for r in years],
            s=13,
            c="#aa4220",
            label="In Riccioli",
            zorder=3,
        )
        ax.set(ylabel="Events in year", xlim=(1483.5, 1701.5), ylim=(-0.25, 5.55))
        ax.set_title(
            "Solar eclipses"
            if body == "Sun"
            else "Lunar eclipses · reference excludes penumbra alone",
            loc="left",
            fontsize=12,
        )
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        ax.axvspan(1484.5, 1506.5, color="#a07e39", alpha=0.14)
        ax.axvline(1581.5, color=".35", ls=":")
    axes[0].legend(ncols=3, fontsize=9, loc="upper right")
    ax = axes[2]
    for body, shape, color in [("Moon", "o", "#1e7480"), ("Sun", "^", "#aa4220")]:
        previous = None
        for r in tables["eclipse-return-comparison"]:
            if r["body"] != body or r["year"] < 1582:
                continue
            if r["basis"] != "Gregorian":
                previous = None
                continue
            day = date.fromisoformat(r["converted_day"])
            if previous:
                ax.scatter(
                    day.year + (day.timetuple().tm_yday - 1) / 365.25,
                    (day - previous).days,
                    s=22,
                    alpha=0.78,
                    color=color,
                    marker=shape,
                )
            previous = day
        ax.scatter([], [], s=22, color=color, marker=shape, label=body)
    ax.legend(ncols=2, fontsize=9)
    ax.set(xlim=(1581, 1702), ylabel="Days between entries", xlabel="Year of the later date")
    ax.set_title(
        "Intervals between successive predictions for the same body · Gregorian dates",
        loc="left",
        fontsize=12,
    )
    for ax in axes:
        ax.spines[["right", "top"]].set_visible(False)
    fig.savefig(output / "eclipse-return.png", dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    run(study, plot)
