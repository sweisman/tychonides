# Data sources

Tychonides brings historical observing books and modern Earth-based measurements
into a common catalog. This directory lists both ingested collections and planned
acquisitions. Recorded readings, reduced coordinates, calibration data and model
predictions retain their distinct roles and source identities.

**Available** means included in a downloadable release. **Planned** means
identified for future acquisition; it does not imply numerical coverage.

[Ingested historical sources](#ingested-historical-sources) ·
[Modern observing programs](#modern-observing-programs) ·
[Planned ingestions](#planned-ingestions)

## Observing policy

Observation ingestion is limited to **ground-based and airborne visual/optical
observations**, including observations by eye, photographic and electronic
measurements, and infrared or ultraviolet observations. **Space-based observations
and radar measurements are excluded.** Record platform, method and spectral band
where known; unresolved provenance must be resolved before admitting a new
observational collection. These are selection requirements, not a claim that the
current importer automatically enforces every one of them.

A catalog’s geocentric or topocentric reduction label does not identify its
observing platform. Preserve reduced terrestrial observations and their correction
dependencies. Model predictions, format documentation and reference/calibration
resources may support the research but are not admitted as additional observations.
Citing a reference resource does not authorize importing its excluded observing
records. Record model and reference provenance, including any dependence on
space-based or radar measurements, explicitly.

## Intended uses

| Collection | Principal contribution | Interpretation required for an analysis |
| --- | --- | --- |
| Tycho’s recorded material | Historical motion, measurement practice, reductions and selected distance investigations | Timing, signs, measurement type, site/instrument and correction state. |
| Other historical works and volumes | Observations of multiple bodies, historical corrections, model parameters and worked calculations | Observer attribution, publication lineage, numerical role, native units and unresolved interpretations. |
| Pafko’s transcription | Independent transcription controls | Which properties agree; these remain the same underlying observations. |
| JJMO instrument settings | Reconstruction of observing and parallax procedures | Calibration, motion estimation, timing, geometry and uncertainty. |
| JPL/USNO coordinate products | Comparisons using documented reduced observations | Origin, frame, time scale, limb conventions and corrections already applied. |
| LCO image metadata | Identification of external image versions | Pixel availability, spectral band, timing, image suitability, astrometric calibration and measurement extraction. |

Eligibility belongs to a [named analysis](catalog-terms.md), not to an entire
collection merely because it has been imported. In particular, already applied
parallax corrections remain dependencies of reduced coordinate products.

## Ingested Historical Sources

| Source | Material | Availability |
| --- | --- | --- |
| Tycho Brahe, *Thesaurus Observationum*, Opera Omnia X–XIII | Mars observations, clocks, calibrations, historical calculations and supporting records across four volumes | [Available: 17,043 quantities](../resources/catalog/README.md) |
| Tycho Brahe, *Thesaurus Observationum*, Opera Omnia X–XIII | Jupiter and Moon observations and reductions, with directly related solar and stellar calibration | [Available: 36,453 quantities](#jupiter-and-moon-coverage) |
| Tycho Brahe, *Thesaurus Observationum*, Opera Omnia X–XIII | Sun, Saturn, and Venus observations, reductions, and supporting records | [Available: 46,300 additional quantities](#sun-saturn-and-venus-coverage) |
| Tycho Brahe, *Thesaurus Observationum*, Opera Omnia X–XIII | Mercury, seven comet accounts, fixed-star observations and catalogs, follow-up readings of the new star of 1572, and supporting records | [Available: 50,647 additional quantities](#full-log-coverage) |
| [Wayne Pafko, Mars transcription](https://www.pafko.com/tycho/) | Independent transcription used to reconcile entries in Tycho’s books | 923 linked validation controls; not an additional observing program |
| Tycho Brahe, [*Astronomiae Instauratae Progymnasmata*](https://arsastronomica.com/works/tycho-brahe-astronomiae-instauratae-progymnasmata/) (1610 edition) | Observations, refraction tables, reference coordinates and distance investigations | [22,903 quantities](historical-books-ingestion.md) |
| Longomontanus, [*Astronomia Danica*](https://arsastronomica.com/works/longomontanus-astronomia-danica/) (1640) | Observations, planetary parameters and historical model formulations | [35,323 quantities](catalog-record-audits.md#danica-and-the-new-translation) |
| John Flamsteed, [*Historia Coelestis Britannica*, volume I](sources.md#john-flamsteed) (1725) | Observations of stars, planets, the Moon, the Sun, Jupiter’s satellites and comets, with calibration tables, reductions and corrections | [69,220 quantities](catalog-record-audits.md#flamsteeds-first-volume) |
| Origanus, [*Ephemerides Brandenburgicae*](https://arsastronomica.com/works/david-origanus-ephemerides-brandenburgicae/) (1609), supplied introductory edition | Calendars, conventions, tables and astronomical examples; no claim of complete daily ephemeris volumes | [88,727 quantities](historical-books-ingestion.md) |
| Snellius, [*Observationes Hassiacae*](https://arsastronomica.com/works/willebrord-snellius-observationes-hassiacae/) (1618) | Hessian observations and records attributed to other astronomers | [6,189 quantities](historical-books-ingestion.md) |
| Ursus, [*Fundamentum Astronomicum*](https://arsastronomica.com/works/nicolaus-reimers-ursus-fundamentum-astronomicum/) (1588) | Geometry, reductions and planetary theory | [43 quantities](historical-books-ingestion.md) |
| Riccioli, [*Astronomia Reformata*](https://arsastronomica.com/works/giovanni-battista-riccioli-astronomia-reformata/) (1665) | Collected observations, numerical theories, refraction and parallax | [114,145 quantities](historical-books-ingestion.md) |
| Riccioli, [*Almagestum Novum*](https://arsastronomica.com/works/giovanni-battista-riccioli-almagestum-novum-tomus-primus-pars-prior/) (1651), supplied tome-I edition | Observations, astronomical tables and numerical model evidence | [35,791 quantities](historical-books-ingestion.md) |
| [Greenwich, Paris and Main](observatories-1859.md) | Stellar registers for 1859, calibration, reductions and calculation of aberration | [233,329 quantities](historical-acquisitions.md#greenwich-and-paris-in-1859) |
| [39 further selections including Hevelius, Brahe and Clavius](historical-acquisitions.md) | Observing journals, instrument divisions, stellar and planetary tables, calendars and worked examples | [408,041 quantities](#historical-works-under-review) |

The supplementary works contribute 1,013,711 quantities. The
[first seven books](historical-books-ingestion.md) contribute 303,121,
the [42 additions in 1.4.11 and 1.4.12](historical-acquisitions.md) contribute 641,370
and [Flamsteed’s first volume](catalog-record-audits.md#flamsteeds-first-volume) contributes 69,220.
The [book source guide](sources.md) links editions, PDFs and original witnesses.
The [historical evidence guide](historical-findings.md) identifies relevant sections
and distinguishes new observations from repeated accounts of earlier evidence.

The [Danica review](catalog-record-audits.md#danica-and-the-new-translation) separates printed readings from editorial alternatives. In [Flamsteed’s selection](../resources/catalog/search.html?source=flamsteed-historia-coelestis-vol1), 67,715 entries have exact numerical magnitudes and 1,505 retain expressions awaiting interpretation. A setting and its conversion to an angle can describe the same observation.

### Jupiter and Moon coverage

The catalog extends coverage of the four-volume observing logs from Mars to
Jupiter and the Moon. The Moon selection includes dedicated observing sections,
eclipses, occultations, and comparisons recorded elsewhere in the logs. Both
selections include directly related solar and stellar readings, clock settings,
refraction, parallax, and historical reductions. [Editions and printed witnesses](sources.md)

| Opera Omnia volume | New quantities in the Jupiter selection | New quantities in the Moon selection |
| --- | ---: | ---: |
| X | 1,096 | 4,714 |
| XI | 2,896 | 6,278 |
| XII | 4,879 | 10,243 |
| XIII | 3,689 | 2,658 |
| **Total** | **12,560** | **23,893** |

The Jupiter and Moon selections contribute 36,453 quantities across 9,710
source groups. Reconciliation by source location identified 1,578 shared
occurrences whose existing records are reused. The totals include calibration
data and calculations alongside observations. For 16,071 quantities, the
catalog preserves the literal reading and source location with its numerical
interpretation still unresolved. Analysis eligibility requires separate
review of the measurement role, time convention, reference objects, and
applied corrections. [Catalog terminology](catalog-terms.md)

Together, the Mars, Jupiter, and Moon selections contribute 53,496 quantities
from Tycho’s four observing volumes.

### Sun, Saturn, and Venus coverage

The verified source bundles cover all four volumes. The solar selection includes
meridian altitudes, declinations, clock readings, eclipse records, and related
instrument, refraction, and parallax evidence. The Saturn and Venus selections
include observing sections, mixed-target passages, and the historical reductions
and reference readings that accompany them. [Editions and printed witnesses](sources.md)

| Opera Omnia volume | Sun | Saturn | Venus | Total added quantities |
| --- | ---: | ---: | ---: | ---: |
| X | 5,676 | 750 | 3,132 | 9,558 |
| XI | 7,263 | 1,933 | 4,226 | 13,422 |
| XII | 4,512 | 3,960 | 6,356 | 14,828 |
| XIII | 1,722 | 4,861 | 1,909 | 8,492 |
| **Total** | **19,173** | **11,504** | **15,623** | **46,300** |

The additions span 12,239 source groups and include 595 separate context entries.
The quantity totals cover observations, calibration values, and calculations.
Verified source matches reuse existing readings. Unresolved expressions retain
their original notation and citations. Through the Sun, Saturn, and Venus
selections, Tycho’s four observing volumes contribute 99,796 quantities. Year
assignments for shared date claims follow the printed section headings.

### Full Log Coverage

The expanded coverage draws on the final editions of all four volumes. It
includes Mercury, the comet accounts for 1577–1578, 1580, 1582, 1585, 1590,
1593, and 1596, fixed-star observing sections and catalogs, and the 1573
follow-up readings of the new star of 1572. A sweep across the complete log
bodies also captured comparison readings, clock and instrument entries,
correction and reduction material, and separate notes about observing
circumstances. [Editions and printed witnesses](sources.md)

| Opera Omnia volume | Added in the 1.3.0 intake | Quantities in 1.4.15 |
| --- | ---: | ---: |
| X | 11,737 | 32,896 |
| XI | 14,807 | 40,148 |
| XII | 12,417 | 49,765 |
| XIII | 11,661 | 28,735 |
| **Total** | **50,622** | **151,544** |

Releases 1.3.1 to 1.3.3 held 150,443 quantities from the four volumes. Release
1.3.4 merges 175 records that repeated a printed value or held a part of one
into their readings. Release 1.4.5 adds eleven values that pages of volume X
print and the catalog did not hold. Release 1.4.6 adds 1,263 more: 1,119 in
volume X, 23 in XI, 5 in XII, and 116 in XIII.

The 1.3.0 additions span 2,397 source groups and include 1,698 separate observing
context records. The release reuses existing records for matched source
occurrences and preserves 46,423 of the added quantities as cited literal
expressions with unresolved numerical interpretation. Its addition totals
exclude 45 candidate spans flagged for overlap and 32 candidates awaiting
printed page citations.

#### Interpretation review

[Release 1.4.15](../resources/catalog/README.md#download) contains **1,422,057 quantities**. The review
made for release 1.3.1 classifies 8,341 of the initially unresolved entries and establishes exact
values for another 14,234 whose uses remain open. It also recovers the complete
expressions for three earlier readings while preserving their original
fragments and identities.

The review accounts for all 45 whole-log overlap flags and 249 earlier
matching flags. Two possible locations remain for one daily-motion entry.
It recovers all 32 missing page citations on 19 lines and corrects eight
reading citations and three context locators in Volume X. The supplements
contribute 25 distinct quantities and 1,657 context records.

Of the 23,848 initially unresolved entries that still lack an exact conversion,
1,478 are documentary context, including star identifiers and calendar
labels. Most of the remainder need evidence for the unit places or the
purpose of a standalone number. Dates, clock origins, and observational
roles retain their source qualifications. [Catalog terminology](catalog-terms.md)

The audits traced dates and labels past changes of subject, identified the tables behind predictions, and checked recorded expressions against the printed editions. The reports give the affected releases, corrections, and limits. [Audit of the four logs](catalog-record-audits.md#audit-of-the-tycho-log-records) · [Audit of the other collections](catalog-record-audits.md#audit-of-the-other-works) · [Edition findings](edition-findings.md)

## Modern observing programs

| Source | Imported material | Availability |
| --- | --- | --- |
| [John J. McCarthy Observatory, 2001 experiment](https://www.mccarthyobservatory.org/pdfs/pm020102.pdf) | Five early/late observing pairs, original dial settings, EDT clocks, calibration and reported results | [Available](../resources/catalog/README.md) |
| [John J. McCarthy Observatory, 2003 experiment](https://www.mccarthyobservatory.org/pdfs/pm031117.pdf) | 31 Mars/star readings, 12 calibration pairs, original settings and reported calculations | [Available](../resources/catalog/README.md) |
| JPL optical transit compilation: [Washington 6a](https://ssd.jpl.nasa.gov/dat/planets/trnstswash6a.txt), [6b](https://ssd.jpl.nasa.gov/dat/planets/trnstswash6b.txt), [6c](https://ssd.jpl.nasa.gov/dat/planets/trnstswash6c.txt), [9-inch](https://ssd.jpl.nasa.gov/dat/planets/trnstswash9.txt) | Complete selections: 15,625; 3,204; 2,301; and 3,970 source rows respectively, across all recorded targets | [Available](../resources/catalog/README.md) |
| [JPL Herstmonceux](https://ssd.jpl.nasa.gov/dat/planets/trnstsherst.txt), [La Palma](https://ssd.jpl.nasa.gov/dat/planets/trnstslplma.txt), [Tokyo](https://ssd.jpl.nasa.gov/dat/planets/trnststokyo.txt), [Bordeaux](https://ssd.jpl.nasa.gov/dat/planets/trnstsbordx.txt) | Complete selections: 2,976; 3,904; 342; and 473 rows respectively, including planets and satellites | [Available](../resources/catalog/README.md) |
| [USNO W1J00 and W2J00, VizieR I/334](https://cdsarc.cds.unistra.fr/viz-bin/cat/I/334) | Complete Solar System tables: 4,383 and 11,566 rows, including minor planets; UT1 epochs, limb and instrument information, and W1 absolute-minus-Hipparcos differences | [Available](../resources/catalog/README.md) |
| [Carlsberg Meridian Catalogs 1–11, I/256](https://cdsarc.cds.unistra.fr/viz-bin/cat/I/256) | Complete `planet.dat`: 25,848 rows, with TT epochs, apparent positions, available magnitudes and quality flags | [Available](../resources/catalog/README.md) |
| [Tokyo PMC88, I/188](https://cdsarc.cds.unistra.fr/viz-bin/cat/I/188) | Complete `planets` table: 664 rows, with UT1 epochs, positions, applied phase corrections, published residuals and available magnitudes | [Available](../resources/catalog/README.md) |
| [Las Cumbres Observatory archive](https://archive.lco.global/) | Metadata and checksum identities for 1,963 verified science-file versions | [Available metadata](../resources/catalog/README.md); image pixels remain external |

The modern numerical imports contain **256,802 quantities**. Observing rows, individual
quantities, calibration pairs and image versions are different counting units.
The twelve digital Solar System tables contain 75,256 source rows and 256,485
quantities. The other 317 quantities belong to JJMO records. Existing Mars
identities are retained: the full-table extension adds 247,900 quantities rather
than importing the earlier 8,585 quantities again.

There are 360 individually recorded candidate JPL/USNO overlaps. Additional
cross-publication overlap warnings accompany the complete digital tables,
including JPL/Carlsberg and JPL/Tokyo products. Both source occurrences are
retained; these totals do not establish a count of independent observations.

UT, UT1, TT, UTC and EDT remain distinct source conventions. Original coordinate
frames, limb labels and correction histories accompany the values. Reduced
coordinates do not become raw readings through import.

Carlsberg’s Geographos positions remain topocentric, as its documentation specifies;
its other planetary-table positions are geocentric. Minor-planet numbers and
original names are retained, including spelling variants, separately from satellite
identities. Tokyo phase corrections remain already-applied source quantities and
are not applied again. Native JPL station codes are preserved, including `9501`
in the La Palma file.

Three qualifications matter when selecting JPL coordinates. The catalog flags 803 all-zero fields as missing placeholders. It retains the unsigned magnitudes of 192 zero-degree declinations with an uncertain sign. Of 350 whole-minute coordinates in Washington 6b and 6c, 338 have a USNO counterpart that omits the seconds. The other 12 have no USNO counterpart in the catalog. Seven of the 350 also carry the uncertain-sign flag. The preserved fields and flags distinguish these cases when querying derived coordinates. [Release notes](../CHANGELOG.md) · [Modern record audit](catalog-record-audits.md#audit-of-the-other-works)

Washington 6a also contains 832 pairs of printed residual fields. Their native
expressions are preserved in SQLite’s `source_lines`; they are supporting source
context, outside the quantity-row totals above. The linked JPL format description
does not specify their numerical scale, so no physical-unit conversion is assigned.
See the [native-field query](../resources/catalog/README.md#inspect-native-jpl-residual-fields).

Companion mean stellar catalogs, Carlsberg weather, extinction and photometric
series remain [separate queued selections](data-sources.md#digital-companion-collections).
They are not included in these numerical coverage totals.

## Planned Ingestions

The following selections are planned. Where a work or collection is already partly
ingested, only the additional material specified below is queued. Historical
findings and analysis questions are described in the [evidence guide](historical-findings.md).

### Historical Works and Records

| Planned acquisition | Material | Prerequisite |
| --- | --- | --- |
| Further works by Tycho, including cited material in *Opera Omnia* V and VIII | Mars commentary, calculations, correspondence and supplementary observations | Identify editions and cited passages; establish relationships to the logs. |
| Hevelius and other Ars Astronomica authors | Historical observations, reductions and supporting tables | Continue the [review of the 43 volumes and shorter works](#historical-works-under-review). |
| Origanus, daily ephemeris volumes beyond the ingested *Introductio* | Dated predictions and supporting tables | Identify the volumes and years actually available; keep predictions distinct from observations. |
| Riccioli, *Almagestum Novum*, Tome I, Part 2 | Additional observations, tables and theories | The selection includes comet tables, distances and parallax calculations. Attribution remains open for some passages. |
| Mästlin’s ephemerides and other external tables cited in the logs | Historical prediction and reduction inputs | Identify the cited editions and tables; references alone do not establish their numerical contents. |
| Lalande’s publication of the 1593 Mars observations, *Mémoires de l’Académie* (1757), p.411 ff. | An additional publication witness to Tycho’s observations | Locate the published pages and establish their relationship to Bartholin’s copy. [Citation context](historical-findings.md#earlier-mars-editions-and-manuscript-witnesses). |
| Additional Copenhagen, Paris and Vienna manuscript witnesses described by Dreyer | Observing entries, copies, variants and calculations absent from other witnesses | Identify the manuscripts and accessible scans; define a bounded selection. |

### Historical works under review

The [inventory by source](historical-acquisitions.md) covers 43
works and volumes. Of these, 42 supply numerical selections. Brahe’s
*Triangulorum praxis* supplies mathematical methods. The [1859 registers](observatories-1859.md)
alone supply the new observations for the annual aberration study.
The table gives the selections available in release 1.4.15.

| Selection | Material represented | Quantities | Awaiting numerical interpretation |
| --- | --- | ---: | ---: |
| Main, Greenwich and Paris XV | The 1859 stellar registers, instrument checks, reductions and Main’s calculation | 233,329 | 11,023 |
| Hevelius, *Machina Coelestis* I and II | Instrument divisions, clock readings, angles, eclipse phases and stellar separations | 106,102 | 2,454 |
| Brahe and Gassendi | Stellar tables, comet positions, lunar and planetary calculations and instrument geometry | 8,410 | 1,668 |
| Scheiner, Wendelen, Riccioli, Gassendi and Röslin | Solar flattening, obliquity, historical periods, comet tables, astronomical distances and parallax | 18,084 | 5,494 |
| Scheiner, Hevelius and Wendelen | Solar geometry, the 1645 eclipse at Danzig, comet tables, parallax calculations and geographical coordinates | 49,501 | 12,407 |
| Medieval observing and computing traditions | Solstitial distances, stellar positions, calendar tables and planetary motion | 8,553 | 3,186 |
| Clavius and other mathematical and astronomical works | Numerical tables, navigation, sundials and worked examples | 217,391 | 30,850 |
| **Total** | **Selected material** | **641,370** | **67,082** |

Each count includes separate steps in calculations, repeated publications
and corrections. A field that cannot yet be converted keeps its source
expression. Other tables, prose and diagrams still need review.

Hevelius prints both his own stellar distances and those of other authors.
His *Selenographia* and *Machina Coelestis* also describe the same solar
eclipse at Danzig on August 21, 1645. The [casebook](casebook-historical-tables.md#parallel-accounts-of-the-same-reading)
explains how to distinguish repeated publications from independent evidence.

<a id="stellar-observing-books-awaiting-transcription"></a>

### Greenwich and Paris stellar observations for 1859

The [annual aberration study](annual-motion-1859.md) uses **1859 at both
observatories**. The [published selection](observatories-1859.md) includes
Main’s 1859 entries, Greenwich and Paris XV. Paris XII and the 1859 rows in
Paris XVI remain separate prospects. The [Greenwich volume index](https://www.royalobservatorygreenwich.org/articles.php?article=932)
lists each annual volume and its introduction separately. Paris published
the main 1859 series in [*Annales de l’Observatoire impérial de Paris. Observations*, tome XV](https://www.persee.fr/issue/aopo_2022-8635_1861_num_15_1)
in 1861. Two other Paris volumes supply methods and additional 1859 observations.
[Why 1859?](historical-findings.md#stellar-observations-and-annual-aberration)

| Book and section | What to preserve for 1859 |
| --- | --- |
| [Greenwich observations for 1859](https://books.google.co.uk/books?id=ZLY0AQAAMAAJ&pg=PP5) and [introduction](https://articles.adsabs.harvard.edu/pdf/1861GOAMM..21....1A) | Transit Circle stellar passages and zenith distances, clock and circle checks, and the separate Reflex Zenith Tube observations of γ Draconis. Include the settings and reversal information where printed. |
| Paris XV, [meridian telescope, pp. 1–156](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1052), and circumpolar stars, pp. 157–158 | Clock readings, wire counts, observer and diurnal aberration corrections, clock corrections and published right ascensions. Include the [instrument checks and Polaris observations, pp. 1–17](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1050). |
| Paris XV, [Gambey mural circle, pp. 159–288](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1054) | Original and corrected readings, weather, refraction, collimation from fundamental stars and apparent north polar distances. Keep the derived fundamental-star positions on pp. 289–311 separate. Check the errata on p. 367. |
| Paris XII, observations for **1856**, [Villarceau, pp. 1–89](https://www.persee.fr/doc/aopo_2022-8635_1860_num_12_1_1109) and [Le Verrier, pp. 90–140](https://www.persee.fr/doc/aopo_2022-8635_1860_num_12_1_1110) | The [1859 introduction](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1047) refers back to these unchanged methods. Use them for instrument constants and reduction rules. Use the 1859 determinations for the year’s corrections. |
| Paris XVI, observations for **1860**, [Fortin mural circle, pp. 195–228](https://www.persee.fr/doc/aopo_2022-8635_1862_num_16_1_1074) | This section spans 1858–60. Select the 1859 rows for a separate instrument check. Retain Fortin’s own correction terms. |

Use the final reviewed transcriptions and translations for ingestion. Scans
and unverified OCR remain outside the catalog. Preserve the headings, site,
instrument, observer, clock convention, time, star identification and printed
page for each series. Link settings, reductions and repeated publications
of the same sight. [Main’s grouped results](aberration-1859.md#what-did-main-actually-measure)
can check the Greenwich reductions without adding observations.

### Other years and observatories

These are **candidates for comparison**. The [Greenwich index](https://www.royalobservatorygreenwich.org/articles.php?article=932)
lists annual books for every year below. The Paris volumes contain both
meridian telescope and Gambey mural-circle sections. Confirm shared stars,
seasonal coverage and usable calibration records before extending the sample.

| Observing years at Greenwich and Paris | Paris observing books | What the additional years could test |
| --- | --- | --- |
| 1858 and 1860 | [XIV](https://www.persee.fr/issue/aopo_2022-8635_1861_num_14_1) and [XVI](https://www.persee.fr/issue/aopo_2022-8635_1862_num_16_1) | First extensions on either side of 1859. Repeat the prediction in a new year and check all three years of the Fortin series. Account for the Greenwich room changes in 1858. |
| 1861–63 | [XVII](https://www.persee.fr/issue/aopo_2022-8635_1863_num_17_1), [XVIII](https://www.persee.fr/issue/aopo_2022-8635_1863_num_18_1) and [XIX](https://www.persee.fr/issue/aopo_2022-8635_1864_num_19_1?sectionId=aopo_2022-8635_1864_num_19_1_955) | Extend the span beyond Main’s fit. With 1857–60, these years cover [Chandler’s first seven-year interval](https://adsabs.harvard.edu/pdf/1901AJ.....22...57C#page=3) for studying latitude variation. |
| 1856–57 | [XII](https://www.persee.fr/issue/aopo_2022-8635_1860_num_12_1) and [XIII](https://www.persee.fr/issue/aopo_2022-8635_1861_num_13_1) | Compare coverage around the relocation and change to the mercury support. Keep each configuration separate. |
| 1852–55 | [X, 1852–53](https://www.persee.fr/issue/aopo_2022-8635_1866_num_10_1) and [XI, 1854–55](https://www.persee.fr/issue/aopo_2022-8635_1869_num_11_1) | Complete the early part of Main’s series. Check daytime gaps at Greenwich and the additional Fortin circle at Paris in 1852–54. |

**Washington offers a third site.** The [1861 US Naval Observatory volume](https://books.google.com/books/about/Astronomical_and_Meteorological_Observat.html?id=JkRHAAAAcAAJ)
includes transit observations and stellar reduction constants. The [1851–52 volume](https://www.govinfo.gov/content/pkg/GOVPUB-N14-602e72b811cd3a938f9b69f6af20061d/html/GOVPUB-N14-602e72b811cd3a938f9b69f6af20061d.htm)
overlaps in 1852 and warns that clock corrections could reuse the very
transits being evaluated. The [1853–60 appendix](https://upload.wikimedia.org/wikipedia/commons/f/f9/Results_of_observations_made_at_the_United_States_Naval_observatory_with_the_transit_instrument_and_mural_circle_in_the_years_1853_to_1860%2C_inclusive_%28IA_resultsofobserva00unitrich%29.pdf#page=11)
includes transit results for part of 1858 and for 1859–60, with mural-circle
results only through 1858. Its 1859 positions are reduced to 1860.0.
An independent seasonal test would require recovering the dated observations
and the corrections applied to them.

### Digital Companion Collections

| Planned collection | Tables or material | Prerequisite |
| --- | --- | --- |
| [Carlsberg I/256](https://cdsarc.cds.unistra.fr/viz-bin/cat/I/256), stellar tables | Mean stellar positions and annual reference-star positions, including `stars.dat`, `fk5u.dat` and `fk5l.dat` | Define table coverage; preserve mean epochs and reference-system dependencies. |
| [USNO I/334](https://cdsarc.cds.unistra.fr/viz-bin/cat/I/334), stellar tables | W1J00 and W2J00 mean stellar catalogs | Preserve separate coordinate epochs, uncertainty estimates and calibration dependencies. |
| [Tokyo I/188](https://cdsarc.cds.unistra.fr/viz-bin/cat/I/188), stellar catalog | PMC88 mean stellar positions and associated fields | Preserve mean epochs and the catalog’s coordinate conventions. |
| Carlsberg meteorological and extinction tables | `met*.dat` and `ext.dat` | Size the selection explicitly; preserve timestamps, environmental units and acceptance flags. |
| Carlsberg photometric time series | Variable-star, nova and suspected-variable magnitude tables | Select tables and retain object identifiers, epochs and photometric qualifications. |

### Additional Modern Collections

Other public terrestrial and airborne optical datasets will be added when
identified. Each selection needs a source, observing platform, measurement method,
time conventions, reduction history and redistribution terms before acquisition.

## Supporting sources

The catalog also retains source identities for the
[JJMO instrument description](https://www.mccarthyobservatory.org/pdfs/pm020425.pdf),
[JPL optical format specification](https://ssd.jpl.nasa.gov/dat/planets/optical_format.txt),
[USNO reduction publication](https://arxiv.org/abs/1605.09780), and supporting
stellar catalogs. These are not extra Mars observing sequences.
Captured [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) responses are model
comparison artifacts, separately identified from observations.

The [combined download](../resources/catalog/README.md) contains both historical
and modern numerical records in one catalog. Project contributions are
[CC0-1.0](../DATA_LICENSE.md); third-party sources retain their own terms.
Original reports and image pixels are linked rather than bundled.

Future books and online collections will be listed here with their coverage,
observational role and availability. See the [research program](research-plan.md)
for how these sources support model comparisons, corrections and distance studies.
