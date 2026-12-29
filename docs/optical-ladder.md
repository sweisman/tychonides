# Where did the factor of twenty come from?

Tycho wanted a distance in Earth radii. Flamsteed reported an upper limit for an angle. Newton needed a distance to calculate other quantities. We can put their numbers on one scale while keeping those three kinds of evidence separate.

**A Sun exactly twenty times as distant as Tycho’s mean Sun would have a horizontal parallax of 8.968″.** The optical result of 8.790″ from the Eros campaign implies a factor of 20.405. The difference between those two angles is only 0.178″. Distinguishing Tycho’s 179.36″ from either one is a much easier angular test.

[Build the solar system](observation-lab.html#scale) · [Angles and distances](figures/optical/optical-distances.csv) · [Compare the planets individually](planet-scales.md)

## A triangle anyone can check

Imagine looking from the Sun toward Earth. The angle from Earth’s center to its limb is the horizontal parallax of the Sun. In the right triangle to the tangent point the opposite side is one Earth radius. Divide 1 by the sine of that angle to get the distance in Earth radii. For small angles in arcseconds the answer is very nearly 206,265 divided by the angle. The calculation below uses the sine.

| Source or trial | Solar parallax | Implied Earth radii | Multiple of 1,150 |
| --- | ---: | ---: | ---: |
| Copernicus as taken over by Tycho | 180.62″ | 1,142 | 0.99 |
| Tycho’s mean scale | 179.36″ | 1,150 | 1.00 |
| Longomontanus | 160.14″ | 1,288 | 1.12 |
| Flamsteed, 1672 | at most 10″ | at least 20,626 | at least 17.94, rounded |
| Cassini, conventional value for 1672 | 9.5″ | 21,712 | 18.88 |
| Newton, first edition | about 20″ | 10,313 | 8.97 |
| Newton, third edition | 10.5″ | 19,644 | 17.08 |
| Encke, transits of Venus | 8.5776″ | 24,047 | 20.91 |
| Hinks, Eros | 8.806″ | 23,423 | 20.37 |
| Spencer Jones, Eros | 8.790″ | 23,466 | 20.41 |

The first three rows start with radii. The others convert published angular values. Rounded distances do not increase the accuracy of a source. A comparison across centuries also assumes the same convention for the Earth radius and the solar distance.

## Which choices rested on observations?

**Tycho and Longomontanus.** Tycho names Copernicus and lunar eclipses on p. 97 of the *Progymnasmata*. His later mean of 1,150 and Longomontanus’s 1,288 are separate choices. In a [worked solar altitude](distance-scale.md), Longomontanus applies 2′ 26″, very close to Tycho’s table. His own distance would give about 2′ 11″. The number a book recommends and the number used on a worksheet can differ.

**Mars, 1672.** [Flamsteed’s letter](https://doi.org/10.1098/rstl.1672.0056) gives less than 30″ for Mars and at most 10″ for the Sun. His later 25″ for Mars implies a solar parallax of about 10″ if the distance of Mars was 0.40 of the mean Sun distance. The relationship is sine of solar parallax = distance ratio × sine of Mars parallax. A ratio of 0.35 would give 8.75″. These are illustrations. The [Derby records](diurnal-mars.md#what-did-flamsteed-claim) leave the actual interpolation, star identities and ratio open. The separate [Paris and Cayenne reduction](optical-program.md#paris-and-cayenne-in-1672) gives a trial Mars parallax of 25.38″ from a 15″ difference. Reaching a solar parallax of 9.5″ would require a ratio near 0.374. The 9.5″ entry is the retrospective value in [Moore and Rees, table 2.2](https://assets.cambridge.org/97805218/99352/excerpt/9780521899352_excerpt.pdf#page=6). It has not been independently recovered here from both stations.

**Newton’s choice.** Compare editions of *Principia*, Book III, Proposition VIII, using [I. Bernard Cohen’s guide, chapter 8, especially pp. 228–231](https://pages.jh.edu/rrynasi1/PrincipleOfRelativity/Literature/Newton/Newton1999ThePrincipia.MathematicalPrinciplesOfNaturalPhilosophy.Cohen%2BEtAl.pdf#page=123). In the first edition Newton discussed the lack of agreement, acknowledged smaller estimates and preferred a larger Earth diameter as seen from the Sun partly because it agreed better with his proposed rule about weights. His solar parallax of about 20″ puts the Sun **closer** than Flamsteed’s limit permits. He later dropped that rule. The third edition’s 10″ 30‴ means ten seconds and thirty sixtieths of a second, or 10.5″. The nearby first-edition discussion of preferring 10″ or 9″ for Saturn concerns Saturn’s apparent semidiameter as seen from the Sun.

That is a documented example of a theoretical preference entering a numerical choice. A result computed with the chosen distance cannot independently verify that distance. The chronology also matters. The small solar estimate in Flamsteed’s 1672 letter predates the first *Principia* of 1687. Neither of Newton’s values is the exact twentyfold trial.

**Transits of Venus.** Comparing durations across sites depends on the projected paths, the speed of Venus across the Sun, clock rates and the observers’ definitions of contact. [Five stations in 1769](optical-program.md#five-clocks-in-1769) give ten differences sharing only five clocks. [Moore and Rees](https://assets.cambridge.org/97805218/99352/excerpt/9780521899352_excerpt.pdf#page=6) list 8.82″ for Euler and 8.50″ for Lalande from the 1769 transit, and 8.754″ for Airy and 8.884″ for Stone from 1874. Reanalyses of one transit reuse evidence. The spread is visible even without choosing a preferred result.

**Eros.** The [Paris Observatory account](https://eros2019.imcce.fr/parallaxe.html) reports 8.806″ ± 0.004″ from the 1900–01 campaign and 8.790″ ± 0.001″ from the 1930–31 campaign. The difference of 0.016″ exceeds either quoted uncertainty considered alone. The asteroid’s angular position was measured against stars. Turning it into a solar distance requires the station geometry, stellar standards, plate calibration and an orbit giving the relevant ratio. The [stellar standards check](optical-program.md#what-can-the-later-instruments-check) addresses one link. This table converts historical optical results. Reproducing either campaign would require the underlying plates and reductions.

## Can the equation of time supply a separate check?

Tycho’s observers had to relate clock time to the Sun’s apparent motion. [His full equation and the obliquity term alone](equation-of-time.md#what-would-two-successive-noons-tell-us) predict different intervals between successive local noons. We can test the shape of the correction even if the clock is gaining a fixed number of seconds each day.

Take three noon readings separated by the same number of days. Subtract the first interval from the second. In symbols the answer is **last − 2 × middle + first**. A constant clock offset and a fixed gain per calendar day cancel. A change of rate, a reset or a change in the observed solar limb survives. A clock whose rate error is proportional to actual elapsed time also scales the small difference.

Using the same [1587 daily predictions](figures/optical/solar-noons.csv) in both calculations, compare two adjacent intervals of each length. The full and obliquity-only calculations share the same solar path. The latter is a deliberate trial.

| Days in each interval | Median absolute difference between predictions | Largest absolute difference |
| --- | ---: | ---: |
| 1 | 3.45 s | 30.78 s |
| 7 | 22.66 s | 76.29 s |
| 15 | 24.96 s | 85.20 s |
| 30 | 97.51 s | 189.30 s |

For August 26, September 25 and October 25, 1587, Julian dates, the second thirty-day interval exceeds the first by 385.11 seconds with the full table and 195.81 with obliquity alone. The windows overlap heavily. Small daily changes also depend on interpolation between rounded entries. These are predictions for planning a test.

**What survives in Flamsteed?** The [49 complete pairs](figures/optical/greenwich-clocks.csv) occupy [20 dated groups](figures/optical/solar-clock-dates.csv). Only July 8–10, 1678, supplies three consecutive date labels. The listed changes from clock to corrected time on those dates are +2, +2 and 0 seconds. Those are adjustments. They do not give three independently timed noon crossings. Recover the observing limb, raw passage times, independent rate and any clock resets before attempting the historical test. Applying a solar table to set the clock, then using the corrected times to confirm the table, would introduce the answer.

The test distinguishes two proposed time corrections. A rotation described in different reference frames can give the same apparent Sun. The clock test alone cannot determine the absolute distance scale or which body physically rotates.

[All 1,358 windows](figures/optical/noon-intervals.csv) · [Reproducible calculations](../examples/observational_checks.py). Run `python examples/observational_checks.py downloads/tychonides.sqlite docs/figures/optical` with the analysis dependencies and release 1.4.15. Only optical and historical inputs enter these tests.
