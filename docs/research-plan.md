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

- Reconstruct a dated historical prediction from the author’s geometry, parameters, and tables. Where the observing log preserves both a reading and a reduction, follow the steps between them.
- Measure what a campaign can distinguish. For diurnal parallax, use the observer’s changing position on Earth, the recorded clocks, comparison stars, and instrument settings. For orbital triangulation, identify the assumed orbit and its scale.
- Examine how the result changes with refraction, shared calibration, time conventions, and the choice of historical or modern correction. Keep repeated readings and publications linked to their source observation.
- Connect each public figure or explorer point to the readings and calculations behind it. [Published studies](studies.md) · [Current priorities and missing evidence](status.md#next-up)

## Next research milestones

| Milestone | Deliverable | Completion criterion |
| --- | --- | --- |
| First astronomical subset | Versioned selection with measurement roles, signs, timing, sites, instruments, reference objects and correction states | Each selected value and epoch or interval has traceable evidence; exclusions, dependencies and supported alternatives are listed. |
| Historical calculation reconstruction | Selected printed examples and parameter tables implemented | Examples reproduce within declared tolerances; discrepancies and edition choices are documented. |
| First observation–prediction comparison | Predictions, residual table, plot and run configuration | An independent run reproduces the numbers; plotted points match the export and resolve to source records. |
| Parallax feasibility | [Recovery experiments for Mars and Venus at the recorded epochs](planetary-parallax-recovery.md) | Report zero-signal false positives, recovery bias, uncertainty coverage, detectable range and confounding effects. A useful bound or sensitivity limit completes this milestone; a positive detection is not required. |
| Scientific visualization | Interactive views of the accepted calculations | A selected point resolves to the same observation, interpretation, prediction and residual as the analysis export. |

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

<a id="related-sources"></a>The [historical evidence guide](historical-findings.md) locates the original passages. The [source inventory](data-sources.md) describes scope and dependencies. A modern ephemeris supplies a comparison at an identified epoch. Missing historical readings stay open.

## Recorded observations and alternative corrections

Identify each adjustment, its source, and whether the observer already applied it. Compare historical and modern alternatives on the same eligible readings and state any assumptions about the atmosphere, clock, or instrument. [Correction comparison protocol](correction-comparisons.md)

## Ingestion program

<a id="further-acquisition"></a>The [acquisition queue](data-sources.md#planned-ingestions) gives the historical works and modern observing programs under consideration and the evidence each requires. Each release identifies editions or datasets, selection rules, units, provenance, unresolved readings, and eligibility for analysis. [Ingestion strategy](ingestion-strategy.md)

## Publication and reproducibility

Results include the source selection, calculation, units, uncertainty, and limitations. The release supplies SQLite and CSV downloads. [Catalog](../resources/catalog/) · [Release verification](data-workflow.md#what-verification-checks)

<a id="interactive-planetary-visualization"></a>The [explorer guide](explorer-guide.md) covers the published views. The [visualization plan](visualization-plan.md) gives the criteria for adding another.
