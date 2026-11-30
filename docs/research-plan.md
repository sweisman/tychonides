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
from records in the logs that bear on a published study. None has been
started. Each will report what the records show and the size of any difference
from the printed statement and from modern values.

### Extensions of published studies

| Study | Statement or record, and its place | What it would measure | Needed first |
| --- | --- | --- | --- |
| [The parallax of Mars in 1587](mars-parallax-1587.md) | Tycho writes in the *Progymnasmata* that he repeatedly observed Mars near opposition to test its distance against the Sun’s. The log computes a parallax for December 26, 1582 from a distance of 721 Earth radii (*Opera Omnia* X, p. 200). | The parallax that the distances of 1582 and 1583 show, by the method of the 1587 study. | Select the sessions and establish their clocks. |
| [Tycho’s solar theory](solar-theory.md) | Longomontanus gives a solar theory of his own in *Astronomia Danica* and reprints Tycho’s semidiameters of the Sun. | His equinoxes, apogee, and eccentricity beside Tycho’s and DE441. | Locate his solar parameters and tables in the catalog. |
| [The Earth’s shadow measured in lunar eclipses](eclipse-shadow.md) | Longomontanus gives the diameter of the shadow observed in Denmark as about 1° 29½′ and says that the air thins it (*Astronomia Danica*, pp. 297–299). | The shadow from the 77 phase times of nineteen eclipses in Tycho’s logs. | Pair beginnings with ends and immersions with emersions, and establish the place of each hour. |
| [The equation of time in Tycho’s eclipses of the Moon](equation-of-time.md) | The middles that Tycho lists stand 4.6 minutes before the modern ones. | The same comparison from the phases timed in the logs, and the tables of Longomontanus, Origanus, and Riccioli beside the modern equation of time. | The pairs of phases above. |
| [Historical refraction tables against modern refraction](refraction-tables.md) | Tycho prints a larger refraction for the Sun than for the stars. The logs derive refractions for Spica (*Opera Omnia* XI, p. 84), for the Sun near the equinox (p. 134), for Jupiter with a statement about the seasons (p. 173), and for Mercury (pp. 204–206), and they set stellar estimates beside solar ones (pp. 222–223). | The refraction that those observations give, beside his two tables and modern refraction. | Resolve the units and the geometry of each table of components. |
| [Mars at the oppositions of 1580 to 1600](mars-oppositions.md) | Longomontanus prints epochs, mean motions, equations, and a table of latitudes for Mars (*Astronomia Danica*, Theorics, Book II). | His theory run from its own epochs, with no anchor, against the dated longitudes and latitudes of Mars in the logs. | Reproduce his worked examples within a stated tolerance. |

### New studies

| Study | Statement or record, and its place | What it would measure | Needed first |
| --- | --- | --- | --- |
| The Moon’s parallax from its meridian altitudes | Tycho’s table of the Moon’s distances runs from 54 52/60 to 58 8/60 Earth radii at new and full Moon (*Progymnasmata*, pp. 119 and 135). | The horizontal parallax of the Moon that his altitudes show, beside his table and the modern value. It is about a degree, so his instruments can measure it directly. | Select the meridian readings among the 1,140 altitudes and 1,838 declinations of the Moon in the logs. |
| The stars on the meridian | Tycho takes the pole altitude of Uraniborg as 55° 54′ 45″ from the stars (*Progymnasmata*, p. 218). | The latitude and the refraction that the stars’ meridian altitudes give, by instrument and year, and whether they share the shift of about 30″ from year to year that the [Sun’s noon altitudes](sun-year.md) show. | Identify the stars and the meridian readings among the altitudes and declinations of the fixed stars. |
| Distances between fixed stars | The logs measure the same pairs of stars with the sextants over many years. On seven nights [Kassel’s distances of Mars](mars-kassel.md) run about 2′ longer than Uraniborg’s. | The scatter and the offset of each instrument against the modern separations, with no clock and no ephemeris. | Identify the separations whose two ends are fixed stars. |
| The zero point of the star catalog | Tycho fixes the right ascensions of his stars through Venus, compared with the Sun by day and with the stars by night, in fifteen selected observations reduced to 1585 (*Progymnasmata*). | The offset of his catalog of 1600 from modern star places, and the part of it that the offset of his Sun on those days accounts for. | Establish the chain of calibration of the fifteen observations. |
| The new star of 1572 | Tycho argues from its distances to the stars of Cassiopeia that it shows no parallax (*Progymnasmata*). | The scatter of those distances through the months, the limit they set on a parallax, and the place they give beside the modern remnant. | Trace the repeated publications of one observation. |
| The comet of 1577 | The log proposes tests of parallax from the comet’s distances to fixed stars at different hours and from comparisons with Hájek and Gemma (*Opera Omnia* XIII). | The parallax that distances taken at different hours of one night show. | Separate the comet’s own motion within a night. |
| Refraction at the horizon in the eclipse of July 7, 1590 | Mästlin reports the eclipsed Moon nearly two degrees high at sunrise and the Sun two degrees high at moonset (*Opera Omnia* XIII, pp. 246–247). | The refraction at the horizon that the report implies, with the mountain horizons it states. | Establish his site and both horizons. |
| The size and distance of Mars | Tycho gives Mars an apparent diameter of about 1⅔′ and a distance of about 1,745 semidiameters, beside older estimates (*Progymnasmata*). | His printed diameters and distances of the planets beside modern ones. | Collect the printed values for the other planets. |
| The Moon’s inequalities in the logs | Tycho restores the lunar hypothesis in the *Progymnasmata* and prints lunar predictions in the logs. | The Moon’s observed places against DE441 by its distance from the Sun, beside his hypothesis. | The hours of the lunar entries, as for the [printed predictions](printed-predictions.md). |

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
