# Can refraction conceal the parallax Tycho expected?

Tycho measured the bending of light himself. He watched Spica rise, compared the Sun at noon with the low Sun, and printed different corrections for Sun and stars. How much of the distance to Mars could be decided by the choice between those corrections?

**The choice can change the sign of the estimate.** On Tycho’s 152 distances from Mars to stars in 1582–83, using his stellar table on both bodies gives −37″. Using his solar table on Mars alone gives +120″. A correction built from his 41 Spica sights gives −34″. In every case the observed changes are closer to those predicted with 25″ of Mars parallax than with 286″. The observations have little power to distinguish 25″ from zero. In [the later campaign of 1587](#what-changed-in-1587) the choice can even reverse which trial fits better.

[Tycho’s system and the February experiment](tycho-mars.md) · [Reproduce the analysis](#reproduction) · [All individual directions](figures/optical/air-directions.csv)

![Vertical lift inferred from 41 observations of Spica compared with Tycho’s two tables and Bennett’s formula. In all seven displayed trials, the Mars residual is smaller at 25 arcseconds than at 286.](figures/optical/air-comparison.png)

At left the declination of Spica comes from Tycho’s own log. At right each pair of points uses the same 152 readings, with motion refitted on neighboring nights. The two numbers are trial **Mars** parallaxes. Tycho’s [December 1582 worksheet](mars-parallax-worksheets.md#december-2627-1582) gives about 286″. The 25″ trial asks whether a shift the size of [Flamsteed’s later recollection](diurnal-mars.md#what-did-flamsteed-claim) would stand out in Tycho’s data. Mars was at different distances in the two campaigns. Neither value is a measurement for every night.

## Read one angle first

Imagine a low Mars and a star high above it. The observer’s position makes Mars appear lower, opening the gap. The atmosphere raises the lower object more, closing the gap. The instrument records where the two rays finally arrive. A narrow gap alone cannot tell us how much each ray moved.

[Follow the two changes on March 10](refraction-checks.md#two-ways-to-ask-how-much-disappeared). If we knew how much the air bent each ray we could undo its effect. Tycho’s observers tried to find that out by watching stars at the heights Mars had occupied. A later observer could also [see the same star twice](refraction-checks.md#one-star-seen-twice) and check the bending without choosing a planetary distance.

## Where the ambiguity enters

For an object at altitude *h*, a first approximation to its apparent height above its geocentric position is

**lift = atmospheric refraction − horizontal parallax × cos(*h*).**

A single altitude supplies one difference. For example, increasing the assumed parallax by 170″ and adding 170″ × cos(*h*) to the object’s refraction leaves that lift unchanged. A free correction specific to Mars can therefore absorb a parallax. The issue is whether another measurement supports that correction.

On a Mars–star separation, bending changes **both** directions toward the local zenith. Parallax changes the direction of Mars relative to the distant star. The two verticals usually project differently onto the measured arc. These observations can separate the effects to the extent that their patterns differ across stars and hours. A single correction subtracted from the length of every arc would miss that geometry.

A camera records the direction the light has on arrival. One way to see atmospheric bending is to follow a disk near the horizon. The lower limb can be lifted farther than the upper one, compressing the vertical diameter. [Sampson and colleagues](https://pubmed.ncbi.nlm.nih.gov/19037355/) used a digital video camera and a digital SLR to measure sunset variability. Optical distortion inside a camera or telescope needs a separate calibration. Rotating the instrument changes the sensor direction of the vertical. A change that follows a sensor axis and one that follows the zenith are distinguishable with suitable repeated exposures.

## Six mornings with Spica

Start with the [original altitude and declination pairs](../examples/refraction-logs-spica.csv) from *Opera Omnia* XI, pp. 80–84. Use the log’s 8°57½′ south as the reference declination. Keep the [earlier selection](refraction-logs.md) with measured declination at 4° up to but excluding 18°, omitting the sight the log supersedes. Use the adopted pole height 55°54′28″ from that study. No clock, stellar ephemeris or solar distance enters.

Use the observed altitude and declination to find the bearing, then solve for the altitude at that bearing with the log’s reference declination. The difference is the vertical lift. For the empirical trial, average height and lift in the same five bands as the log study.

| Height band | Sights | Mornings represented | Mean height | Mean lift |
| --- | ---: | ---: | ---: | ---: |
| 4°–6° | 9 | 2 | 4.83° | 9.38′ |
| 6°–8° | 9 | 4 | 6.84° | 6.98′ |
| 8°–11° | 14 | 5 | 9.41° | 4.35′ |
| 11°–15° | 4 | 2 | 12.97° | 2.74′ |
| 15°–18° | 5 | 2 | 16.49° | 1.90′ |

[Individual lifts](figures/optical/air-spica.csv) · [Band means](figures/optical/air-bands.csv)

For a second check, predict the displacement **in declination**, the axis actually read. Subtract the mean residual of each morning separately to remove any constant error in that morning’s reference. The first error column below retains the original zero. The second tests the change during the morning. Both give root mean square differences.

| Correction | Original zero | Morning means removed |
| --- | ---: | ---: |
| None | 319.2″ | 107.0″ |
| Tycho’s stellar table | 67.9″ | 22.8″ |
| Tycho’s solar table | 297.6″ | 22.4″ |
| Spica log table | 20.5″ | 14.0″ |
| Five observed bands | 23.6″ | 13.9″ |
| Flamsteed | 34.9″ | 24.1″ |
| Bennett, standard air | 66.1″ | 20.3″ |

The [two Spica curves](figures/optical/air-spica-tests.csv) use the same material being checked. Their small errors measure internal consistency. The stellar and solar tables differ by a constant 4½′ in vertical lift at every whole degree from 1° to 20°. Removing a zero absorbs most of that difference. **The star follows the change with height much better than it determines the absolute zero.** With a free multiplier on the stellar table’s predicted declination change, the best value is 1.008, ranging from 0.933 to 1.082 when one morning is omitted. The later [comparison with a modern position of Spica](refraction-logs.md#main-results) uses a different reference declination. It is excluded from these calculations.

How well does a curve from **other** mornings work? [Leave each morning out in turn](refraction-checks.md#can-tychos-observations-predict-another-morning). The five-band error at the original zero rises from 23.6″ to 32.0″. Tycho’s measurements still predict the missing readings more closely overall than his printed stellar table. They travel less well to [Greenwich in 1859](refraction-checks.md#does-the-result-repeat).

## What did Newton actually correct?

Two arguments are easy to run together. On printed p. 21 of [*A Treatise of the System of the World*](https://pages.jh.edu/rrynasi1/spacetime/eprints/Newton1731A_Treatise_of_the_System_of_the_World.pdf), Newton gives Tycho a **lunar** distance of 56½ Earth radii. He argues that excess refraction assigned to the Moon increased its inferred parallax by about four or five minutes. On p. 27 he separately attributes to Flamsteed an upper limit of 25″ for **Mars** and 10″ for the **Sun**. The [published extract of Flamsteed’s November 1672 letter](https://upload.wikimedia.org/wikipedia/commons/b/b4/The_Philosophical_transactions_of_the_Royal_society_of_London%2C_from_their_commencement_in_1665%2C_in_the_year_1800_%28IA_philosophicaltra02royarich%29.pdf#page=42) already gives the 10″ solar limit. Its Mars bound is below 30″. The 25″ figure also occurs in [Flamsteed’s later account](diurnal-mars.md#what-did-flamsteed-claim).

Check Newton’s lunar arithmetic against the actual [table entries](../examples/refraction-tables.csv). A distance of 56½ Earth radii gives a horizontal parallax of 60.848′ by the inverse sine. Subtract 4½′ and take the reciprocal sine. This gives **61.01 Earth radii**, consistent with his estimate of 60 or 61. But at exactly 0° Tycho’s lunar, solar and stellar rows read **33′, 34′ and 30′**. The lunar excess there is **3′**. Subtracting that gives **59.43 Earth radii**. The familiar 4½′ is the solar excess at 1° through 20°. At 10° the lunar excess is 5¼′.

Newton’s broad description and a literal subtraction at the horizon give different numbers. Identifying the observations and altitudes behind the 56½ would be necessary to redo the lunar determination. Neither subtraction determines the Sun’s distance.

## The Sun enters twice

In [June 1589](refraction-solstice.md), the high noon Sun set the reference declination for the low Sun. At noon correct 57°35′30″ by adding the parallax at that height and subtracting the assumed noon refraction. Combine it with Tycho’s pole height of 55°54′45″. At the measured bearing of the low Sun, compute its altitude at that revised declination, subtract it from the quadrant reading, then add the low-altitude parallax.

On June 11 the first armillary sight at **7°** gives the following inferred refractions. Each row uses the same two instruments.

| Assumed solar horizontal parallax | Zero noon refraction | Noon refraction from Flamsteed | Noon refraction from Bennett |
| ---: | ---: | ---: | ---: |
| 0″ | 4′05″ | 4′42″ | 4′49″ |
| 10″ | 4′09″ | 4′45″ | 4′53″ |
| 180″ | 5′11″ | 5′48″ | 5′55″ |

With noon refraction set to zero, changing 10″ to 180″ at the low sight alone would add 169″. Recomputing noon as well leaves **62″**. Tycho’s printed solar table at 7° gives 12′45″ and his stellar table 8′15″. The surviving sight supplies neither figure directly.

The [132 reductions](figures/optical/air-june.csv) share 59 quadrant settings and two noons. For the 59 first declination sights, the median increase from 10″ to 180″ is 58.7″. Under the corresponding noon corrections the median differences from Flamsteed’s law move from −130″ to −75″ and those from Bennett’s from −161″ to −108″. **This comparison moves closer to both curves at the larger parallax.** Both still leave substantial offsets. A shared noon or armillary error would affect many rows. Keep the second sight and recorded azimuth separate. The 132 values cannot count as independent votes for either distance.

## Can the Mars observations carry 286 seconds?

Use [the neighboring-night calculation](mars-parallax-1583.md#from-the-log-alone). Approximate directions come from Tycho’s stars and the *Astronomia Danica*. A separate smooth motion for each block of nights comes from the readings. For each trial move Mars to the observer’s viewpoint, bend both rays separately, and measure their separation. Remove the fitted motion anew at each fixed parallax. The final three columns are RMS residuals in arcseconds of separation. The fitted horizontal parallax uses the original 60″ numerical step. Its error is the variation estimated by leaving out whole sessions.

| Treatment of the two rays | Fitted Mars parallax | RMS at 0″ | RMS at 25″ | RMS at 286″ |
| --- | ---: | ---: | ---: | ---: |
| No bending | −52″ ± 70″ | 75.6 | 77.4 | 123.7 |
| Tycho stars | −37″ ± 48″ | 67.0 | 68.6 | 115.3 |
| Spica log table | −32″ ± 40″ | 66.9 | 68.3 | 114.0 |
| Five observed Spica bands | −34″ ± 44″ | 66.1 | 67.6 | 114.1 |
| Flamsteed | −28″ ± 46″ | 66.7 | 68.0 | 113.2 |
| Bennett, standard air | −29″ ± 46″ | 66.4 | 67.7 | 113.1 |
| Midpoint on Mars | +42″ ± 55″ | 68.3 | 67.4 | 98.0 |
| Solar table on Mars | +120″ ± 69″ | 80.9 | 78.1 | 87.6 |

[All fits, including warm and cold air](figures/optical/air-mars.csv). Negative coefficients indicate a change in the opposite direction. They provide no physical distance. The errors omit persistent biases. The original log study uses a scatter adjusted for degrees of freedom. Here RMS divides by the number of readings.

The last two rows keep Tycho’s stellar rule on the stars and assign Mars half or all of the solar excess. They are sensitivity tests. The midpoint is motivated by [Longomontanus’s treatment of Venus](planetary-parallax-comparisons.md). No claim is made that Tycho or Flamsteed applied either rule to these observations. The solar rule already contains an assumed distance. A fit using it cannot independently confirm that distance.

The empirical curve joins the five means by straight lines and returns to Tycho’s stellar table at 3° and 19°. The separate [Spica table](../examples/refraction-logs-table.csv) converts the printed declination changes to vertical lift at 1° through 15°, joining the stellar table at 0° and 16°. Only **47 of the 152** separation corrections change between the stellar rule and the five-band curve at zero parallax. The other sights have no empirical replacement. Neither curve tells us the weather years earlier.

### The observations Tycho questioned

On [January 17, 1583](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Primus.pdf#page=571), Tycho explained his choice of the star in the lower Twin’s armpit. Mars was moving away from it. He wanted to compare evening with morning to reveal parallax. [The next evening at 6½ hours](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Primus.pdf#page=572), he questioned that particular series. The star was faint and the wind shook the instrument. The log gives 8°03′, 8°05′, 8°05½′ and 8°08′. It says two of those values recurred, without specifying how many times.

Omit only those four entries. Keep the brighter stars that evening and the other sessions for the same star. Rebuild the motion and the session errors. With Tycho’s stellar table, **−37.1″ ± 47.6″ becomes −37.6″ ± 65.4″**. With the five Spica bands, −33.7″ ± 44.3″ becomes −33.1″ ± 59.6″. The suspect series matters more here to the uncertainty than to the central estimate. The wider spread comes from repeating the fit with one session at a time omitted from the smaller sample.

The [152 readings](figures/optical/air-directions.csv) retain a `wind_warning` flag. The [full and reduced fits](figures/optical/air-mars.csv) appear together for each rule at altitude floor zero. This is our test of his warning. The log does not specify a numerical weight for the series.

### Above the end of Tycho’s table

Select on both unrefracted directions before changing the correction. With both at least 20° high, 97 readings remain eligible after rebuilding the blocks. Tycho’s stellar law ends there. It gives −20″ ± 70″, against +3″ ± 69″ with Bennett. With both at least 30° high, 65 readings in 17 sessions remain. The same two fits give **+52″ ± 57″ and +58″ ± 58″**. The change of sample matters. Neither high group measures 25″ precisely.

### Give refraction every advantage

First let the differential correction from Bennett have a free multiplier. After fitting the motion, the correlation of that correction with the parallax response is −0.18 in the full sample. At a fixed 25″ the multiplier is 1.06 and the RMS residual 67.7″. At 286″ the multiplier is 1.44 and the RMS residual 112.0″. These are linear trials on the projected separation change. The multiplier has no direct interpretation as a temperature.

Then give **each individual sight** its own choice of correction. Fix the weights that measure a parallax in the no-bending fit. They remove the constant, linear and where applicable quadratic terms of every motion block. For each trial parallax and each sight, multiply the observed minus predicted separation by its signed weight. Sum the smallest contributions and then the largest. This brackets every possible choice among the listed treatments, even changes from one reading to the next. A remaining displacement of zero would cancel this one weighted discrepancy.

| Assumed Mars parallax | Eight shared rules, including zero | Also allow solar and midpoint on Mars |
| ---: | ---: | ---: |
| 0″ | −123″ to +47″ | −126″ to +160″ |
| 25″ | −148″ to +22″ | −151″ to +135″ |
| 286″ | −409″ to −238″ | −412″ to −123″ |

[Multipliers and bounds](figures/optical/air-free.csv). **None of the allowed combinations cancels the full 286″ discrepancy.** These bounds describe the effect of changing corrections. They are not confidence intervals. A range spanning zero does not ensure a good fit to individual sights. A change of motion model, clocks, instrument offsets, star identifications or a different atmospheric law could move the bounds.

## What changed in 1587?

On March 10 Tycho’s observers [matched the altitude of Mars with Arcturus and measured Spica against Regulus](march-refraction.md). They explicitly sought the refraction affecting Mars. In a reconstruction with the Danish theory and the Sun at 1,150 Earth radii, parallax widens the Mars–Arcturus angle toward setting by **235″**. The atmosphere closes the gap by **222″** on average, leaving **13″** of widening. With a twentyfold distance the same rule gives a **208.5″ narrowing**. That is why [a small net change can coexist with a large difference between predictions](figures/refraction-checks.html). These are averages over ten settings. The following comparison asks what the whole campaign can distinguish.

On the morning following March 10 Tycho explicitly proposed testing whether Mars came as near as the Copernican hypothesis required. In that campaign the log used 3′55″ of parallax at an altitude of 39°, equivalent to about **302″ at the horizon**. Did his own observations of Spica, made the year before, change the answer?

Use [the same 31 distances](mars-parallax-1587.md#from-the-log-alone) from March 10, 12 and 13, fitting the motion of Mars separately against Regulus and Arcturus. Five observing sessions supply seven star and session combinations. The motion curves and one parallax use six coefficients. The last two columns give the RMS error in the individual separations after refitting the motion at each trial parallax.

| Correction | Fitted Mars parallax and session error | RMS at 25″ | RMS at 302″ |
| --- | ---: | ---: | ---: |
| None | −83″ ± 1,668″ | 65.3″ | 130.4″ |
| Tycho stars | +127″ ± 1,230″ | 67.9″ | 80.2″ |
| Spica log table | +90″ ± 362″ | 61.0″ | 86.3″ |
| Five observed Spica bands | +79″ ± 586″ | 58.4″ | 87.9″ |
| Flamsteed | +52″ ± 288″ | 51.9″ | 91.7″ |
| Bennett, standard air | +76″ ± 364″ | 53.8″ | 85.8″ |
| Midpoint on Mars | +272″ ± 1,211″ | 97.2″ | 62.7″ |
| Solar table on Mars | +417″ ± 1,190″ | 134.7″ | 72.8″ |

**The larger shift fits better in the last two rows.** All eight rules that treat Mars and the star alike favor the smaller trial. Giving Mars extra bending changes the result in the direction Tycho reported in 1588. Even the smallest session error here is larger than the 277″ gap between trials. The observations leave the choice sensitive to a few sessions and to the treatment of the two rays. [All ten fits](figures/optical/air-mars-1587.csv)

[Owen Gingerich, pp. 7–11](https://www.aspbooks.org/publications/342/003.pdf#page=7) attributes the result to a 5′ error in refraction. The specific contrast in our test is the 4½′ difference between the printed solar and stellar tables from 1° through 20°. Tycho also [observed Jupiter low in the sky in January 1587](refraction-logs.md#jupiter-mercury-and-the-northern-stars) and argued that refraction varied with the season. Our calculation uses neighboring nights to estimate motion. The March experiments establish what the observers tried to measure. We still lack the final corrections to **both** rays for each Mars sight and a direct explanation of the change in conclusion. In [December 1594](mars-scale-geometry.md#five-pairs-at-the-same-hour) the worksheet explicitly combines stellar refraction and mean solar parallax.

### Predicting observations left out of the fit

The residuals above measure agreement with the readings used to estimate motion. [Withholding a session](mars-sessions.md#why-the-answer-changes-in-1587) asks a different question. With the dated Danish proportions and equal weight per star block after allowing for error amplification, the printed stellar rule favors the shorter distance in 1587. Tycho’s measured Spica curve favors the longer distance. Only one independent difference per star remains in that calculation. In [1582–83](mars-sessions.md#the-ten-nights-with-observations-on-both-sides), the two stellar rules agree on the longer distance. Giving Mars the full solar excess reverses the ordinary RMS comparison for the interior groups alone.

## Apply the same tests to Flamsteed

Take the [same 30 Greenwich pointings](diurnal-mars.md#reading-both-campaigns-the-same-way) in 1679 and 1681. The six overnight intervals on each scale use motion and the ratio of Mars distance to mean solar distance from the Danish tables. These fits give **solar** horizontal parallax. The table tests whether Tycho’s corrections transfer to another instrument and site.

| Correction | Screw | Diagonals |
| --- | ---: | ---: |
| No bending | 18.9″ | 3.6″ |
| Tycho stars | 42.1″ | 26.7″ |
| Spica log table | 37.3″ | 21.9″ |
| Five observed Spica bands | 35.1″ | 19.7″ |
| Flamsteed | 21.0″ | 5.6″ |
| Bennett, standard air | 21.9″ | 6.5″ |
| Midpoint on Mars | 78.2″ | 62.8″ |
| Solar table on Mars | 114.4″ | 98.9″ |

The solar substitution is the one case here in which 180″ gives a smaller RMS residual than 10″ on both scales. Even then the RMS errors at 180″ are 154″ and 163″, compared with 18″ and 27″ at 10″ using Flamsteed’s rule. [All Greenwich residuals](figures/optical/air-greenwich.csv). A common atmospheric correction cannot account for the [different readings on the two scales of one pointing](optical-scale.md#what-changes-through-the-night).

## Reproduction

Run the [calculation](../examples/refraction_parallax.py) with NumPy, SciPy and Matplotlib. Omit `--figure` for just the nine CSV files.

```sh
python examples/refraction_parallax.py docs/figures/optical --figure
```

The historical inputs are the [printed tables](refraction-tables.md), the linked log selections and [Flamsteed’s table](../examples/flamsteed-refraction.csv). The modern comparison uses Bennett’s refraction formula at 1010 hPa and 10 °C, 1000 hPa and 20 °C, and 1030 hPa and −10 °C. These are assumed atmospheric conditions. No radar range, modern planetary ephemeris or modern position of Spica enters this experiment. Use [the observation protocol](optical-baseline.md) for independent measurements of the shift and the local atmosphere.
