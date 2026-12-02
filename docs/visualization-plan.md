# Interactive planetary visualization

The [Mars explorer](mars-explorer.html) opens the 1595 sky. Step through 16 dates
to see the paired ecliptic positions and their reference stars. The close view
enlarges Mars’s path. The wider field places the stars using Hipparcos proper
motions, precession and annual aberration at the October opposition. Its dashed
lines identify linked series. The measurement study gives the angles at the
individual clocks and sites. Four reductions have longitude alone. The sky overlays
are a daily sample of the anchored Keplerian model and the cached DE441 positions
at the study epochs. The historical reconstructions supply longitude only.

The [four orbital constructions](mars-explorer.html?view=sky&geometry=native) show the Earth-to-Mars sight line at the selected reduction’s epoch. Step through nights or play the sequence. The native view preserves each construction’s origin. The Earth-centered view translates all three bodies together at each epoch. Both views use the same scale and the same 1595 opposition anchor.

The [opposition comparison](mars-explorer.html?view=oppositions) covers the ten
campaigns from 1580 through 1600. Switch between longitude and signed differences
for the four anchored reconstructions, DE441 or the tables printed in the log.
Model longitudes in this view combine the exact recorded longitude with the
published, rounded difference. The 1600 comparison uses the reviewed calendars,
shows the endpoint samples of the observing windows, and links repeated entries.
[Ten-opposition study](mars-oppositions.md) · [1600 observing nights](mars-1600.md)

The [withheld comparison](mars-explorer.html?view=oppositions&model=withheld&quantity=difference) plots the 65 timed reductions from the published fits. Withhold one campaign and compare the printed starting angles, the two angles estimated from the other nine campaigns, and DE441 at the same epochs. Longomontanus’s fixed geometry draws on historical oppositions, including years represented here. [Fit and selection](mars-withheld.md)

The [diurnal parallax view](mars-explorer.html?view=parallax) covers 166 timed star distances on 11 nights, including the January 16–17 alignment. Each star’s zero is its airless geocentric separation from Mars at the night’s first reading. Check motion to bring readings back to that epoch. Check refraction to subtract the modeled change in separation caused by the bending of both sight lines at the recorded hour. Choose Tycho’s fixed-star table or Bennett’s formula at 10 °C and 1010 hPa or −10 °C and 1030 hPa. The actual weather is unknown. Overlay the original readings to see how far each correction moves the distance and its sky arc. [November 25 with Tycho’s table](mars-explorer.html?view=parallax&night=1582-11-25&hip=25428&air=tycho) · [Refraction tables and formulas](refraction-tables.md)

The remaining separation can include diurnal parallax, clock and instrument errors, and differences between the assumed and actual refraction. The December 26–27 and January 17–18 worksheet panels show their printed positions and the motion inferred from multi-day rates in the log. The refraction choices apply to individual timed star distances. [1582–83 readings](mars-parallax-1583.md) · [1587 readings](mars-parallax-1587.md) · [Six worksheet epochs](mars-parallax-worksheets.md)

In the downloaded rows, `observed_exact_arcsec` preserves the recorded distance and `corrected_arcsec` removes Mars’s motion alone. The selected settings give `selected_separation_arcsec` for the angular distance and `selected_offset_arcsec` for its value on the time plot. The signed `applied_refraction_arcsec` is modeled separation in air minus airless separation.

The [same-star session comparison](mars-explorer.html?view=sessions) opens with the nine evening and four dawn distances to Elnath on November 25, 1582. It subtracts the earlier session mean from the later mean for the same star. The bars show the measured change, Mars’s motion, the selected differential refraction, the remainder, and the projected change expected at the historical and DE441 distances. Each reading has equal weight within its session. The expected shifts use the selected atmosphere at each reading’s own hour. The default uses both corrections and Bennett standard air.

The 36 comparisons include the 28 consecutive-session pairs in the original two studies, three pairs from the additional Gemini stars, and five first-to-last comparisons spanning an intervening session. Intervals sharing a session reuse its observations. Open either session to inspect the readings and printed pages. The CSV identifies every contributing catalog record. [1582–83 pair table](figures/mars-parallax-1583-pairs.csv) · [1587 pair table](figures/mars-parallax-1587-pairs.csv)

Select **Compare altitude-adjusted clocks** to see the printed and adjusted mean times and their corresponding shifts. The 1582–83 study fits a nightly line through the median clock offsets of altitude runs, or a constant when there is one run. Runs are shared evidence for that night’s sessions. The 1587 study gives offsets by observing session. Timing evidence suffices for both ends of 34 intervals. Each correction is added to the printed hour. The calculation preserves session membership and uses the selected refraction model at each new epoch. Refraction during the altitude-based clock calibration assumes standard air. [Elnath with both clocks](mars-explorer.html?view=sessions&night=1582-11-25&clock=altitudes) · [1582–83 altitude checks](figures/mars-parallax-1583-clocks.csv) · [1587 altitude checks](figures/mars-parallax-1587-clocks.csv)

For 1582–83 the calculation uses the study’s hourly DE441 positions. For 1587 it uses 36 additional geocentric Mars positions at the supported adjusted epochs. The explorer rebuilds offline. Regenerate those 36 reference positions with `python examples/mars_parallax_ephemeris.py --clock-adjusted`. [Adjusted-epoch reference positions](../examples/mars-parallax-clock-ephemeris.csv)

The [worksheet comparison](mars-explorer.html?view=worksheets) shows the printed and reconstructed components beside the remainder inferred from each historical motion rate and the airless predictions on the same axis. The [Regulus calculation](mars-explorer.html?view=worksheets&id=jan_heart_night) carries the 19:30 worksheet and 19:45 observing clocks separately. [Methods and numerical comparison](mars-parallax-worksheets.md#comparing-the-same-displacement-at-two-distances)

The [overview of all 36 intervals](mars-explorer.html?view=intervals) orders them by the magnitude of either prediction or by observing date. Selecting an interval identifies the other intervals that use any of the same readings. Fifteen intervals overlap another interval this way. Each row reports the sample standard deviation of the individually corrected readings in its earlier and later sessions. A single reading supplies no estimate of scatter, and repeated readings may share a common error. For Elnath on November 25 the two standard deviations are 13.4″ and 6.7″ with the printed clock, motion removed, and Bennett standard air. [Elnath interval](mars-explorer.html?view=intervals&id=1582-11-25_25428_first_second)

The explorer also plots
worksheet declinations, reduced longitudes, and differences between timed star distances
and modern apparent separations. A selected point leads to the source record, printed
page, and related calculations. Dates and filters can be shared in the address bar.
Each view downloads as a plot and as a table. The following plan covers broader views.

The explorer uses the [measurement study’s records](mars-1595-measurements.md),
the [published longitude comparisons](figures/mars-1595-results.csv), the opposition studies, and source
page links and clocks from the SQLite release. To regenerate the browser data,
run `python examples/mars_explorer.py --catalog downloads/tychonides.sqlite`.

Use [the Tychosium](https://ts.tychos.space/) as an interaction reference for a navigable astronomical simulation. Tychonides will connect that style of exploration to its own independently specified models and validated observations. Implementation technology and detailed screen design remain open.

## Venus in March 1590

The [Venus explorer](venus-explorer.html) follows eleven meridian-to-evening pairs in March 1590. Seven use Tycho’s recap. On March 27–30 the daily logs supply the meridian readings. Compare the steel and revolving quadrants individually, their mean, or the mural meridian height with the portable evening mean. Each choice can be traced to the readings and the clocks used. The motion and refraction controls apply to the selected pair, and the plotted comparison can be exported. March 4 also has the log’s local motion rate and a near-elongation distance estimate. Rebuild the data with `python examples/venus_explorer.py --catalog downloads/tychonides.sqlite`. [Four daily reductions](venus-four-nights-1590.md) · [Eleven-afternoon recovery test](venus-parallax-recovery-1590.md)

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

## Parallax and scale

The [observer geometry view](mars-explorer.html?view=diurnal) opens on the 13 Elnath distances on November 25, 1582. For each star and night the first reading anchors a chord between Uraniborg’s two positions on a spherical Earth. The details give the full chord and its component perpendicular to the selected airless Mars sight line, in Earth radii. Stepping between readings changes both diagrams. The altitude-adjusted clock is available for 154 of the 166 readings.

The upper sky ruler gives the modeled angular distance from the star to the zero-parallax Mars direction. Below it, both arrows share one arcsecond scale. Their horizontal components point along the measured separation, positive away from the star. Each Mars direction is computed from the same geocentric ephemeris, once at the distance implied by the campaign’s historical horizontal parallax and once at the DE441 distance. With refraction enabled, the same atmosphere bends both trial directions and the star at Uraniborg. The details and CSV give the exact spherical change in separation and how it changes since the first reading. The published session means use the study’s linear response to a 100″ trial parallax. [Campaign assumptions](mars-parallax-1583.md) · [1587 geometry](mars-explorer.html?view=diurnal&night=1587-02-23)

## Research integrity and reproducibility

Observed points, model predictions, historical reductions, fitted results, and illustrative geometry need distinct visual treatment and labels. Keep unresolved measurements visible through review filters; do not interpolate across gaps as though measurements existed. Exclude calibration stars from a Mars selection while retaining them in catalog inspection.

Equivalent relative trajectories expressed in different frames must produce equivalent apparent directions under equivalent observer assumptions. A camera change must not be presented as observational discrimination between cosmologies. Ptolemaic or other historical formulations need their own documented geometry; changing the origin of a modern trajectory is insufficient.

Provide shareable view settings and downloadable plots and plotted data with model parameters, data versions, filters, and time conventions. The viewer will connect the numerical catalog to public book and PDF citations, with shareable data and calculations.

## Visualization development

1. **Catalog explorer:** inspect the reviewed dataset and its completeness, provenance, and selection filters. Begin with declination versus recorded date; add a full sky path only when coordinate and clock normalization support it.
2. **Planetary geometry:** add animated orbital and observer views, with explicitly labeled illustrative geometry where observational inputs remain insufficient.
3. **Model comparison:** connect the independently tested prediction engines, synchronized observations, residual plots, and original-parameter versus refit controls.
4. **Parallax and broader records:** add the validated observer geometry and sensitivity results, then extend the shared interface to other planets and records.

Acceptance requires reproducible views, clear units and scale, traceable observations, visible review limitations, and agreement between plotted values and exported numerical results. Visualization work follows the data and model dependencies.
