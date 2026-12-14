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

[Findings and open questions](research-opportunities.md) · [Current priorities](status.md#next-up) · [How to review a new source or result](research-review.md)

| Scientific objective | What would establish it? |
| --- | --- |
| Test a published comparison on a wider sample | Reproduce the printed examples first. Choose further cases without seeing the differences, record shared inputs and report the result separately for each selection. |
| Explain the path from instrument to table | Link settings, readings and intermediate quantities. Show how much the result depends on sign, rounding, clock, instrument or correction. Preserve unsupported steps explicitly. |
| Compare the same event across observers or books | Establish who observed it, the epoch and the observable. Identify copies and common reductions before counting independent constraints. |
| Measure what a campaign could resolve | Quantify false positives, bias, uncertainty coverage and sensitivity to competing explanations, following the [Mars and Venus experiments](planetary-parallax-recovery.md). A useful upper bound can complete the investigation. |
| Let readers inspect the calculation | A selected figure point must resolve to the same observation, interpretation and numerical result as the analysis export. [Visualization criteria](visualization-plan.md) |

### Annual stellar aberration in 1859

Can Greenwich and Paris each recover the constant of annual aberration from
[their 1859 observations](data-sources.md#greenwich-and-paris-stellar-observations-for-1859)?
Matching the observing year lets us compare shared stars in similar seasons
without confusing differences between sites with changes from year to year.
[Why 1859 and how the observations relate to Main’s study](historical-findings.md#stellar-observations-and-annual-aberration)

1. Trace each instrument’s readings through the published reductions. Check whether annual aberration entered directly or through clock corrections or reference-star positions. Identify shared inputs before treating the two sites as independent.
2. Match stars by identity and map seasonal coverage at each site. Use each observation’s actual time and measured coordinate. Keep the Greenwich γ Draconis series separate if Paris lacks comparable readings.
3. Where coverage and calibration permit, fit the seasonal displacement separately for each instrument. Compare estimates of the aberration constant in arcseconds, their uncertainties and their sensitivity to refraction and instrument offsets. Report where the readings cannot separate these effects.

Subtracting the same star’s position at one site from its simultaneous
position at the other cancels the common annual displacement when both
positions use the same reference frame. Use those differences to check
calibration and the changes across seasons at each site to measure aberration.

<a id="planned-studies"></a>

## Studies from the research program

<a id="new-studies"></a>

### Studies across the corpus

The [43 questions](research-opportunities.md) distinguish direct comparisons, model trials and cases limited by missing evidence. They include [clock forecasts](instrument-runs.md), [a withheld year of Jupiter positions](jupiter-orb.md), [eclipse visibility](eclipse-return.md), [lunar markings](lunar-withdrawal.md), [the stellar catalogs](stellar-crosswalk.md) and [repeated meridian positions](modern-followup.md).

The [study directory](studies.md) collects completed investigations by question, including [the later comets](later-comets.md), [the planetary theories](longomontanus-planets.md) and [the 778 stars](longomontanus-stars.md). The [visual directory](visualizations.md) links to the figures and their evidence.

### Extensions of published studies

Results from additional sources or methods appear alongside the original question. Examples include [the Kassel observations of the new star](new-star.md#kassel-and-the-other-observers) and [the extra stars and alignment in 1583](mars-parallax-1583.md#two-more-stars-and-the-january-alignment). The [research agenda](research-opportunities.md) links each result to the evidence needed for a further test.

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

<a id="interactive-planetary-visualization"></a>The [explorer guide](explorer-guide.md) and [observation atlas](atlas-guide.md) cover the published views. The [visualization plan](visualization-plan.md) gives the criteria for adding another.
