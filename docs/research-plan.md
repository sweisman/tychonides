# Research program

Tychonides investigates celestial motion through Tycho Brahe’s observations and the
astronomical theories used to interpret them. Mars provides a common thread through
orbital geometry, historical model comparison, observational accuracy and distance.

Each study starts with a question Tycho or another astronomer asked, or a claim
they made, and examines what their recorded observations can resolve. A modern
heliocentric calculation may provide a comparison for the same observable.
The text, tables, and figures report differences in stated units, with the
assumptions and uncertainty, without passing judgment on the author or model.

<a id="research-strands"></a>

## Research objectives

| Strand | Research purpose |
| --- | --- |
| Observation catalog | Source-linked measurements and calculations from [Tycho’s four logs](data-sources.md#full-log-coverage), seven supplementary historical books, and modern optical collections. |
| Mars apparent motion and geometry | [The 1595 retrograde passage](mars-apparent-motion.md) compares 21 reductions on 16 dates with four model geometries and a modern ephemeris, including station dates, retrograde span, and model-relative distances. [The oppositions of 1580 to 1600](mars-oppositions.md) repeat the comparison under the same rules. |
| Historical model comparison | The 1595 study includes a geometry comparison at a common opposition longitude. [Every table and ephemeris prediction printed in the logs](printed-predictions.md) is compared with the log and a modern ephemeris. [Ursus’s construction](ursus.md) examines which quantities his text and instrument supply for a dated prediction. |
| Interactive visualization | The [Mars explorer](mars-explorer.html) follows the 1595 sky path and compares recorded longitudes and predictions across ten oppositions. Its [orbital geometry view](mars-explorer.html?view=sky&geometry=native) shows the Earth-to-Mars sight line for four constructions. The [Venus explorer](venus-explorer.html) includes Tycho’s seven complete March 1590 pairs and the four reconstructed from the daily log. |
| Kepler and opposition tables | [Three stellar reductions and ten oppositions](mars-opposition-reductions.md) trace measured star distances, the log’s mean Sun, and the true Sun in Longomontanus’s table. |
| Mars, Jupiter, and Saturn parallax | [Historically recorded and modern corrections](planetary-parallax-comparisons.md), with diurnal-parallax sensitivity and orbital triangulation as separate research questions. |
| Mercury and Venus parallax | [Historical reductions and the 1590 Venus experiment](mercury-venus-parallax.md), with historical and modern distance and refraction assumptions. The [eleven-afternoon recovery test](venus-parallax-recovery-1590.md) examines the effects of instrument choice and alignment. |
| Venus observing and reduction studies | [March 1590 nightly readings and recap](venus-nightly-1590.md), [February 1595 distance and parallax triangles](venus-triangles-1595.md), and [December 1610 sextant observations and solar perigee](venus-copenhagen-1610.md). |
| Venus campaigns and independent checks | Trace [four additional March crossings](venus-four-nights-1590.md) and [the stellar calibrations](venus-stellar-calibration-1590.md), test [Tycho’s dawn refraction argument](venus-jupiter-dawn-1590.md), recover the [1595 morning station](venus-station-1595.md) and [western elongation](venus-elongation-1595.md), and solve [Longomontanus’s two-star position](venus-two-stars-1610.md). |
| Accuracy and refraction | [The printed refraction tables](refraction-tables.md) of Tycho, Longomontanus, and Riccioli are compared at their stated altitudes. The [1589 solstice study](refraction-solstice.md) repeats Tycho’s procedure on the log and compares Riccioli’s and Cassini’s reductions. [Planetary correction comparisons](planetary-parallax-comparisons.md) vary distance and refraction independently. Extend to calibrated observing sessions and quantify instrument, timing, and atmospheric effects. |
| Stellar aberration | [Meridian observations on different dates](stellar-aberration.md) test how much of the annual shift can be distinguished from a seasonal change in calibration when the star and instrument are held fixed. |
| Other planets and records | Planetary, lunar, cometary and stellar observations within the same source-based approach. |

The [status page](status.md) records where each objective and milestone stands and lists the [proposed next studies and catalog work](status.md#next-up).

## Next research milestones

| Milestone | Deliverable | Completion criterion |
| --- | --- | --- |
| First astronomical subset | Versioned selection with measurement roles, signs, timing, sites, instruments, reference objects and correction states | Each selected value and epoch or interval has traceable evidence; exclusions, dependencies and supported alternatives are listed. |
| Historical calculation reconstruction | Selected printed examples and parameter tables implemented | Examples reproduce within declared tolerances; discrepancies and edition choices are documented. |
| First observation–prediction comparison | Predictions, residual table, plot and run configuration | An independent run reproduces the numbers; plotted points match the export and resolve to source records. |
| Parallax feasibility | [Recovery experiments for Mars and Venus at the recorded epochs](planetary-parallax-recovery.md) | Report zero-signal false positives, recovery bias, uncertainty coverage, detectable range and confounding effects. A useful bound or sensitivity limit completes this milestone; a positive detection is not required. |
| Scientific visualization | Interactive views of the accepted calculations | A selected point resolves to the same observation, interpretation, prediction and residual as the analysis export. |

The original 1595 study compares the reduced longitudes by date. The
[measurement study](mars-1595-measurements.md) follows the 21 entries back
to the distances and clocks given in the logs. The
[eclipse contact study](eclipse-contact-times.md) uses the timings in Tycho’s
logs and Riccioli’s table to put the effect of solar parallax in seconds.

For Mars, the [opposition reconstructions](mars-opposition-reductions.md) and
[six parallax reductions](mars-parallax-worksheets.md) follow the calculations
at their stated epochs. The [withheld-opposition study](mars-withheld.md) refits
two epoch parameters from the other campaigns, then predicts the longitudes
in the campaign held out.
The [recovery experiments](planetary-parallax-recovery.md) quantify which shifts
the observing times could resolve under declared error assumptions.

The first four studies that required additional typing now have their own
analyses. The [comet of 1577](comet-1577.md) uses timed distances from stars.
[Mästlin’s eclipse](maestlin-eclipse.md) retains the two altitudes reported
in words. [The Moon’s variation](lunar-inequalities.md) uses a worked
longitude and a series of ten timed places. The [remaining refraction
derivations](refraction-logs.md#jupiter-mercury-and-the-northern-stars) use
the components printed for Jupiter, Mercury, and northern stars. Each study
records the readings or assumptions that still limit the comparison. The [lunar predictions](lunar-predictions.md) extend the ten-date table to the full selection, and the [1600 Mars study](mars-1600.md) identifies the dates and hours of the tenth opposition.

<a id="planned-studies"></a>

## Studies from the research program

The following nine studies and nine extensions began as questions drawn from
the observing logs, the *Progymnasmata*, and the *Astronomia Danica*. The
original planning counts came from queries of catalog 1.4.6. The comparisons
below use the passages, instruments, and time conventions identified for
each study. Their linked records include the remaining ambiguities.

### New studies

| Historical question | Records and comparison |
| --- | --- |
| [What path did the comets follow in 1580, 1585, and 1590?](later-comets.md) | 92 complete places in the summary tables, including the constructed daily path of 1585 and the places at observed hours. The later orbits drew on observations from the same apparitions. |
| [What parallaxes did Longomontanus find in 1607 and 1618?](longomontanus-comets.md) | Two different constructions, 59 tabular places, and the observation histories of the orbit solutions. Halley’s 1607 return contributed to the orbit used for that comparison. |
| [Where do his four planetary theories place the planets?](longomontanus-planets.md) | Run Saturn, Jupiter, Venus, and Mercury from the epochs and parameters of the book. Compare 347 longitudes and 57 latitudes with the logs and retain the four Sun–Venus distances of 1610. |
| [How did Tycho obtain 51″ of annual precession?](precession.md) | Compare the intervals and places of Spica and Regulus with the rate from the year lengths and a modern precession calculation. The printed witness locates the argument in chapter II, pp. 253–254. |
| [How were azimuth circles and clocks checked?](azimuth-clocks.md) | Derive clock corrections and circle offsets for sessions with independent checks. Compare 925 solar and Venus altitude–azimuth pairs on 102 dates, retaining alternative crossings where the log leaves the sense of azimuth uncertain. |
| [How large did the lunar disk appear?](lunar-diameter.md) | Separate the three direct measurements, five horn-declination differences and one adopted diameter in the logs. Compare the observations with the disk at their stated times. |
| [How did Longomontanus change Tycho’s star catalog?](longomontanus-stars.md) | Trace all 778 entries, including the added star in Cygnus, and compare the paired longitudes, modern sky directions and magnitude classes. |
| [What do the ecliptic coordinate tables give?](ecliptic-coordinate-tables.md) | Recompute the declinations and the right and oblique ascensions at their printed arguments, with separate results for each table and explicit readings for disputed cells. |
| [How do the meridians and latitudes of 184 places compare?](geographical-places.md) | Test every printed longitude-to-time conversion. Compare 161 identified places by region, preserve a conditional site for Babylon, and retain 22 unresolved names. |

### Extensions of published studies

| Historical question | Additional evidence and calculation |
| --- | --- |
| [How did Origanus and Riccioli convert mean time to apparent time?](equation-of-time.md#origanus-and-riccioli) | Reconstruct the Prutenic and Tychonic tables and Riccioli’s two-part calculation. Preserve the magnitudes of 40 entries where the operation is uncertain. |
| [How did Longomontanus obtain the annual orb and the latitude of Mars?](longomontanus-mars.md#the-four-observations-behind-the-annual-orb) | Recover the four radii from the observations on p. 345. Compare the latitude canon with the triangles, the worked example, and 139 log latitudes. |
| [What parallax can be recovered from clocked lunar altitudes and declinations?](moon-parallax.md#altitudes-on-the-clock-and-the-armillary-declinations) | Compare heights by limb and instrument, examine the armillary edge midpoints, and vary the night’s clock correction using independent crossings or the observers’ checks. |
| [What did the instruments record at the meridian?](meridian-stars.md) | Trace abbreviated names and instrument columns through the logs. Compare altitudes and armillary declinations with the same stars at their dates. |
| [What angles were measured between the fixed stars?](star-distances.md) | Examine the 126 readings of the 1589 campaign, the repeated sextant tests and Riccioli’s printed tables. Retain drawing labels where a modern identity is uncertain. |
| [How did Tycho carry right ascension from the Sun to his stars?](zero-point.md) | Trace 27 individual results through fifteen investigations, compare the daytime and nighttime Venus observations, and identify the stars in the equatorial table and ecliptic catalog. |
| [What place and parallax did observers find for the new star of 1572?](new-star.md#kassel-and-the-other-observers) | Use the 23 Kassel altitudes and the printed pole altitude. Compare the Cassiopeia measurements, the two historical sets of star places, and six further observers’ solutions. |
| [How did the astronomers obtain sizes and distances?](body-sizes.md#ricciolis-comparisons-and-longomontanuss-two-triangles) | Follow the operands of Tycho’s construction and compare the authorities and configurations in Riccioli’s tables with the Sun and Moon triangles in Longomontanus. |
| [What did the January alignment and the two Gemini stars tell the observers about Mars?](mars-parallax-1583.md#two-more-stars-and-the-january-alignment) | Identify the northern knee and southern shoulder from stellar evidence, repeat the six-star fit, and calculate the January 17 alignment with and without refraction. |

The [status page](status.md#next-up) gives the wider project priorities.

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

The [Mars explorer](mars-explorer.html) links the 1595 sky path to its reference
stars, worksheets, and readings. Its campaign comparison covers ten oppositions
from 1580 to 1600, including the predictions for each withheld opposition.
The [orbital view](mars-explorer.html?view=sky&geometry=native) links four constructions
to the selected 1595 epoch. The [diurnal parallax view](mars-explorer.html?view=parallax)
shows the dated star distances and the historical worksheet intervals. The [visualization plan](visualization-plan.md)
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
