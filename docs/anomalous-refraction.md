# Can a daily change in the air imitate annual stellar motion?

James Bradley found that stars passing almost overhead changed their apparent positions through the year. [His two best documented stars](bradley-refraction.md#two-stars-through-a-year) also admit a surprisingly good fit if the instrument’s zero moves by 18.5 arcseconds each way over the course of **one day**. Could air blowing across the line of sight, or unequal heating of a telescope, do this?

Imagine a telescope that makes a star look a little farther east at midnight and a little farther west at noon. The star appears to cross the north–south line late at midnight and early at noon. Each night the same star crosses about four minutes earlier. After six months it samples the opposite error. **Even a perfectly repeatable daily error can look like an annual motion.**

We tried that explanation on the [1859 Greenwich and Paris observations](annual-air.md). On both passage clocks a daily shift comes close to the annual prediction. On the height circles it needs to change with the direction of the telescope. The records let us predict how big a local effect would have to be and when to look for it. Its physical source remains a separate question.

## Which predictions work on other dates?

Take the gap between two stars in one register and see how much that gap changes on another date. A fixed misalignment disappears, as does a displacement shared by both stars on a date. A shift that varies **between the passages** survives. The four registers are fitted separately.

Every column below includes the same slow drift and seasonal adjustments as the [seasonal comparison](annual-air.md#ask-a-clock-as-well-as-a-circle). The next columns add one of three predictions.

- **Annual** uses the direction of each star and one freely fitted scale for the yearly pattern.
- **Daily** allows an apparent shift whose strength and hour of maximum are free. They stay the same all year for all stars in that register.
- **Daily with height** allows both the strength and the peak hour to change with pointing. The change follows a simple rule given below.

Train on dates in the last part of each month and predict dates in days 1–15. Then reverse the test. Each cell gives the two median absolute prediction errors in arcseconds, in that order. A clock second counts as 15″ of clock angle. Smaller errors mean closer predictions.

| Register | Comparisons tested | Seasonal controls | Annual | Daily | Daily with height |
| --- | ---: | ---: | ---: | ---: | ---: |
| Greenwich clock | 399 / 361 | 2.119 / 1.616 | 1.350 / 1.217 | 1.397 / 1.183 | 1.435 / 1.244 |
| Paris clock | 7,426 / 4,781 | 3.133 / 2.870 | 2.103 / 2.029 | 2.117 / 2.060 | 2.144 / 2.058 |
| Greenwich circle | 121 / 90 | 4.275 / 1.938 | 1.828 / 1.098 | 4.369 / 1.847 | 1.793 / 1.217 |
| Paris circle | 662 / 275 | 1.947 / 1.201 | 1.072 / 0.968 | 1.876 / 1.200 | 1.250 / 1.003 |

On the clocks the daily and annual errors differ by less than 0.05″ in all four tests. On the circles the simple daily rule misses much of the pattern. Giving it four coefficients for the change with pointing brings it much closer. The single annual scale gives the smaller error in three of those four comparisons.

A more specific explanation gives a different result. Suppose that a horizontally extensive layer of air has the same east–west temperature gradient throughout its depth. A lower star sends its light through more of the layer. Including that extra path gives **1.587″ / 1.453″** on the Greenwich clock and **2.512″ / 2.349″** in Paris, worse in all four tests than the constant angular shift. The stationary layer geometry makes a testable difference.

These digits make the comparisons reproducible. Stars, observations and calibrations recur across comparisons. There are [unresolved large readings](annual-motion-1859.md#the-first-fit-and-why-it-needed-a-second-test), particularly on the Paris circle. Its first-half root mean square error exceeds 5,900″ in every fit here. The medians describe a typical error and cannot establish the significance of a small difference.

## When should a local effect peak?

The daily fit to **all** passage dates, with no annual sky term, calls for these apparent motions relative to the mean. Hours refer to the approximate local solar day at each observatory.

| Clock | Greatest eastward shift, later passage | Greatest westward shift, earlier passage |
| --- | ---: | ---: |
| Greenwich | +20.33″ near 23:29 | −20.33″ near 11:29 |
| Paris | +18.32″ near 23:48 | −18.32″ near 11:48 |

These are fitted angles on the sky. The predicted delay for an equatorial star at the Greenwich maximum is 20.33 ÷ 15, about **1.36 seconds**. The two training subsets put the Greenwich peak between about 23:30 and 23:56 and the Paris peak between 23:44 and 23:49. These ranges show sensitivity to the dates used. The calculation uses an approximate Sun and has no minute-level accuracy.

The circles give a second target. The daily fit with height dependence calls for a north–south half-swing of **13.15″ at Greenwich and 13.41″ at Paris** overhead. Point 45° south of overhead and it falls to **3.04″ and 1.70″**. A daily change in ordinary refraction could contribute the part proportional to the tangent of the angle from overhead. That part vanishes directly overhead, leaving the larger shift to explain.

## Why the two clock predictions agree so closely

There is a geometrical reason for the midnight peak. Let *α* and *δ* be the star’s right ascension and declination. At upper passage the solar hour angle *H* is *α* minus the Sun’s right ascension. Noon is 0° and midnight 180°. With a uniform calendar phase *L* and obliquity *ε*, the annual prediction in clock angle per unit scale is

> −(sin α sin L + cos ε cos α cos L) / cos δ.

If the Sun followed the equator uniformly, *ε* would be zero and the prediction would be **−cos H / cos δ**. That is exactly a daily shift with its eastward maximum at midnight. Even with obliquity, allowing two new daily coefficients **on every date** would reproduce the clock formula exactly by substituting *α = H + α*<sub>Sun</sub>. The table above keeps those two coefficients fixed through the year.

How much of the annual prediction has a different shape? Fit the seasonal controls and the daily rule to the annual prediction itself, before looking at measured shifts. Divide the length of the unexplained vector by the original length, using the square root of the sum of squares for both. Only **5.3% at Greenwich and 6.4% at Paris** remains on the clocks. On the circles 91% and 82% remains, falling to **20% at both sites** when the daily change depends on pointing. This ratio measures overlap of predictions. It gives neither observational scatter nor a probability.

The fitted designs retain full column rank, but there is little independent information to separate the two clock effects. For example, the Paris clock gives an annual scale of 19.41″ with the seasonal controls. Adding the daily wave gives **38.95″** with an opposing daily contribution. The median errors barely change, from 2.103″ / 2.029″ to 2.109″ / 2.011″. A large change of the fitted scale here is a warning against reading either coefficient as a unique physical measurement.

## Can air or a support move the image that far?

**Outside the telescope.** Even near the zenith, sideways differences in air density can steer light. [Taylor and colleagues, pp. 1–2](https://iopscience.iop.org/article/10.1088/0004-6256/145/3/82/pdf#page=1) describe image motions of several tenths of an arcsecond over about ten minutes, coherent across at least 2° of sky. Their experiment points to structures in the lowest 60 meters of air under the conditions studied. A neighboring star can share such a shift. This evidence establishes a real effect on a different timescale and supplies no upper bound for historical sites.

For a sense of scale take the 18.5″ one-sided shift from Bradley’s daily fit. [E. Høg’s optical calculation, equations 1–2](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/DACA853ECF1EB37306C09C82791D0CEF/S0074180900077019a.pdf/div-class-title-internal-refraction-in-meridian-circles-div.pdf#page=2) gives about 0.20″ times the transverse temperature gradient in kelvins per meter times the length in meters for a parallel beam in air at 20 °C.

- Over 10 meters the required gradient is 18.5 ÷ (0.20 × 10), about **9.25 K per meter**.
- Over 100 meters it is about **0.93 K per meter**. The gradient is measured *across* the ray. Its direction must persist along the path. Opposing contributions cancel.

These examples assume uniform pressure across the beam and a weak, steady gradient. They specify what to measure. An observer’s thermometer alone cannot recover this integral.

**Inside the telescope.** Between lens and focus the uniform-gradient coefficient falls to about 0.10″. Høg saw about 0.2″ of vertical shift when ventilating a 1.6-meter collimator. He inferred about 0.25 K across its 0.2-meter diameter, too small for a reliable direct thermometer reading there. In that geometry 18.5″ would require about **23 K across the tube** under the same approximation. This is about 90 times the inferred contrast. An instrument with another light path requires its own calculation.

**Under the telescope.** An angular change of 18.5″ corresponds to only **0.090 mm per meter**, from 1,000 × tan(18.5° / 3,600). In a [laboratory heating experiment, §§3–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC6721010/), a 1.5-meter concrete pillar moved 0.99 mm at the top with cross-section temperature differences of 13.0 to 16.2 °C. Structural displacement of adequate size is possible under strong unequal heating. A sideways translation alone leaves a star’s direction unchanged. What matters is rotation or flexure relative to the plumb line, wires or other reference after the observer’s checks. These experiments establish no such daily rotation at Bradley’s instrument, Greenwich or Paris.

[Giving each pair an equal vote](stellar-sampling.md) leaves the annual rule ahead in five of eight comparisons. On dates chosen in advance of scoring for their ability to separate the predictions, it leads in all eight. The [recorded level adjustment](calibration-1859.md) at Greenwich supplies little of the required swing.

## How to tell the causes apart

1. **Measure the instrument independently.** Read an illuminated collimator and a gravity reference before and after the star passages. Record both axes. Reverse the instrument where possible and record which errors reverse with it. Look for the predicted 36–41″ full east–west swing, including a daytime check of the reference.
2. **Change the local air deliberately.** Alternate ventilation and still air in randomized blocks, measuring temperature on opposite sides of the light path at several heights. Operate a second instrument on a separate support, away from the same wall or roof. Compare simultaneous shifts and differences. Ventilation inside the tube cannot exclude an effect above the building.
3. **Observe away from the meridian.** Follow the same stars east and west of passage on the same night, maintaining independent pointing references. The annual direction changes very little in hours. A local wave changes with the solar dial. Project both predictions onto the actual observing axes and account separately for ordinary altitude refraction. Choose dates, hours and directions where the predictions differ most before opening those readings.
4. **Predict another season.** Calibrate the response to measured gradients and tilt on one set of nights. Freeze that calibration and predict the sign, hour and size on other nights and other stars. A successful local explanation has to explain both coordinates together. The four independent fits above allow different responses in each.

For [Tycho’s comparison at the same height](march-refraction.md#the-comparison-at-the-same-height), the practical consequence is to match the observing time as closely as possible too. Where Mars and a star cross hours apart, log what happened to both the air and the reference between them.

## Reproduction

[Calculation](../examples/anomalous_refraction.py) · [All fits, amplitudes, errors and peak hours](figures/optical/anomalous-fits.csv) · [Source selection and register signs](annual-air.md#how-to-repeat-it)

Run `python examples/anomalous_refraction.py CATALOG.sqlite OUTPUT_DIRECTORY` with the same catalog and analysis dependencies as the [annual study](annual-air.md). The calculation uses early optical register values before applying the listed refraction corrections. It needs no distance scale, orbital speed or planetary ephemeris.

- Keep the same pairs, linear and quadratic axis drifts and 5″ Huber transition. Fit yearly sine and cosine terms multiplying tan δ and sec δ for clocks, tan *z* and tan³ *z* for circles. Signed *z* is observatory latitude minus declination. Mixed-half comparisons enter only the all-date fits.
- Use *L* = 360° × days from March 21, 1859 / 365.25, *ε* = 23.45° and approximate solar right ascension atan2(cos ε sin L, cos L). Apply all predictions before differencing the two stars and two dates.
- The daily rule (`point`) adds *a* sin *H* + *b* cos *H* to the apparent eastward or southward angle. Divide by cos δ for clock coordinates. Peak hour is noon plus atan2(*a*, *b*) in degrees divided by 15, wrapped to 24 hours. In `height`, each coefficient has an added free slope times tan *z*. The reported amplitude and peak in that case refer to *z* = 0.
- For `layer`, multiply the daily rule by sec *z* on the clock. In the circle direction a horizontal north–south gradient projects with cos *z*, canceling that path factor, so the result duplicates `point`. This idealization assumes a shallow uniform slab with weak bending. The overlap calculation uses ordinary unweighted least squares on all comparisons. The observed fits with `sky=1` add the annual projection to whichever controls the row specifies.
