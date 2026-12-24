# Could Jupiter’s place reveal the Sun’s eccentricity?

On December 12, 1596 the observers at Hven saw an opportunity. Jupiter was almost stationary against the stars. The Sun was near perigee. If the eccentricity of the Sun’s path affected Jupiter’s apparent place, a comparison with observations at other seasons might show it. They also worried about a two-minute disagreement in one star distance.

**The star distances resolve the disagreement more readily than the orbit.** A calculation with the two stars favors the December 13 distances, as the observers concluded. In a trial with two small circles, changing the Sun’s eccentricity moves a December prediction by 25′ if Jupiter’s own circles stay fixed. Allowing those circles to be estimated anew reduces the difference between the two December 12 forecasts to 15″. In a simpler construction the two explanations give exactly the same directions.

[Star distances](#which-star-gave-the-discrepant-place) · [Oppositions](#two-reductions-to-opposition) · [Annual geometry](#the-annual-displacement) · [Forecasts](#predicting-1596-from-six-earlier-years) · [Reproduction](#reproduction)

## Which star gave the discrepant place?

In the *Thesaurus Observationum*, XIII, pp. 41–43, the December 5 worksheet uses 47°01′30″ to Markab in Pegasus and 33°25′30″ to Aldebaran. It gives Jupiter a declination of 10°39′30″. The right ascensions from the two stars are 29°14′01″ and 29°14′07″. Use their midpoint where a single place is needed on that date.

For a star at declination *s*, a planet at declination *p* and separation *d*, the difference of right ascension is

```text
Δα = arccos[(cos d − sin p sin s) / (cos p cos s)]
```

Add it to Markab’s right ascension and subtract it from Aldebaran’s. Carry the December 5 reference positions through this comparison. Markab has right ascension 341°10′40″ and declination 13°03′30″, Aldebaran 63°13′ and 15°38′. The resulting differences between the two estimates are signed, Markab minus Aldebaran.

| December | From Markab | From Aldebaran | Difference between calculated right ascensions |
| --- | ---: | ---: | ---: |
| 5 | 47°01′30″ | 33°25′30″ | −6.9″ |
| 12 | 46°53′30″ | 33°36′00″ | +112.2″ |
| 13 | 46°51′10″ | 33°36′00″ | −35.3″ |
| 20 | 46°56′30″ | 33°28′20″ | −34.9″ |

The distances in the table are the ones **used in each reduction**. On December 20 the preceding instrument readings differ from them. The heading of the reduction fixes its date here. How those inputs were chosen remains open.

![Estimates from separate stars relative to the common right ascension. Shortening the December 12 Markab distance brings it close to the Aldebaran result.](figures/jupiter-stars.png)

Shortening the December 12 Pegasus distance by 2′ gives a difference of −11.1″. This tests the size of the observers’ concern. On December 13 a note gives 46°52⅓′ as a possible reading for one setting of 46°51⅓′. Either is distinct from the worksheet’s 46°51⅙′. The [star calculations](figures/jupiter-stars.csv) retain those trials and a second December 5 declination, 10°40′. All angles in the numerical columns are in arcseconds. Zero in the figure is the common right ascension the observers used, or the December 5 midpoint.

## Two reductions to opposition

Rotate the equatorial unit vector through the obliquity 23°31′30″ from the [solar study](solar-theory.md). Keep *x* unchanged and replace *y* and *z* with *y* cos ε + *z* sin ε and *z* cos ε − *y* sin ε. Read longitude from the direction of the new (*x*, *y*) pair and latitude from the arcsine of the new *z*.

**March 1590.** In XII, p. 43 the March 21 Regulus distance of 49°04′20″ and declination −3°44′ give right ascension 192°45′52.2″. The worksheet has 192°45′53″, which rotates to within 1″ in longitude and 4″ in latitude of Libra 13°11′35″ and +1°37′15″. On March 25 at 9h50m after noon, [two stars give different right ascensions](planetary-checks.md#when-did-saturn-and-jupiter-reach-opposition). Using the adopted 192°16′ and declination −3°31′50″ recovers Libra 12°39′20″ and +1°36′50″ to within 4″ in either coordinate.

The **opposition** on March 25 is given at 6h46m after noon, with Jupiter’s parallax allowed for. The worksheet places Jupiter opposite the simple Sun at Libra 12°40′20″, latitude +1°37′25″. Its longitude exceeds the later observation by 60″. The motion from March 21 to the later sight averages 496.7″ per day, equivalent to 63.5″ in the intervening 184 minutes. These two places alone cannot specify the parallax correction or reconstruct an independent solar argument.

**October 1596.** XIII, pp. 38–39 and 43 gives two reductions on October 15 and two on October 22. Use the October 9 Markab coordinates for the first comparison and the stated October 22 right ascension for the second. For Aldebaran carry the August 8 position. The later solutions use the end of the wing and the northern horn, or the horn alone. These choices are explicit in the star file. The two October 15 conversions from the common right ascensions give longitudes 3.1″ and 7.7″ below Taurus 6°06′50″.

At the same hour seven days later the two longitude pairs imply retrograde rates of 498.6″ and 501.4″ per day. Using the approximate observing times instead gives 497.9″ and 502.0″. At the printed gap of 1°39′12″ the four rates advance the crossing by **90 to 219 seconds** compared with the worksheet’s 495″ per day. The [reading of the solar seconds](worksheet-figures.md) moves it by over 13 minutes. The observers apply their 40″ latitude adjustment after timing the crossing. [Elapsed times and rates](figures/jupiter-rates.csv)

The [rotations](figures/jupiter-rotation.csv) include all 22 selected places for 1596 on 19 dates. The sign of the calculated latitude differs from the printed direction on January 26 and 29, July 25 and the first October 22 reduction. The largest absolute longitude discrepancy is 127.5″ on October 1. Both coordinate systems remain available. The forecast test uses the printed longitudes throughout.

## The annual displacement

In the [*Progymnasmata*](https://arsastronomica.com/works/tycho-brahe-astronomiae-instauratae-progymnasmata/), pp. 477–480, Tycho describes how the center of a planet’s orbit moves round with the Sun. On p. 684 he explains what Copernicus calls the parallax of the orb, the displacement associated with the annual orb. With Earth at the origin, add the vector *S* from Earth to Sun to the vector *P* from Sun to planet. A calculation with Earth at −*S* and the planet at *P* gives the same sight line. The [daily shift at an observing station](planetary-parallax-comparisons.md) is separate.

The [screen of XII](figures/jupiter-screen.csv) accounts for **62 Jupiter longitude reductions**. The existing [selection](../examples/four-planet-log.csv) supplies 38 on 27 dates. Ten lack a printed zodiac sign, seven lack a unique complete date and seven share a date with an adopted value. The adopted place itself lies outside the 62. Repeated reductions share one date’s weight.

Try a unit primary radius and two values of the solar radius *k*. XII, p. 280 subtracts 575 from 3,990 Earth radii to obtain 3,415. The *Progymnasmata* uses 1,150 for the solar radius and 3,990 for Jupiter’s mean distance from Earth. The two trials put 575 or 1,150 over 3,990. Treating the latter distance as a primary radius is an assumption in both.

For a circular Sun, *S* = *k* exp(i *L*), where *L* is its mean longitude. At a measured longitude λ, the direction of the unit *P* is λ − arcsin[*k* sin(*L* − λ)]. Keep that *P* fixed. Move the solar center by *k* × 0.03584 along the solar apogee. The [displacement table](figures/jupiter-displacement.csv) separates the effect of changing the Sun’s direction at constant length and then changing its distance.

| Date | Mean Sun from perigee | Change at 575 / 3990 | Change at 1150 / 3990 |
| --- | ---: | ---: | ---: |
| June 12, 1591 | +174.52° | −16.55′ | −37.77′ |
| December 14, 1595 | −3.10° | +17.44′ | +35.46′ |
| December 12, 1596 | −4.02° | +17.38′ | +38.63′ |

On the last date, changing direction alone contributes just +0.69′ at the smaller scale. The remaining +16.69′ comes from distance. This explains why the observers singled out perigee. A calculation using [Longomontanus’s tables](planetary-checks.md#what-was-the-parallax-of-the-orb) changes the solar argument in a different construction.

![The change at fixed Jupiter reverses sign across seasons. After fitting the primary orbit the two 1596 forecasts lie much closer together.](figures/jupiter-orb.png)

## Predicting 1596 from six earlier years

The first calculation starts from the measured longitude. For a separate prediction, estimate the orbit using **only 1590–95**. The Sun follows Tycho’s year and apogee, with the epoch set by ten equinoxes of 1584–88. The planetary trial borrows the two small circles in the **Saturn** diagram of the *Progymnasmata*, where Tycho also cites the figures of a manuscript treatise by Copernicus on his hypotheses. Applying the 3-to-1 radii and rotation rule to Jupiter is a hypothesis of this study. No Jupiter constants are taken from that diagram.

Let *u* turn uniformly on a unit circle and *b* be a fixed vector. The larger small circle contributes *b* and the smaller contributes −conjugate(*b*) × *u*² / 3. They oppose each other at the apsides and reinforce at quadrature. Fit the direction on January 1, 1593 at local noon, angular speed, both components of *b* and optionally *k* by least squares on wrapped longitude differences. The paths are projected in the ecliptic. No inclination or extra diurnal correction is fitted.

| Primary path | Sun | Fitted *k* | 1590–95 RMS | 1596 RMS |
| --- | --- | ---: | ---: | ---: |
| Two small circles | Circular | 0.19243 | 8.55′ | 8.11′ |
| Two small circles | Eccentric | 0.19221 | 8.58′ | 9.19′ |
| Translated circle | Either | 0.18869 | 11.14′ | 28.00′ |

The fixed ratios give much larger 1596 root mean square differences, over 300′ for either scale. With the free ratio the differences cluster by season. Moving the 32 nominal noon entries together from six hours earlier to twelve hours later changes the eccentric trial’s 1596 RMS from 10.26′ to 7.34′. Moving just the 1596 times by six hours either way shifts individual predictions by up to 3.54′. These are sensitivity tests. No time was chosen to reduce a discrepancy.

For a translated circle, *P* = *u* + *b*. The eccentric term in *S* is a constant vector. Subtracting it from *b* cancels the change exactly, at **every** date. The two-circle trial couples the center to the rotating term and breaks that equality. The small difference between its forecasts depends on that coupling and the time conventions. The observations by themselves give no unique measurement of solar eccentricity.

[Model coefficients](figures/jupiter-models.csv) · [Individual forecasts](figures/jupiter-forecasts.csv) · [Nominal clock trials](figures/jupiter-clocks.csv)

## Reproduction

Use the [worksheet coordinates](../examples/jupiter-worksheets.csv) from XII, p. 43 and XIII, pp. 33–43 with the [calculation](../examples/jupiter_orb.py). Colons separate degrees, minutes and seconds. The hours are approximate local times from midnight on the Julian date, including representative times within observing runs. They locate the forecasts in time. The March elapsed-time calculation uses the stated fractions of an hour. The [tests](../tests/test_jupiter_orb.py) change the entire 1596 sample and check that the fitted elements stay fixed.

```sh
python examples/jupiter_orb.py downloads/tychonides.sqlite --plot
```
