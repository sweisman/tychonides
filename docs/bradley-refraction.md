# Could the air explain Bradley’s moving stars?

James Bradley and Samuel Molyneux set out to measure the distance of a star. They found a yearly motion in the wrong direction for the parallax they expected. Could the air, the telescope or the line they used to set it upright have moved the image instead?

**A daily error can look annual.** Watch a star when it crosses the north–south line. It crosses about four minutes earlier each night. In six months a morning observation becomes an evening one. If the telescope leans a little as the building warms up, a year of measurements of that star can trace a smooth wave.

There is a way to press the question. Fit that wave to two stars, then ask how much four **other** stars should move. Their reported changes range from about 16″ to 39″. A simple daily error gives all four the same full swing of 37″. Allow a seasonal change as well and the agreement improves. The direction-dependent rule Bradley proposed comes closest on all four, with important limits on how independently we can check it.

[Compare the four stars](#four-stars-left-out) · [Examine the 29 entries](figures/optical/bradley-angles.csv) · [Try a telescope filled with water](#what-did-water-change) · [The 1859 comparison](annual-air.md)

## What Bradley actually saw

In December 1725 at Kew, γ Draconis passed nearly overhead. On December 17 it appeared farther south than before. On the 20th it was farther south again. By early March 1726 it had moved about 20″ south from the starting place. By June it had returned. In September it was at least 39″ farther north than in March. This **39″ is the full south-to-north change**. An excursion of about 20″ to either side would make a swing of about 40″. [Bradley’s letter to Halley, pp. 639–641](https://upload.wikimedia.org/wikipedia/commons/7/72/Bradley-New_Discovered_Motion_of_the_Fixed_Stars.pdf#page=3)

Bradley first suspected the instrument. He also compared a faint star nearly opposite in right ascension, meaning it crossed the meridian about half a day away. At much the same distance from the pole it showed only about half the change, in the opposite direction. He later named it as Hevelius’s 35th in Camelopardalis in Flamsteed’s catalog and gave **19″ farther north in March**. This was a sign and size test of a proposed change in the direction of Earth’s axis. In [a later letter on nutation](https://mathshistory.st-andrews.ac.uk/Extras/Bradley_letter/) he distinguished a slower change that did give nearly equal and opposite displacements. [Original comparison, p. 654](https://upload.wikimedia.org/wikipedia/commons/7/72/Bradley-New_Discovered_Motion_of_the_Fixed_Stars.pdf#page=18)

Molyneux’s instrument was 24¼ feet long but could turn through only a few arcminutes. George Graham set up a second instrument at Wanstead in August 1727, about 12½ feet long with a reach of 6¼° either side of overhead. Bradley put his confidence in its carefully adjusted position at half an arcsecond. He explicitly considered the plumb line and refraction before proposing a combination of light travel and the yearly motion of the observer. His letter gives little detail of that refraction test. He describes image motion in unsteady air and flags cloudy and doubtful observations. [Instrument and alternatives, pp. 642–646](https://upload.wikimedia.org/wikipedia/commons/7/72/Bradley-New_Discovered_Motion_of_the_Fixed_Stars.pdf#page=6) · [Observing difficulties, pp. 657–659](https://upload.wikimedia.org/wikipedia/commons/7/72/Bradley-New_Discovered_Motion_of_the_Fixed_Stars.pdf#page=21)

## How much bending would be needed?

For ordinary air in horizontal layers, the two sides of the zenith give a simple sign check. A northern star lifts south toward the zenith. A southern star lifts north. Near the zenith the lift itself approaches zero. At small angles a useful approximation in arcseconds is **58.2 × tan(z)**, where *z* is how far the star lies from straight overhead. [W. M. Smart, *Textbook on Spherical Astronomy*, p. 62](https://aprsa.villanova.edu/files/Smart-SphericalAstronomy.pdf#page=75)

Use the **outer edge** of Bradley’s instrument, deliberately giving the air more room than it had for γ Draconis. Even there the entire ordinary lift is about **6.37″**. Scale that by the pressure and temperature factors in the [refraction study](refraction-tables.md). At 1000 hPa and 20 °C the lift is 6.10″. At 1030 hPa and −10 °C it is 6.99″. The change is **0.90″**. These are illustrative weather choices. No weather log for Bradley enters this estimate.

Tycho’s printed stellar rule gives zero at these heights in the [existing treatment](refraction-parallax.md). His [41 Spica readings](refraction-checks.md#can-tychos-observations-predict-another-morning) cover 4° to just under 18° **above the horizon**. Bradley’s stars were at least 83¾° up. Carrying a correction measured on low Spica all the way to the zenith lacks observational support.

A tilted layer of air, a heated opening, an optical shift or a change in the local vertical can act even at the zenith. The tangent calculation cannot bound them. The next test gives an instrument shift whatever size the observations request.

## Two stars through a year

Take every printed entry in the tables for [γ Draconis, p. 656](https://upload.wikimedia.org/wikipedia/commons/7/72/Bradley-New_Discovered_Motion_of_the_Fixed_Stars.pdf#page=20) and [η Ursae Majoris, p. 658](https://upload.wikimedia.org/wikipedia/commons/7/72/Bradley-New_Discovered_Motion_of_the_Fixed_Stars.pdf#page=22). These are **selected differences in declination**. Bradley chose 15 and 14 comparisons respectively, using a different starting position for each star. For the first he counted south as positive, for the second north. Reverse the first sign. [He had already allowed for precession using his observations](https://upload.wikimedia.org/wikipedia/commons/7/72/Bradley-New_Discovered_Motion_of_the_Fixed_Stars.pdf#page=15). Neither table is a complete series of original micrometer settings. The cloud and air warnings concern the wider series. The selected tables do not identify the individual questionable settings.

A check anyone can make uses two dates appearing in both tables. From June 5 to August 2, 1728, γ Draconis went from 18½″ south of its reference to just 4″ south. It moved **14½″ north**. On the same dates η Ursae Majoris moved from 32″ to 35″ north, a change of **3″**. The difference of changes is **11½″**. A zero error common to both observations on each date cancels. But the stars crossed about **4 hours 14 minutes apart**, according to Tycho’s star positions. A change through those hours would survive.

### Five ways to predict the readings

Each trial allows a separate starting level for each star. The error is the root mean square difference in arcseconds, with each printed comparison counted once. The last two columns set the rule on one star and carry its coefficients over unchanged to the other. The receiving star supplies only its own average level.

| Rule | Both stars fitted | Set on γ, test on η | Set on η, test on γ |
| --- | ---: | ---: | ---: |
| One shared yearly change in the zero | 5.80″ | 11.86″ | 11.36″ |
| One shared daily change in the zero | 1.56″ | 2.85″ | 2.77″ |
| Both zero changes together | **0.78″** | — | — |
| Annual change in viewpoint, directed along the solar radius | 12.08″ | 10.99″ | 13.03″ |
| Annual change projected along the tangent, Bradley’s proposal | **0.71″** | 0.70″ | 0.71″ |

[All fits and sensitivities](figures/optical/bradley-fits.csv)

The daily trial lets a regular error peak at any hour. Its best swing is **18.50″ each side of the mean**. With a seasonal term as well, the daily part needs 15.52″ each side and the seasonal part 3.58″. At the end of a 12½-foot arm, 15.52″ corresponds to about **0.29 mm** sideways relative to its vertical reference. A shift of the entire assembly together would do nothing. The calculation specifies what to look for. It supplies no evidence that the instrument actually moved that way.

The combined rule has four adjustable coefficients. For one star the hour of passage and season track each other so closely that splitting them is unreliable. Even with two stars, the difference between errors of 0.78″ and 0.71″ is small beside the rounding of the printed entries. Allow each star a further straight-line drift and the two errors become 0.77″ and 0.71″. The daily rule alone improves to 1.16″.

The tangent trial uses one scale, **20.06″**, fitted without reading Bradley’s predictions. The model for an annual change of viewpoint is a quarter turn away in phase. The poor fit also holds for each star separately when allowed its own signed parallax coefficient. None of these comparisons measures a distance to the Sun.

## Four stars left out

In [the same letter, p. 655](https://upload.wikimedia.org/wikipedia/commons/7/72/Bradley-New_Discovered_Motion_of_the_Fixed_Stars.pdf#page=19), Bradley gave four more ranges with identifiable stars in Tycho’s catalog. Freeze the coefficients above. Predict each star’s full change over a year.

![Bradley’s reported changes span about 16 to 39 arcseconds. A common daily shift predicts 37 throughout. The annual tangent predicts a separate range for each of the four stars.](figures/optical/bradley-ranges.svg)

| Star | Reported full change | Hour alone | Season and hour | Annual tangent |
| --- | ---: | ---: | ---: | ---: |
| α Persei | 23″ | 37.0″ | 25.3″ | 23.0″ |
| α Cassiopeiae | 34″ | 37.0″ | 29.3″ | 33.2″ |
| β Draconis | 39″ | 37.0″ | 38.2″ | 38.9″ |
| Capella | about 16″ | 37.0″ | 23.9″ | 16.2″ |

[Calculated ranges](figures/optical/bradley-ranges.csv)

Bradley expressly distrusted Capella’s smaller irregularities because it lay farther from his zenith. Leave it out and the contrast on α Cassiopeiae remains. He also reported a displacement for a fainter star in Perseus but missed its southern extreme in daylight. It cannot supply a complete range here.

These are checks on transfer to other stars within **Bradley’s published selection**. He knew the behavior of those stars while developing his explanation. The four summaries need not sample the exact extremes. Differences of a few tenths of an arcsecond deserve little weight. A more flexible instrument effect depending on field angle as well as hour could have a different answer.

## What did water change?

A later dispute concerned the telescope itself. Klinkerfues reported an increase in aberration through a short column of water and a prism. George Airy built a [water-filled zenith telescope](https://www.rmg.co.uk/collections/objects/rmgc-object-11162) at Greenwich to test that prediction on γ Draconis. In his arrangement he expected the proposed effect to add about 15″ each way. [Airy’s account, pp. 35–38](https://mctoon.net/wp-content/uploads/2019/08/george-airy-1871.pdf)

Read the **instrumental** column of [his 1871 table, p. 38](https://mctoon.net/wp-content/uploads/2019/08/george-airy-1871.pdf#page=4) first. These are the distances of the star north of overhead, before comparing the angle with the *Nautical Almanac*.

| Period | Observations | Mean north distance | Adopted aberration in the Almanac | Mean inferred latitude |
| --- | ---: | ---: | ---: | ---: |
| February 28 to March 27 | 11 | 83.99″ | −19.39″ | 51°28′34.4″ |
| August 29 to October 6 | 14 | 121.51″ | +19.33″ | 51°28′33.6″ |

[All 25 readings](figures/optical/bradley-water.csv)

The instrument itself shows **37.52″ more northward** in the second period. At a distance of 100″ from overhead, ordinary vertical refraction amounts to about 0.028″. The roughly 0.8″ difference between the two inferred latitudes comes **after** subtracting the measured north distances from almanac declinations that already contain aberration and other changes. It is a check on the proposed extra 30″ across the seasons. It cannot independently establish every term in those declinations.

Airy’s test weighs against that large predicted increase through water. The water-filled telescope still looked through the outside air. It did not test every possible seasonal change in glass, mounting or atmosphere. The two periods alone cannot map the complete annual curve.

## What would distinguish the causes more sharply?

Use instruments with independent supports and vertical references. Record the air and the temperature differences across the room as well as the time. Compare stars on opposite sides of the zenith, stars passing at very different hours, and observations away from meridian passage. A second instrument observing the same star at a different local hour breaks the close link between hour and season. Timing and angles in the east–west direction offer another check on a north–south zero error. [Stellar separations in 1859](annual-motion-1859.md#what-changes-when-several-stars-are-observed-together) · [Testing the atmosphere in the later records](annual-air.md)

Bradley’s data support a common direction-dependent pattern across stars. Identifying that pattern, attributing it to a particular physical cause and inferring a planetary distance are three separate steps. Even if one accepts Bradley’s velocity interpretation, the angular scale gives a **ratio** of speeds. It takes another independent measurement to turn that ratio into a length.

The [test of sideways bending and instrument tilt](anomalous-refraction.md) takes the fitted 18.50″ daily change as an experimental target. It compares measured thermal effects and tries a daily change on the Greenwich and Paris registers of 1859.

## Reproduction

Run the [calculation](../examples/bradley_refraction.py) with NumPy and SciPy. Matplotlib is needed only for the figure.

```sh
python examples/bradley_refraction.py docs/figures/optical --figure
```

- The dates in the first two tables use the Julian calendar with January assigned to the new year. Add eleven days for the Gregorian calendar in 1727–28. Use the [Danish Sun](longomontanus-mars.md) at noon for the approximate solar longitude *L* on each date. No observing clock has been supplied for those entries. The calculation uses no radar, modern planetary ephemeris or absolute solar distance.
- Use the [identifications](../examples/stellar-catalog-identifications.csv) as labels for [Tycho’s coordinates](../examples/stellar-catalog-places.csv). Carry them to 1728 at 51″ a year in longitude with obliquity 23°31½′. If *α* is right ascension and *δ* declination, set *A* = −cos(*α*) sin(*δ*) and *B* = −sin(*α*) sin(*δ*) cos(*ε*) + cos(*δ*) sin(*ε*), using obliquity *ε*. The northward radius factor is *A* cos(*L*) + *B* sin(*L*). The tangent is *A* sin(*L*) − *B* cos(*L*). Multiply each by its fitted signed coefficient. The tangent range is twice the scale times √(*A*² + *B*²).
- For the yearly zero fit sine and cosine of 2π times days since September 1, 1727 divided by 365.25. For the daily zero fit sine and cosine of *α* minus the Sun’s right ascension, the solar hour angle when the star crosses. For both together use those four columns in that order. The combined ranges use daily samples over a year. Remove each star’s mean from data and predictors, and in the drift check remove a line instead. Use equal-weight least squares. The downloadable angles preserve Bradley’s two columns separately from the new predictions. Only the observed column supplies the fitted displacements.
- For the weather bracket use 58.2″ tan(*z*) times (*pressure*/1010) × 283/(273 + *temperature*), in hPa and °C. This describes ordinary bending in stratified air. For Airy the inner signs in the last column follow the negative spring and positive autumn groups. The latitude column retains the printed seconds beyond 51°28′.
