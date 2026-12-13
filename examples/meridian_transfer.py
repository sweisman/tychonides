"""Transfer Riccioli's example between towns in two meridian tables."""

import argparse
import csv
import sqlite3
from contextlib import closing
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parent / "docs" / "figures"
EVENT = 10 * 3600 + 20 * 60  # after noon
GOA = "Goa Indiæ"
LIMA = "Lima Peruuij. *Città de los Reies*"

# Site names in geographical-places-identities.csv, matched to Riccioli's
# labels and regional qualifiers before looking at the times.
PAIRS = [
    ("Székesfehérvár", "Alba Regalis Hungarię. *Alba regal*"),
    ("Alkmaar", "Alcmaria Hollandiæ"),
    ("Alexandria", "Alexandriæ Ægypti"),
    ("Amiens", "Ambianum Amiens"),
    ("Amsterdam", "Amsterodamum Holland."),
    ("Ancona", "Ancona Italiæ"),
    ("Antwerp", "Antuerpia Brabantiæ"),
    ("Strasbourg", "Argentina · *Straesburg*"),
    ("Rimini", "Ariminū Cisalpinæ. *Rimini*"),
    ("Avignon", "Auenio · *Auignon*"),
    ("Augsburg", "Augusta Vindelicorum · *Augspurg*"),
    ("Orléans", "Aurelianum, *Orleans*"),
    ("Basel", "Basilea Heluetiæ. *Basel*"),
    ("Bamberg", "Bamberga Franconiæ"),
    ("Bern", "Berona, seu Berna. *Bern*"),
    ("Bologna", "Bononia Italię. *Bologna*"),
    ("Brandenburg an der Havel", "Brandeburgum"),
    ("Braunschweig", "Bransuicum. *Brunsuich*"),
    ("Bremen", "Brema Saxonię. *Bremen*"),
    ("Wrocław", "Vratislauia. *Breslauu*"),
    ("Brindisi", "Brundusium. *Brindisi*"),
    ("Brussels", "Bruxellæ. *Brusselles*"),
    ("Capua", "Capua. *Capoa*"),
    ("Cologne", "Colonia Agrippina. *Coln*"),
    ("Alcalá de Henares", "Complutum · *Alcalà d'Henares*"),
    ("Santiago de Compostela", "Compostella"),
    ("Córdoba", "Corduba · *Cordoua*"),
    ("Konstanz", "Constantia · *Costniz*"),
    ("Cremona", "Cremona"),
    ("Gdańsk", "Dantiscum · *Dantziga*"),
    ("Deventer", "Dauentia. *Deuenter*"),
    ("Dresden", "Dresda Misnię. *Dresden*"),
    ("Emden", "Emuda. *Embdem*"),
    ("Erfurt", "Erefordia Turingię. *Erfurd*"),
    ("Ferrara", "Ferraria Italiæ. *Auctoris Patria*"),
    ("Flensburg", "Flensburgum Iutlandiæ"),
    ("Florence", "Florentia Hetrurię. *Fiorenza*"),
    ("Frankfurt am Main", "Francofurtum Mœni. *Francfort*"),
    ("Frankfurt (Oder)", "Francofurtum Oderæ"),
    ("Geneva", "Geneua · *Geneura*"),
    ("Genoa", "Genua. *Genoua*"),
    ("Ghent", "Gandauum. *Gant*"),
    ("Görlitz", "Gorliciū Silesię. *Gorlitz*"),
    ("Esztergom", "Strigonium Hungariæ. *Gran*"),
    ("Greifswald", "Grypsuualdia Pomeraniæ. *Grypsuald*"),
    ("Groningen", "Grinnis, seu Groninga. *Groningen*"),
    ("Copenhagen", "Hafnia. *Copenhauen*"),
    ("Hamburg", "Hamburgum Holsatiæ. *Hamburg*"),
    ("Halberstadt", "Halberstadiū Saxoniæ. *Halberstatt*"),
    ("Heidelberg", "Heidelberga *Heidelberg*"),
    ("Seville", "Hispalis · *Siuiglia*"),
    ("Ingolstadt", "Ingolstadium Bauariæ. *Ingstad*"),
    ("Hólar", "Halaria Islandię. *Halar*"),
    ("Innsbruck", "Oenipontum Norici. *Ispruck*"),
    ("Lausanne", "Lausanna Heluetiæ. *Losanna*"),
    ("Leipzig", "Lipsia Misniæ. *Lipsi*, & *Leipsig*"),
    ("Lübeck", "Lubecca Holsatiæ. *Lubek*"),
    ("Lucerne", "Lucerna Heluetiæ. *Lucern*"),
    ("Paris", "Parisij, & Lutetia. *Parigi*"),
    ("Luxembourg", "Lucemburgũ. *Luxemburg*"),
    ("London", "Londinum. *Londra*"),
    ("Leiden", "Lugdunum Batauorum. *Leyda*"),
    ("Magdeburg", "Magdeburgum"),
    ("Mantua", "Mantua. *Mantoa*"),
    ("Mansfeld", "Mansfeldia Saxoniæ. *Mansfeld*"),
    ("Marseille", "Massilia. *Marsilia*"),
    ("Mainz", "Moguntia. *Mogonza*"),
    ("Messina", "Messana Sicilię. *Messina*"),
    ("Middelburg", "Middelburgũ Zelandiæ"),
    ("Montpellier", "Mons Pessulanus. *Mompelier*"),
    ("Kaliningrad", "Mons Regis Prussiæ. *Konisberg*"),
    ("Kaliningrad", "Regius Mons Prussiæ. *Konisberga*"),
    ("Munich", "Monachium Bauariæ. *Munchen*"),
    ("Narbonne", "Narbona Galliæ. *Narbona*"),
    ("Naples", "Neapolis. *Napoli*"),
    ("Nuremberg", "Norimberga Franconię. *Nurinberg*"),
    ("Osnabrück", "Osnabruga. *Oſsēbruga*"),
    ("Palermo", "Panormus. *Palermo*"),
    ("Padua", "Patauium. *Padoua*"),
    ("Pisa", "Pisæ-arum. *Pisa*"),
    ("Prague", "Praga Bohemiæ. *Prag*"),
    ("Salzburg", "Salisburgum. *Salzburg*"),
    ("Siena", "Sena Hetruriæ. *Siena*"),
    ("Speyer", "Spira. *Speir*"),
    ("Siracusa", "Siracusæ. *Siracusa*"),
    ("Siracusa", "Sytacusæ. *Siracusa*"),
    ("Toledo", "Toletum. *Toledo*"),
    ("Trento", "Tridentum. *Trento*"),
    ("Tübingen", "Tubinga. *Tobinga*"),
    ("Valencia", "Valentia Hispaniæ. *Valenza*"),
    ("Venice", "Venetiæ. *Venetia*"),
    ("Verona", "Verona. *Verona*"),
    ("Vienna", "Vienna Austriæ"),
    ("Ulm", "Vlma Sueuiæ. *Vlma*"),
    ("Lisbon", "Vlyssippo. *Lisbona*"),
    ("Uraniborg", "Vraniburgum Daniæ"),
    ("Wittenberg", "Vuitteberga Saxoniæ"),
    ("Würzburg", "Herbipolis. *Vuirtzburg.*"),
    ("Wolfenbüttel", "Volsembutilia *Vuolsenbutel*"),
    ("Worms", "Vangiones. *Vormatia*"),
]


def table14(db):
    places = {}
    for label, operation, page, identifier, unit, value in db.execute("""
        SELECT json_extract(s.value_json,'$.place_label_as_printed'),
               json_extract(s.value_json,'$.time_operation_as_printed'),
               a.printed_page,a.id,a.unit,a.value_exact
          FROM catalogue a JOIN quantity_contexts q ON q.id=a.id
          JOIN contexts s USING(context_id,scope_id)
         WHERE a.source_id='riccioli-astronomia-reformata'
           AND a.quantity='meridian_time_difference' AND a.subject='Earth'
           AND a.printed_page BETWEEN 9 AND 13
           AND json_extract(s.value_json,'$.place_label_as_printed') IS NOT NULL
        """):
        if label == "vel":  # alternative rows for Nanjing and Beijing
            continue
        if unit != "second_of_time" or label in places:
            raise ValueError(f"Check Table 14 column or repeated label {label}")
        places[label] = dict(
            riccioli_name=label,
            riccioli_page=page,
            riccioli_id=identifier,
            riccioli_mark=operation,
            riccioli_magnitude_s=Fraction(value),
        )
    return places


def signed(mark, magnitude):
    value = Fraction(magnitude)
    if value < 0 or (mark in {"O", "—"} and value):
        raise ValueError(f"Invalid interval {mark} {magnitude}")
    sign = {
        "ad.": 1,
        "sub.": -1,
        "—": 0,
        "A": 1,
        "S": -1,
        "O": 0,
        "A.": 1,
    }  # conditional reading at Alexandria
    if mark not in sign:
        raise ValueError(f"Unresolved direction {mark}")
    return sign[mark] * value


def offset(row):
    return signed(row["riccioli_mark"], row["riccioli_magnitude_s"])


def intervals(l, r, l_bologna, r_copenhagen, longitude, longitude_bologna):
    """Transfer the same local reading via two tables. Angles in arcseconds."""
    danica = l - l_bologna
    by_longitude = Fraction(longitude - longitude_bologna, 15)
    return dict(
        danica_after_noon_s=EVENT + danica,
        riccioli_after_noon_s=EVENT + r,
        difference_from_bologna_s=r - danica,
        difference_from_copenhagen_s=r - r_copenhagen - l,
        danica_table_minus_longitude_s=danica - by_longitude,
        riccioli_minus_danica_longitude_s=r - by_longitude,
    )


def examples(riccioli):
    # Prose readings in Precept 17. Both directions start at 10h20m.
    for key, prose, forward, inverse in [
        (GOA, 4 * 3600 + 18 * 60, 14 * 3600 + 38 * 60, 6 * 3600 + 30 * 60),
        (LIMA, -(6 * 3600 + 10 * 60 + 40), 4 * 3600 + 9 * 60 + 20, 16 * 3600 + 30 * 60 + 40),
    ]:
        row = riccioli[key]
        table = offset(row)
        yield dict(
            **row,
            prose_offset_s=prose,
            table_offset_s=table,
            given_after_noon_s=EVENT,
            printed_forward_s=forward,
            printed_inverse_s=inverse,
            calculated_prose_forward_s=EVENT + prose,
            calculated_prose_inverse_s=EVENT - prose,
            calculated_table_forward_s=EVENT + table,
            calculated_table_inverse_s=EVENT - table,
        )


def calculate(records, sites, riccioli):
    identities = {r["native_place"]: r for r in sites}
    if len(identities) != len(records) or identities.keys() != {r["native_place"] for r in records}:
        raise ValueError("Reconcile the place identities with the Danica table")
    links = defaultdict(list)
    for site, label in PAIRS:
        links[site].append(riccioli[label])
    if links.keys() - {r["identification"] for r in sites}:
        raise ValueError("Check changed identifications")
    by_site = {identities[r["native_place"]]["identification"]: r for r in records}
    bologna = by_site["Bologna"]
    l_bologna = signed(bologna["indicator"], bologna["time"])
    r_copenhagen = offset(links["Copenhagen"][0])
    if offset(links["Bologna"][0]) or Fraction(by_site["Copenhagen"]["time"]):
        raise ValueError("Reference meridian with a nonzero offset")
    paired, unpaired = [], []
    for rec in records:
        identity = identities[rec["native_place"]]
        site = identity["identification"]
        l = signed(rec["indicator"], rec["time"])
        first = dict(
            site=site,
            danica_name=rec["native_place"],
            danica_page=rec["page"],
            danica_time_id=rec["time_id"],
            danica_mark=rec["indicator"],
            danica_from_copenhagen_s=l,
            danica_longitude_arcsec=Fraction(rec["longitude"]),
            danica_longitude_id=rec["longitude_id"],
        )
        if site not in links:
            reason = (
                "unresolved identity"
                if not identity["latitude"]
                else "conditional identification"
                if rec["native_place"] == "Babylon"
                else "no secure match in Table 14"
            )
            unpaired.append(dict(**first, reason=reason))
            continue
        for row in links[site]:
            r = offset(row)
            status = (
                "origin"
                if site in {"Bologna", "Copenhagen"}
                else "conditional direction"
                if row["riccioli_mark"] == "A."
                else "repeated site"
                if len(links[site]) > 1
                else "single"
            )
            paired.append(
                dict(
                    **first,
                    **row,
                    status=status,
                    riccioli_from_bologna_s=r,
                    **intervals(
                        l,
                        r,
                        l_bologna,
                        r_copenhagen,
                        Fraction(rec["longitude"]),
                        Fraction(bologna["longitude"]),
                    ),
                )
            )
    return paired, unpaired


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def report(paired):
    single = [r for r in paired if r["status"] == "single"]
    print(len(single), "single entries apart from the two origins")
    for key in (
        "difference_from_bologna_s",
        "difference_from_copenhagen_s",
        "riccioli_minus_danica_longitude_s",
    ):
        values = [r[key] for r in single]
        print(
            key,
            "median signed / absolute (s)",
            median(values),
            median(map(abs, values)),
            "within five minutes",
            sum(abs(value) <= 300 for value in values),
        )


def plot(paired, sites, path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap

    points = {r["site"]: r for r in paired if r["status"] in {"origin", "single"}}
    coords = {
        s["identification"]: (float(s["longitude"]), float(s["latitude"]))
        for s in sites
        if s["identification"] in points
    }
    palette = LinearSegmentedColormap.from_list(
        "time", ["#0a4979", "#439bbc", "#f1f1ea", "#ed964d", "#a82c28"]
    )
    ink = "#163040"
    fig, axes = plt.subplots(1, 2, figsize=(13.1, 6.6), sharey=True)
    fig.subplots_adjust(top=0.807, bottom=0.208, left=0.053, right=0.978, wspace=0.05)
    fig.text(
        0.054, 0.925, "One eclipse, two starting meridians", fontsize=21, weight="bold", color=ink
    )
    fig.text(
        0.054,
        0.871,
        "Riccioli minus Longomontanus in minutes of local time at 93 destinations. "
        "Diamonds mark the two reference towns.",
        fontsize=12,
        color=ink,
    )
    labels = {
        "Hólar": (-16, 65),
        "Copenhagen": (11, 61),
        "London": (-7.8, 54.5),
        "Bologna": (20, 44.8),
        "Narbonne": (-11, 45.75),
        "Vienna": (20.2, 50.7),
        "Paris": (-8.5, 49.5),
        "Lisbon": (-19, 39),
        "Palermo": (4.2, 35.5),
    }
    for ax, origin in zip(axes, ("Bologna", "Copenhagen"), strict=True):
        key = f"difference_from_{origin.lower()}_s"
        ax.set_title(f"Starting in {origin}", loc="left", fontsize=13, weight="bold", color=ink)
        ax.set_facecolor("#f4f7f9")
        ax.grid(color="#d9e3e8", linewidth=0.65)
        ax.set_axisbelow(True)
        ax.spines[:].set_visible(False)
        ax.set_xticks([-20, -10, 0, 10, 20], ["20°W", "10°W", "0°", "10°E", "20°E"])
        ax.set_yticks([35, 40, 45, 50, 55, 60, 65], [f"{i}°N" for i in range(35, 70, 5)])
        ax.tick_params(length=0, pad=6, labelcolor=ink)
        ax.set(xlim=(-22, 27), ylim=(33, 68))
        for ref in (False, True):
            names = [x for x, p in points.items() if (p["status"] == "origin") == ref]
            dots = ax.scatter(
                *zip(*(coords[x] for x in names), strict=True),
                c=[float(points[x][key]) / 60 for x in names],
                marker="D" if ref else "o",
                s=84 if ref else 52,
                cmap=palette,
                vmin=-10,
                vmax=10,
                edgecolors=ink,
                linewidths=1.25 if ref else 0.5,
                zorder=3,
            )
        for site, xy in labels.items():
            label = (
                f"{site}\n{float(points[site][key]) / 60:+.1f}"
                if points[site][key]
                else f"{site}\n0.0"
            )
            ax.annotate(
                label,
                coords[site],
                xytext=xy,
                fontsize=9.4,
                va="center",
                color=ink,
                arrowprops=dict(arrowstyle="-", color="#51616b", lw=0.75),
                zorder=2,
            )
    bar = fig.colorbar(
        dots,
        cax=fig.add_axes([0.302, 0.101, 0.408, 0.025]),
        orientation="horizontal",
        extend="both",
        ticks=[-10, -5, 0, 5, 10],
    )
    bar.outline.set_visible(False)
    fig.text(0.272, 0.104, "Earlier in Riccioli", ha="right", color=ink, fontsize=11)
    fig.text(0.74, 0.104, "Later in Riccioli", color=ink, fontsize=11)
    fig.text(
        0.053,
        0.019,
        "Colors saturate at ±10 minutes. Town locations from GeoNames (CC BY 4.0). "
        "Astronomia Danica, pp. 199–200  ·  Astronomia Reformata, Table 14",
        fontsize=9.6,
        color="#455c6b",
    )
    fig.savefig(path, dpi=174)
    plt.close(fig)


def main():
    from geographical_places import select

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("--output", type=Path, default=FIGURES)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        records, riccioli = select(db), table14(db)
    with (HERE / "geographical-places-identities.csv").open(encoding="utf-8", newline="") as source:
        sites = list(csv.DictReader(source))
    paired, unpaired = calculate(records, sites, riccioli)
    report(paired)
    args.output.mkdir(parents=True, exist_ok=True)
    write(args.output / "meridian-transfer.csv", paired)
    write(args.output / "meridian-transfer-unpaired.csv", unpaired)
    write(args.output / "meridian-transfer-examples.csv", list(examples(riccioli)))
    plot(paired, sites, args.output / "meridian-transfer.png")


if __name__ == "__main__":
    main()
