# Research program

Tychonides investigates celestial motion through Tycho Brahe’s observations and the
astronomical theories used to interpret them. Mars provides a common thread through
orbital geometry, historical model comparison, observational accuracy and distance.

The catalog provides recorded quantities and source context. The milestones below
guide historical reconstructions, correction comparisons, and tests of what the
observations can resolve.

<a id="research-strands"></a>

## Research objectives

| Strand | Research purpose |
| --- | --- |
| Observation catalog | Source-linked measurements and calculations from [Tycho’s four logs](data-sources.md#full-log-coverage), seven supplementary historical books, and modern optical collections. |
| Mars apparent motion and geometry | [The 1595 retrograde passage](mars-apparent-motion.md) compares 21 reductions on 16 dates with four model geometries and a modern ephemeris, including station dates, retrograde span, and model-relative distances. [The oppositions of 1580 to 1600](mars-oppositions.md) repeat the comparison under the same rules. |
| Historical model comparison | The 1595 study includes a geometry comparison at a common opposition longitude. [Every table and ephemeris prediction printed in the logs](printed-predictions.md) is compared with the log and a modern ephemeris. Extend to independently reconstructed historical ephemerides and Ursus’s formulation where the sources permit. |
| Interactive visualization | Linked views of planetary geometry, observed directions, predictions and residuals. |
| Kepler and opposition tables | The passage from readings through reductions to constructed opposition tables. |
| Mars, Jupiter, and Saturn parallax | [Historically recorded and modern corrections](planetary-parallax-comparisons.md), with diurnal-parallax sensitivity and orbital triangulation as separate research questions. |
| Mercury and Venus parallax | [Historical reductions and the 1590 Venus experiment](mercury-venus-parallax.md), with historical and modern distance and refraction assumptions. |
| Accuracy and refraction | [The printed refraction tables](refraction-tables.md) of Tycho and Riccioli are compared with modern refraction. [Planetary correction comparisons](planetary-parallax-comparisons.md) vary distance and refraction independently. Extend to calibrated observing sessions and quantify instrument, timing, and atmospheric effects. |
| Stellar aberration | Test whether dated terrestrial stellar observations and their calibration records permit an independent determination of annual aberration, with refraction, instrument and seasonal effects evaluated separately. Mean catalog positions and corrections already applied retain their distinct roles. |
| Other planets and records | Planetary, lunar, cometary and stellar observations within the same source-based approach. |

The [status page](status.md) records where each objective and milestone stands.

## Next research milestones

| Milestone | Deliverable | Completion criterion |
| --- | --- | --- |
| First astronomical subset | Versioned selection with measurement roles, signs, timing, sites, instruments, reference objects and correction states | Each selected value and epoch or interval has traceable evidence; exclusions, dependencies and supported alternatives are listed. |
| Historical calculation reconstruction | Selected printed examples and parameter tables implemented | Examples reproduce within declared tolerances; discrepancies and edition choices are documented. |
| First observation–prediction comparison | Predictions, residual table, plot and run configuration | An independent run reproduces the numbers; plotted points match the export and resolve to source records. |
| Parallax feasibility | Recovery experiments at the actual cadence under declared error assumptions | Report zero-signal false positives, recovery bias, uncertainty coverage, detectable range and confounding effects. A useful bound or sensitivity limit completes this milestone; a positive detection is not required. |
| Scientific visualization | Interactive views of the accepted calculations | A selected point resolves to the same observation, interpretation, prediction and residual as the analysis export. |

The 1595 study provides a reproducible date-level comparison with source-linked
inputs, figures, and numerical residuals. Measurement-level comparisons require
justified observing times, instrument and site evidence, and correction states.
Historical reconstruction and targeted source extraction can proceed alongside
that work.

For Mars, the next steps move from repeating the date-level comparison at
additional oppositions to reproducing published calculations at their stated
epochs. Predictive comparisons will use documented historical parameters and
reserve whole apparitions for evaluating refitted models. Parallax feasibility
and interactive views can build on the validated observation and prediction
records.

## Planned studies

These studies follow from statements that Tycho and Longomontanus print, or
from records in the logs that bear on a published study. A study leaves the
list when its results are on the [studies page](studies.md). Each will report
what the records show and the size of any difference from the printed
statement and from modern values.

### Extensions of published studies

| Study | Statement or record, and its place | What it would measure | Needed first |
| --- | --- | --- | --- |
| [The equation of time in Tycho’s eclipses of the Moon](equation-of-time.md) | Origanus prints tables of the equation of time under the Prutenic and the Tychonic motion of the Sun, and Riccioli prints one in two parts with his own obliquity. | Their tables beside the modern equation of time and beside Tycho’s two tables. | Record the degree of each cell in Origanus’s tables and the sign and operation of each column in Riccioli’s. |
| [Refraction in Tycho’s series for the Sun and for Spica](refraction-logs.md) | The logs also derive refractions for Jupiter with a statement about the seasons (*Opera Omnia* XI, p. 173) and for Mercury (pp. 204–206), and they set stellar estimates beside solar ones (pp. 222–223). | The refraction that those observations give, beside his two tables and modern refraction. | Resolve the units and the geometry of each table of components. |
| [Longomontanus’s theory of Mars](longomontanus-mars.md) | Longomontanus lists the observations, drawn from Kepler, from which he finds the changes of the annual orb (*Astronomia Danica*, p. 345), and he takes the latitude of his example of 1587 from a table (p. 401). | The semidiameter of the annual orb that each listed observation gives, beside his rule, and the latitudes from his table beside those from his geometry. | Type the cells of both tables with their row arguments. |
| [The Moon’s parallax in Tycho’s altitudes](moon-parallax.md) | The logs hold 908 further altitudes of the Moon in rows with no single azimuth, and declinations of the Moon from the armillaries. The rows name no instrument in the catalog. | The parallax that those readings show, by instrument, with the clock of each night set from the rows that carry an azimuth. | Record the instrument of each row and the count of hours of each clock. |
| [The stars on the meridian in Tycho’s logs](meridian-stars.md) | The logs hold 200 further meridian altitudes under shortened star names. They name the instrument of most readings in a column that the catalog does not yet hold, and they give declinations of the same stars by the armillae. | The difference from modern places by instrument and year, and the declinations by the armillae beside those that the meridian altitudes give. | Carry the star of each section and the instrument column of the three-column tables to each row, and type the declination lines as declinations. |
| [Distances between fixed stars](star-distances.md) | The logs hold 126 distances of 1589 from reference stars to stars that the catalog does not name (*Opera Omnia* XI, pp. 341–365), and further tests of the standard distance that the catalog does not carry as exact readings. They do not give the instrument of a reading in the catalog. Riccioli prints tables of distances between fixed stars (*Astronomia Reformata*, pp. 220–229; *Almagestum Novum*, pp. 420–439). | The same comparison for the stars of the catalog campaign and by instrument, and Riccioli’s tables beside Tycho’s distances and modern ones. | Name the second star of each row, type the remaining tests, and carry the instrument to each reading. |
| [The zero point of Tycho’s star catalog](zero-point.md) | Each daytime observation gives the distance of Venus from the Sun with the clock and both altitudes, and each night observation a distance of Venus from a star (*Progymnasmata*, pp. 157–192). The book prints the single result of each day of a pair. It goes on to the places of the other stars, and the catalog holds right ascensions and declinations of 100 of them and longitudes and latitudes of more than 200 (pp. 220–299). | The measured distances beside DE441 with refraction at the recorded altitudes, which would resolve the remainder of each investigation, and the single result of each day beside its own Sun. The places of the other stars beside modern ones. | Type the single results by day and case and the declinations of Venus, and identify each star of the book with a modern star. |
| [The new star of 1572](new-star.md) | The book prints altitudes of the new star taken at Kassel by the Landgrave of Hesse (*Progymnasmata*, pp. 493–503), the distances of the stars of Cassiopeia from one another (pp. 344–345), the places of the nine stars under the Copernican and Alphonsine reckonings (p. 370), and single distances from further observers. | The parallax and the refraction that the Kassel altitudes give, Tycho’s distances and places of the stars of Cassiopeia beside modern ones, and the place that each observer’s distances give. | Type the Kassel altitudes with their dates and culminations, mark the columns of the tables of pp. 430–436 and 654, and carry the pole star’s distance of p. 344 to its page. |
| [Tycho’s sizes and distances of the heavenly bodies](body-sizes.md) | Riccioli prints several hundred apparent diameters and distances of the heavenly bodies (*Almagestum Novum*; *Astronomia Reformata*), and Longomontanus prints distances in semidiameters of the Earth (*Astronomia Danica*). | The same comparison for each author whose figures they give. | Record the author and the configuration of each row, and the part that each figure of Tycho’s chapter plays in its computation. |
| [The parallax of Mars in 1582 and 1583](mars-parallax-1583.md) | A note of January 17, 1583 has Mars on the line from the foot of Erichthonius to the heart of Leo and says what the parallax of longitude will be found from (*Opera Omnia* X, pp. 243–244). The log also measures Mars from a star in the knee of the northern Twin and one in the armpit of the lower Twin. | The parallax in longitude that the alignment gives, and the parallax from the two further stars. | Identify the two stars; the log gives no coordinates for them. |

### New studies

| Study | Statement or record, and its place | What it would measure | Needed first |
| --- | --- | --- | --- |
| The comet of 1577 | The log takes the comet’s distance from one star at several hours of an evening and sets the change beside the comet’s daily motion, and it records altitudes and azimuths of the comet with the clock (*Opera Omnia* XIII, pp. 288–304). It also proposes comparisons with Hájek and Gemma. | The parallax that distances taken at different hours of one evening show, with the comet’s own motion within the evening taken out. | Type the distances of pp. 288–304 with their stars and hours, join the rows of the tables of altitudes and azimuths that carry no row label, and record the sense and stated correction of each azimuth and each correction of the clock. A first pass over the 22 complete pairs of altitude and azimuth that the catalog already types leaves an uncertainty of about half a degree in the parallax, so the study waits for the distances. |
| Refraction at the horizon in the eclipse of July 7, 1590 | Mästlin reports from Tübingen the eclipsed Moon nearly two degrees high as the Sun’s center rose, and the Sun two degrees high as the Moon’s center set (*Opera Omnia* XIII, pp. 246–247). | The refraction at the horizon that the report implies, with the mountain horizons it states. | Record the two altitudes, which the log gives in words, as catalog values, and establish both horizons. |
| The Moon’s inequalities in the logs | Tycho restores the lunar hypothesis in the *Progymnasmata* and prints lunar predictions in the logs. | The Moon’s observed places against DE441 by its distance from the Sun, beside his hypothesis. | The hours of the lunar entries, as for the [printed predictions](printed-predictions.md). |
| The comets of 1580, 1585, and 1590 | The log reduces its observations of three comets to right ascensions, declinations, longitudes, and latitudes, and it tabulates the comet of 1585 day by day from October 18 to November 15 (*Opera Omnia* XIII, pp. 306–387). | His places of each comet beside a modern orbit, and the scatter of the places about a smooth path. | Join each cell of the tables of pp. 330–331 and 370 to its column, and establish which observations each published orbit rests on. Where an orbit rests on Tycho’s own places, the comparison measures their scatter and not their difference from an independent path. |
| The comets of 1607 and 1618 in Longomontanus | Longomontanus traces the path of the comet of 1607, which is Halley’s comet, “from my own observations,” and treats “its small parallaxes”; he then gives the parallaxes, distance, and size of the comet of 1618 (*Astronomia Danica*, appendix on new stars and comets, chapters 9 and 10). The catalog holds 98 longitudes of the head of a comet from the work, with latitudes, declinations, daily motions, and distances from stars. | His places beside the modern orbit of each comet, which for 1607 rests on the comet’s other returns, and the parallax that his own figures allow. | Carry the date and hour to each row of the tables; few rows carry one now. |
| Longomontanus’s theories of the other planets | Longomontanus gives theories of Saturn and Jupiter with that of Mars, and theories of Venus and Mercury, each with tables (*Astronomia Danica*, pp. 357–399 and 426–457). He prints his own distances of Venus from the Sun on December 12 to 16, 1610 (p. 185). | Each theory run from its own epochs, beside the planet’s longitudes and latitudes in Tycho’s logs and a modern ephemeris, as for [Mars](longomontanus-mars.md). | Select the elements and epochs of each theory and confirm them against their pages. The logs hold 52 longitudes of Jupiter, 45 of Saturn, 36 of Mercury, and 30 of Venus that carry a date. |
| The precession of the fixed stars | Tycho finds that the fixed stars advance “precisely 51 seconds” a year, from Spica over the 70 years since Copernicus and from a star of Leo over 1,713 years since Hipparchus (*Progymnasmata*, chapter 2). | His rate beside the modern rate of his time, and each older place he uses beside the modern place of its star at that date. | Carry the page to the rows of this passage, which have none, and record the star, the observer, and the year of each place. |
| The azimuth circles and the observing clocks | The logs record azimuths with altitudes and the clock for the Sun, Venus, the Moon, and stars, and they carry notes on the errors of the clocks. | The zero of each azimuth circle by year and the error of the clock night by night, and then the refraction of the Sun and of Venus at every altitude at which they were taken. | Record the instrument and the sense of each azimuth. |
| The Moon’s apparent diameter in the logs | The logs hold nine apparent diameters of the Moon, and the *Progymnasmata* takes 33′ at the Moon’s mean distance (p. 474). | Each measured diameter beside the modern diameter of that hour and beside his printed semidiameters. | Read the nine entries against their pages for the hour and the method of each. |
| The star catalog of the *Astronomia Danica* | Longomontanus prints the longitude, latitude, and magnitude of 778 fixed stars (*Astronomia Danica*, pp. 202–217). | Longomontanus’s places beside Tycho’s for the same stars and beside modern ones, and his magnitudes beside modern ones. | Identify each star with a modern star, as for the stars of the [*Progymnasmata*](zero-point.md). |
| Tables of declination and right ascension | The *Progymnasmata* prints tables of the declination and right ascension of points of the ecliptic (pp. 81–90), and Longomontanus prints the same with oblique ascensions (*Astronomia Danica*, pp. 55–72). | Each table recomputed from its own obliquity, with the size and pattern of the differences. | Confirm that each cell carries its degree of the ecliptic. |
| Longomontanus’s table of places | Longomontanus prints a table of 184 places with a longitude, a latitude, and a difference of time between meridians for each (*Astronomia Danica*, pp. 199–200). | His latitudes and differences of longitude beside modern coordinates, by region. | Identify each place with a modern one and record the meridian from which each longitude is counted. |

The [historical evidence guide](historical-findings.md) locates most of these
passages. The [status page](status.md#next-up) gives the order of work.

## Ingestion program

These are parallel workstreams, not a fixed import order. All follow the
[observing policy](data-sources.md#observing-policy) and [ingestion strategy](ingestion-strategy.md).

| Workstream | Material | Completion criterion for each release |
| --- | --- | --- |
| Tycho’s four observing logs | Planets, the Sun and Moon, fixed stars, comets, the new star, and supporting observations and calculations | [Full log coverage](data-sources.md#full-log-coverage) documents source evidence and unresolved cases. Establish eligibility for each analysis. |
| Other works by Tycho | Relevant observations, calibrations, correction tables and model inputs, including the Progymnasmata | Identify work and edition, classify evidential roles and trace repeated accounts to their earlier records. |
| Other historical astronomers | Hevelius and other relevant authors in Ars Astronomica | Identify the available public work and edition before selecting passages; establish observer and publication lineage, units and eligibility. |
| Additional modern collections | Suitable datasets as they are found | Establish platform, measurement method, spectral band, timing, reduction history, provenance and redistribution terms before import. |

The [source directory](data-sources.md) lists ingested collections and planned
acquisitions with their prerequisites. [Historical evidence for modern analysis](historical-findings.md)
collects located passages, historical claims and interpretation questions. A source is
not counted as imported merely because its book or archive has been identified.

The [seven-book acquisition](historical-books-ingestion.md) adds 303,175
quantities across the selected editions. The [planned acquisitions](data-sources.md#planned-ingestions)
include further works by Tycho, Hevelius and others, and additional modern
datasets. Unresolved interpretations remain research inputs.

## Model-comparison protocol

| Mode | Question |
| --- | --- |
| Historical reconstruction | Does the implementation reproduce this edition’s geometry, parameters and procedures? |
| Prediction with published parameters | How do those specified historical predictions compare with the selected observations? |
| Refit and predictive evaluation | How well does the formulation predict observations withheld from a new fit? |

Each comparison records the formulation and edition, parameter sources, adjustable
parameters, selection rules, correction scenarios, residual definition and units,
and fitting/evaluation groups. Where known, identify observations used to establish
the historical parameters; otherwise mark that dependence unknown. Reproducing a
historical fit is not independent prediction.

Freeze selection and correction rules before comparing results. Keep repeated
readings, derived records and shared calibration dependencies in the same group;
withhold whole observing sessions, and whole oppositions when testing prediction
across apparitions. Report parameter estimates, training residuals and withheld
residuals separately. Corrections estimated from the data count as fitted parameters.
Equivalent physical trajectories expressed in heliocentric and Earth-centered
frames must pass an executable equality test for predicted observables under the
same observer assumptions. Specify tolerance and units before testing.

## Evidence and method

The [published editions and PDFs](sources.md) provide the source readings. A
machine-readable catalog connects each quantity to its bibliographic location,
measurement type, comparison object, original notation and interpretive qualifications.
The [ingestion strategy](ingestion-strategy.md) and [data dictionary](catalog-data-dictionary.md)
describe that representation.

The [Mars data](../resources/catalog/README.md) include readings and historical
calculations from all four observation volumes. [Coverage and limitations](mars-catalog-status.md)
defines their scope. Pafko’s independent entry supplies a comparison set; the full
catalog also includes material outside his selection. [Reconciliation results](pafko-validation-status.md)
and [edition findings](edition-findings.md) document source discrepancies separately
from astronomical interpretation.

Historical models require identified formulations and parameter sources. Comparisons
must distinguish original parameters from refitted ones and equivalent relative
trajectories from different predictions. Modern ephemerides provide a reference for
checking recorded quantities; they cannot supply missing historical readings.

Parallax studies require observer geometry, timing, refraction and instrument effects.
Orbital triangulation constrains relative distances under stated model assumptions;
diurnal parallax uses a terrestrial baseline. These are distinct measurements.

## Recorded observations and alternative corrections

The core evidence is Tycho’s and other astronomers’ recorded observations. Each
analysis will retain those readings and identify the adjustments applied to them.
The same eligible readings will be evaluated using the documented contemporary
tables or procedures and modern calculations. Tycho’s refraction values and modern
refraction predictions form a [dedicated comparison](refraction-tables.md); other
corrections can vary where their meaning and inputs are established.

The [correction comparison design](correction-comparisons.md) distinguishes values
as recorded, source-applied reductions, reconstructed historical corrections and
modern alternatives. Compatible combinations will expose how correction choices
affect the result. Unknown conditions remain explicit assumptions, and already
reduced values will not receive the same correction twice. The
[planetary examples](planetary-parallax-comparisons.md) show how changing one
assumption at a time affects a result. The catalog preserves the evidence
needed for comparisons at the level of individual observing sessions.

## Related Sources

The [historical evidence guide](historical-findings.md) locates passages for
observation comparisons, model reconstruction, corrections and distance studies.
It distinguishes recorded readings, adopted inputs, calculated results and
historical claims. Use the [published editions](sources.md) to follow their context.

The supplementary historical books are ingested within their
[stated edition limits](historical-books-ingestion.md). Longomontanus’s
[*Astronomia Danica*](https://arsastronomica.com/works/longomontanus-astronomia-danica/)
provides comparative geometries and a numerical Mars theory; the other collections
contribute observations, calibration material and calculation methods. Their
publication and reduction dependencies must be established before pooling values.

Modern terrestrial optical records provide additional comparisons. The
[source directory](data-sources.md) gives their coverage, observing policy and
correction dependencies. Registration of an image or a shared epoch alone does
not establish suitability for astrometry or an independent observing event.

## Interactive planetary visualization

A navigable sky-and-orbit explorer will link recorded observations, model
geometry, predictions, and residuals, so that a selected point resolves to the
same records as the analysis export. The [visualization plan](visualization-plan.md)
gives its design references, views and controls, integrity requirements, and
development order. Visualization work follows the data and model dependencies.

## Publication and reproducibility

The historical Mars subset of the [Tychonides catalog](../resources/catalog/README.md) supplies the
observations, source relationships and documented interpretation limits for
subsequent research. Historical model comparisons, correction experiments and
the interactive explorer build on that evidence.

One self-contained SQLite download and a convenient CSV export let readers use
the catalog without assembling processing intermediates or obtaining a
separate source library.

Data releases identify their sources, selection rules, units, interpretations and
limitations. Recorded values, corrections and derived results remain distinguishable.
Scientific claims require suitable uncertainty estimates and observations capable
of distinguishing the stated alternatives. The [catalog design](catalog-design.md)
sets out the representation and publication requirements.

## Further Acquisition

Ingested and planned collections share one [source directory](data-sources.md).
Expansion follows the observing policy, preserves source-specific roles and links
possible duplicate publications without counting them as independent observations.

An [Ars Astronomica](https://arsastronomica.com/) project.
