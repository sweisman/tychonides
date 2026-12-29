# Could changes in the air explain the annual motion of the stars?

Robert Main sought a small annual shift in the star γ Draconis. His instrument watched it almost overhead, where ordinary refraction is small. But winter and summer bring different air, and a telescope and its supports can change with temperature. **Could the seasons themselves produce the pattern called annual stellar aberration?**

Start with [Tycho’s experiment](march-refraction.md#the-comparison-at-the-same-height). Compare stars at much the same height. If a change in the air lifts both equally, their difference in height stays the same. This gives a way to test the idea without first choosing a distance to the Sun or a speed for Earth.

The 1859 records at Greenwich and Paris show two things. **The correction for air matters. A seasonal change in ordinary vertical bending explains only part of the variation.** Adding a pattern that depends on the direction of each star improves predictions on dates left out of the calculation. We can measure how well that pattern works without settling what produced it.

There is a stronger alternative. **A shift that repeats at the same solar hour can imitate the annual pattern remarkably well**, especially on passage clocks. The [daily test on these same readings](anomalous-refraction.md) asks how large the shift would have to be and how to look for it independently.

## Try four readings

At Greenwich the observers measured how far each star stood south of the point overhead when it crossed the meridian. Both stars in this example passed high in the sky, about 67° and 70° above the horizon. The table gives the measured angles in arcseconds, before refraction was added.

| [Greenwich register B](https://books.google.co.uk/books?id=ZLY0AQAAMAAJ&pg=PP5) | α Andromedæ | ο Persei | First minus second | Correction to the gap |
| --- | ---: | ---: | ---: | ---: |
| March 10, p. 27 | 83,368.72 | 70,666.63 | 12,702.09 | +4.22 |
| December 15, pp. 143–144 | 83,339.78 | 70,654.18 | 12,685.60 | +4.16 |

The gap changed by **16.49″**. The observatory allowed roughly 21″ to 26″ for the air on each individual ray. But the corrections for the two stars differed by 4.22″ in March and 4.16″ in December. Applying them changes the answer by just **+0.06″**, to 16.55″. A constant error in the instrument zero on either date cancels too. An error that drifts during the roughly 3½ hours between stars survives.

Can we predict the change from the other dates? Remove **every comparison touching either date**. Fit two explanations to what remains. Both allow a slow change in the reference axes and a seasonal change in the atmosphere. One also allows a common annual pattern across the sky.

![The measured changes are 16.49 and 14.80 arcseconds. A seasonal air model predicts 5.64 and 6.33. Adding a common sky term gives 20.82 and 20.89.](figures/optical/annual-air.png)

The two predictions bracket the readings in both examples. Even the closer one misses by several arcseconds. The model with a sky term attributes about 8.93″ of the Greenwich change to slow drift, 0.06″ to seasonal air and 11.82″ to the annual sky pattern. Those shares depend on the fitted model. **An observed change of 16.49″ is not itself a measurement of the annual coefficient.**

### A check on the clock order

At Paris the [Gambey circle](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1054?pageId=T3_201) increases in the opposite direction. Take the negative readings for α Céphée and γ Cassiopée. Their signed difference is −7,313.2″ on April 5 and −7,328.0″ on October 27. The change is **+14.8″**, and the printed adjustment changes it by −0.3″. The stars crossed about 3½ hours apart, near 77° and 79° altitude.

These examples use the strongest calculated annual response among pairs within 5° of one another in declination and within six hours on both dates. The selection uses directions and dates, independently of the measured changes. Each date requires the same observer and recorded instrument position for both stars. At Paris the observer labels are Tr in April and OE in October. The register fields supply no separate reversal flag here.

The time limit matters. Without it, the same Paris stars on March 10 and October 27 give a change of 20.0″ and an adjustment of +0.2″. The page order reverses between [March, pp. 186–187](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1054?pageId=T3_186) and [October, pp. 264–265](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1054?pageId=T3_264). In the astronomical day beginning at noon, the March crossings fall about **20 hours apart**. A shared date can hide a long change in weather. [Readings, rough hours and predictions](figures/optical/annual-air-examples.csv)

## Give the atmosphere a free annual cycle

Let the amount of bending vary freely in strength and season. Near the zenith a simple approximation makes the lift proportional to the tangent of the distance from overhead. At 45° that tangent is one. A sine and a cosine let the data choose the month of maximum bending.

If this is the only seasonal term, the fitted half-range at 45° is **5.18″ in Greenwich and 6.02″ in Paris**, about 9% and 10% of a nominal 58″. That size alone is no reason to dismiss the proposal. But the dates matter too. Applying the same test to the contribution implied by the observatories’ own corrections gives 1.88″ and 2.34″. The fitted sine and cosine of the displacement in the uncorrected readings are (+3.85″, +3.47″) and (+3.36″, +4.99″). For the historical contribution they are (+1.62″, −0.96″) and (+2.15″, −0.91″). The season of maximum displacement differs. Six Greenwich comparisons lack a complete historical adjustment.

There is also a local check on scale. At Greenwich the two tangents in our example differ by just 0.0725. Attributing **all** 16.49″ to one change in air shared by both stars would require the coefficient at 45° to change by about **227″** between dates. That is nearly four times the whole ordinary correction there. The calculation assumes the same air coefficient through each observing session and leaves no room for slow drift. It illustrates the difficulty of explaining a difference at nearly equal heights by a common lift.

Now give the air more latitude. Add a second seasonal cycle proportional to the **cube** of that tangent, with its own strength and timing. This can bend low sights disproportionately. Compare that model with the same model plus one annual sky term.

## Ask a clock as well as a circle

A horizontally layered atmosphere bends the ray **in the vertical plane**. At meridian passage that plane is the meridian. Bending can change how high the star appears without changing the instant it crosses an ideal north–south line. A clock therefore supplies a second test. A tilted or misaligned instrument, wind, horizontal temperature gradients, a drifting clock or tilted wires can defeat that argument. On the timing side the flexible alternative allows seasonal level and collimation errors.

Train on pairs whose dates both fall in the first 15 days of their respective months, predict pairs wholly in the remaining days, and then reverse the roles. Omit pairs spanning the two sets from this prediction test. The two errors in each cell are the **median absolute errors on the first and second halves**, in that order. Transit seconds are converted to angle at 15″ per second of time. Compare across each row.

| Register | All comparisons | Flexible seasonal effects | Same effects plus sky term | Fitted sky coefficient on all dates |
| --- | ---: | ---: | ---: | ---: |
| Greenwich heights | 429 | 4.28″ / 1.94″ | 1.83″ / 1.10″ | 21.16″ |
| Paris heights | 1,854 | 1.95″ / 1.20″ | 1.07″ / 0.97″ | 22.15″ |
| Greenwich passages | 1,489 | 2.12″ / 1.62″ | 1.35″ / 1.22″ | 20.89″ |
| Paris passages | 23,653 | 3.13″ / 2.87″ | 2.10″ / 2.03″ | 19.41″ |

The added pattern improves all eight median errors. The flexible air fit alone is unstable for the first Greenwich half, with a 77″ root mean square error. The Paris circle contains [large unresolved readings](annual-motion-1859.md#the-first-fit-and-why-it-needed-a-second-test). The errors on its first half exceed 5,900″ in root mean square under both treatments. Keep those failures visible. The same star or date can enter many comparisons and the same calibrations can span both halves. These are exploratory predictions, with no claim of independent error bars.

## Change the corrections

These tests fit the annual sky term and slow drift to identical sets of 423 Greenwich and 1,854 Paris circle comparisons. They omit the free seasonal terms in order to see how far **applying the corrections themselves** moves the answer.

| Applied rule | Greenwich | Paris |
| --- | ---: | ---: |
| No atmospheric correction | 21.40″ | 22.46″ |
| Tycho’s stellar table | 21.40″ | 22.46″ |
| Tycho’s Spica bands with stellar endpoints | 21.40″ | 22.46″ |
| Flamsteed’s table | 21.40″ | 22.47″ |
| Bennett, standard atmosphere | 21.41″ | 22.47″ |
| Observatory’s own reduction | 19.83″ | 21.63″ |

Each star returns at almost the same height. A fixed table therefore contributes nearly the same correction on both dates. The circle sample used for repeated pairs starts above 20° altitude, beyond [Tycho’s measured Spica bands](refraction-checks.md#can-tychos-observations-predict-another-morning). Those readings supply no independent interpolation here. The historical reductions change with observing conditions. Airy describes the [external thermometer and Bessel tables](https://articles.adsabs.harvard.edu/pdf/1861GOAMM..21....1A#page=56). Paris describes [Caillet’s refraction and the Gambey reductions](https://www.persee.fr/doc/aopo_2022-8635_1861_num_15_1_1047?pageId=T1_22).

[Work backward from these four readings](required-refraction.md) to see how much extra bending would cancel the annual part. Then let each observing session have a different strength of refraction. The annual estimate stays near 20″, but less of its pattern can be distinguished from bending.

## What could still imitate the pattern?

With both seasons and sky fitted, restricting both visits to six hours gives 21.22″ and 22.09″ on the two circles. Restricting the stars instead to within 5° in declination gives 20.34″ and 19.19″. Allowing an additional yearly tilt of both reference axes gives 21.08″ and 22.73″. Letting the sky pattern itself shift in time moves its phase by less than seven days in each of the four registers.

A seasonal zero shared by two stars on the same visit cancels exactly. A calibration that changes with star, hour or pointing can survive, as can atmospheric gradients that depend on direction. The [earlier calibration experiments](annual-motion-1859.md#can-the-calibration-manufacture-the-effect) demonstrate how large an inherited signal can be before differencing. A completely free adjustment for each star and date could reproduce any pattern. It would need independent weather or instrument measurements to predict new readings.

The annual pattern in these optical records survives the specific alternatives tested here. The data do not uniquely identify its cause. A useful next test would repeat the comparison over several years, pairing closely timed observations at similar heights with pressure, temperature, instrument orientation and recorded changes of clock rate. An atmospheric explanation should predict the changes on those nights from those observations.

## How to repeat it

Use the [calculation](../examples/annual_air.py), project analysis dependencies and [catalog](../resources/catalog/README.md#download).

```sh
python examples/annual_air.py downloads/tychonides.sqlite docs/figures/optical --figure
```

[Coverage](figures/optical/annual-air-coverage.csv) · [All fits, including root mean square errors](figures/optical/annual-air-fits.csv) · [Worked examples](figures/optical/annual-air-examples.csv)

- Use the [1859 identification rules](annual-motion-1859.md#selection-and-geometry) with median early clock and circle readings rounded to 0.1° for direction. Keep declinations −20° to +65° with two dates separated by a quarter to three quarters of 365.25 days. Require one usable reading per star and date in each register and a named observer. A Paris origin of 56°09′ gives the approximate direction. A constant origin drops out of every change.
- Within each date, observer and instrument position, subtract the second star’s reading from the first in alphabetical order. Difference that result across dates. Reduce clock changes modulo one minute to allow for whole-minute jumps. The figures use Greenwich apparent south zenith distance, negative Paris circle reading and the early clock passages. Greenwich’s historical correction is signed polar distance minus colatitude minus apparent zenith distance. Paris supplies a signed correction. No reduction to mean place enters.
- For a calendar phase *L* advancing uniformly from zero on March 21, project the unit vector **(sin L, −cos L cos ε, −cos L sin ε)** with ε = 23.45° onto the south tangent or the east tangent divided by cos δ. The latter gives clock angle. This is the directional prediction for a circular annual aberration pattern. Fit its signed amplitude freely. The phase check also projects the same pattern advanced by 90°. The rough transit-hour screen uses the right ascension corresponding to *L* as the noon origin. These choices require no radar, orbital speed, distance, planetary ephemeris or apparent-place formula.
- All fits allow linear and quadratic drift in rotations about the two equatorial axes. For a direction **r**, the drift along tangent **u** for rotation axis **a** is proportional to **u · (a × r)**. The tilt check adds sine and cosine terms on both axes. The seasonal clock terms multiply tan δ and sec δ. The circle terms multiply tan *z* and tan³ *z* for signed meridian zenith distance *z*. The phase is evaluated once per date. Fit with a Huber transition of 5″. The downloads include 2″ and 10″ checks. This differs from the [earlier experiment](annual-motion-1859.md) in its calendar selection, drift model, projected directions and weighting.
