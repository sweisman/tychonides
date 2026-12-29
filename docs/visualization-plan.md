# Visualization plan

<a id="interactive-planetary-visualization"></a>

[Browse published figures and explorers](visualizations.md) · [Findings and remaining evidence](research-opportunities.md)

## Figures and explorers for published studies

The [observation atlas](atlas-guide.md) connects 18 views to the studies and their numerical tables. The [visual directory](visualizations.md) also covers static comparisons and the separate Mars, Venus, lunar and stellar explorers.

| Reader’s task | Examples to reuse |
| --- | --- |
| Follow one measurement into a reduction | [Mars at opposition](atlas.html#opposition), [Venus on the rings](atlas.html#rings) and [two stars in Copenhagen](atlas.html#sextant) |
| Distinguish reported observations from constructed positions | [Three comet tracks](atlas.html#tracks), [intrinsic motion](atlas.html#motion) and [Saturn’s handles](atlas.html#saturn) |
| Change an assumption in a calculation | [The wheel of Ursus](atlas.html#wheel), [parallax triangles](atlas.html#triangles), [the atmosphere](atlas.html#air) and [ten Mars angles under seven atmospheric rules](figures/refraction-checks.html) |
| Check which dates enter a comparison | [Four planets](atlas.html#planets), [Venus near a station](atlas.html#station) and [two lunar ephemerides](atlas.html#moon) |
| Inspect a division, a definition or an interval | [Daily lunar motion](atlas.html#rates), [the lunar disk](atlas.html#disk) and [two horizons](atlas.html#horizon) |
| Check the effect of a local reference | [Riccioli’s 1,470 entries](figures/crosswalk-catalogs.html) and [the lunar markings on 38 dates](figures/withdrawal-curves.html) |
| Follow changes of place or method | [Eclipse visibility by year](eclipse-return.md) and [positions between observatories](modern-followup.md) |
| Compare sources without losing unmatched entries | [Catalog changes](atlas.html#catalog), [star pairs](atlas.html#network) and [coordinate and place tables](atlas.html#tables) |

## Choosing a format

Use a static figure for a fixed comparison. Add controls when selecting a source, correction or date changes the question the reader can answer. Animate only a documented sequence or geometrical motion. Include pause, stepping, reduced-motion behavior and a numerical or text alternative.

The [Bologna figure](san-petronio.md#the-other-bologna-noons) separates a change of source reading from a change of calculation. Reuse that arrangement when comparing the same dates under different assumptions.

Reuse the explorers’ record selection, shareable settings, source links and exports where applicable. A plot needs units, sign convention, time scale, accessible labels and a link back to the study. Test a selected value against its export and include a missing or ambiguous case. Avoid implying independent observations by plotting repeated reports as separate events.

## Planetary explorers

The [explorer guide](explorer-guide.md) describes the published views, their controls, assumptions, and exports. The design references and criteria below guide further work.

<a id="venus-in-march-1590"></a>[Venus in March 1590](explorer-guide.md#venus-in-march-1590) · <a id="parallax-and-scale"></a>[Mars observer geometry and scale](explorer-guide.md#parallax-and-scale)

## Visualization references

| Reference | Ideas to carry into Tychonides |
| --- | --- |
| [Pafko's Mars data visualization](https://www.pafko.com/tycho/observe.html) | Declination against time, with recorded observations and a calculated curve visually separated. Make this interactive with point selection, observation filters, residuals, and citations. |
| [Pafko's Mars motion visualizations](https://www.pafko.com/tycho/mars.html) | Celestial-sphere motion, observer sky views, and retrograde sequences. Link the sky view to the same date and selected reading as the time-series plot. |
| [Pafko's model illustrations](https://www.pafko.com/tycho/models.html) | Explain the geometry of different models alongside the observations and their predictions. |
| [The Tychosium](https://ts.tychos.space/) | Navigable simulation, camera exploration, and animated planetary geometry. |

Credit these as design references. Produce project-specific views from documented calculations and reviewed data; any reuse of their media or code requires suitable permission or licensing. A reader should be able to move from a recorded declination to its sky position, model geometry, and residual without losing the observation's identity.

## Views and controls

- A date control, play/pause, time-step and speed controls, and direct selection of an observing session or opposition.
- An orbital view with selectable viewing frame, observer, camera position, trails, and sight lines. Separate changes of reference frame from changes to the astronomical model.
- An observer's sky view showing apparent planetary paths and retrograde loops. Show comparison stars when their identities, positions, and epochs are established.
- Model selection for the specified Ptolemaic, Copernican, Tychonic, and modern variants. Display the formulation, parameter source, fit status, and dataset version with each prediction.
- Observation overlays with uncertainty where supported. Selecting a point opens its printed-page citation, review status, original-versus-derived role, and associated residual.
- Linked residual plots so readers can inspect where a model departs from the observations and distinguish repeated readings from independent observing sessions.

## Research integrity and reproducibility

Observed points, model predictions, historical reductions, fitted results, and illustrative geometry need distinct visual treatment and labels. Keep unresolved measurements visible through review filters; do not interpolate across gaps as though measurements existed. Exclude calibration stars from a Mars selection while retaining them in catalog inspection.

Equivalent relative trajectories expressed in different frames must produce equivalent apparent directions under equivalent observer assumptions. A camera change must not be presented as observational discrimination between cosmologies. Ptolemaic or other historical formulations need their own documented geometry; changing the origin of a modern trajectory is insufficient.

Provide shareable view settings and downloadable plots and plotted data with model parameters, data versions, filters, and time conventions. Connect the numerical catalog to public book and PDF citations, with shareable data and calculations.

## Visualization development

The [catalog search](../resources/catalog/search.html) provides stable links to readings. The Mars explorer already connects [Tycho’s parallax worksheets](mars-parallax-worksheets.md) to individual nights, and its opposition view separates original and refitted predictions. The [Venus explorer](venus-explorer.html) lets a reader change the instrument used for the same afternoon.

For a new campaign, first establish the recorded date and observable. Add a sky position only where the epoch and coordinate evidence permit it. Carry the same source identifier, active correction choices and confidence limits through every view.

Acceptance requires reproducible views, clear units and scale, traceable observations, visible review limitations, and agreement between plotted values and exported numerical results. Visualization work follows the data and model dependencies.
