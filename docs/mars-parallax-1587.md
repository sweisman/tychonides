# The parallax of Mars in the distances of 1587

**In plain terms.** If Mars were as near as the Copernican hypothesis puts it,
it would shift by several arcminutes against the stars between rising and
setting. A note in Tycho’s log of 1587 proposes that test. On
two nights in 1587 Tycho measured Mars against the stars from evening to
morning. This study asks what shift those measurements show. They do not
settle it: three whole sessions of measurements are offset by one to four
arcminutes, as much as the shift he sought. The readings by themselves supply
the motion of Mars for one of the two nights. The 31 distances that then
enter give 127″, uncertain by 1,230″ from one session to the next. The
[plain-language guide](plain-language.md) explains the terms.

Select a star to follow the measured distance from evening through dawn. The explorer displays the raw angular separation and the same reading after removing Mars’s calculated motion. [February 23](mars-explorer.html?view=parallax&night=1587-02-23) · [March 10](mars-explorer.html?view=parallax&night=1587-03-10)

On two nights around the opposition of March 1587, Tycho measured the distance
of Mars from fixed stars with Mars low in the east, near the meridian, and low
in the west. A parallax pushes a planet toward the horizon, so it would change
those distances through the night. A note after the morning session of
March 10 says that these observations, compared with those of the preceding
evening, can serve “in investigating the parallax of ♂”, to “make a test
whether it is so near the earth as the Copernican hypothesis would have it”
(*Opera Omnia* XI, p. 187). The log applies a parallax of 3′ 55″ to Mars
at its meridian altitude of 39° at this opposition, which is 302″ at the
horizon. This study first asks the readings alone, with the motion of Mars
taken from the same star on neighboring nights and no modern ephemeris. It
then computes every distance of the two nights from the JPL DE441 ephemeris
and modern star positions and asks what parallax the measured distances show.
DE441 gives a horizontal parallax of 13″.

A second 13″ occurs in the [March 10 reconstruction with Tycho’s stellar table](refraction-checks.md#what-the-instrument-actually-read). It is the average widening of the Mars–Arcturus angle after parallax and refraction act together. The numerical match is coincidental. The two calculations ask different questions.

![Horizontal parallax of Mars from the readings alone, with the Tychonic theory’s path, and with the motion from DE441](figures/mars-parallax-log.png)

Each row is one way of supplying the motion of Mars between sessions. A dot is
an estimate that uses no modern ephemeris, and its bar is the change when
whole sessions are left out in turn. The open square takes the motion from
DE441, and its bar is the formal standard error. The dashed line is the
parallax in the log and the solid line the parallax of DE441. The first two
bars of 1587 run past both edges of the panel.

![Measured minus computed distance against the parallax factor of each distance](figures/mars-parallax-1587.png)

The second figure takes the motion from DE441. Each point is one distance. The horizontal axis is the fraction of the
horizontal parallax by which a parallax would lengthen that distance. The
vertical axis is the measured distance minus the distance computed without
parallax. Both are taken from the mean for the same star on the same night. A
parallax puts the points on a line through the center whose slope is the
parallax.

[Using Tycho’s measured bending of starlight](refraction-parallax.md#what-changed-in-1587) gives +79″ with a 586″ session error for the same 31 distances. The larger trial of 302″ fits better than 25″ when Mars alone receives half or all of the solar table’s excess over the stellar one. The log leaves the treatment of the two rays open.

The [comparison with Flamsteed](diurnal-mars.md) tests four of these five star intervals with a later refraction table. The second Regulus session crosses midnight and falls outside that comparison.

## Main results

- **The readings alone do not fix the parallax.** Only the night of March 10
  has neighboring nights with the same stars and a clock whose origin the page
  fixes. The heart of Leo on March 10, 12, and 13 and Arcturus on March 10 and
  12 give 127″ from 31 distances. Leaving out one session at a time moves that
  value by a standard error of 1,230″. The two stars by themselves give 463″
  and 62″. [From the log alone](#from-the-log-alone)
- **February 23 has no neighboring night.** The nearest evening with one of
  its stars and a fixed clock is February 27, four days later, and the rule
  allows three.
- **The Tychonic theory’s path gives the value that DE441 gives.** With Mars
  following the path of Longomontanus’s theory and one constant for each star
  on each night, the 48 distances give 20″ ± 41″. The same distances and
  refractions with the motion from DE441 give 22″ ± 41″. Leaving out sessions
  moves the theory’s value by 284″.
- **The pairs disagree.** A star measured in two sessions of one night gives a
  parallax by itself. The five pairs give −312″, 289″, 259″, 47″, and 28″. Their
  mean is 62″ with a standard error of 108″.
- **Two pairs match the log and two match DE441.** The heart and the tail of
  Leo on March 10 give 289″ and 259″, close to the 302″ in the log. Spica and
  Arcturus on the same night give 47″ and 28″, close to the 13″ of DE441. The
  third star in the wing of Virgo on February 23 gives a parallax of the opposite
  sign.
- **All distances together favor the small parallax.** Fitted with one free
  offset for each star on each night, the 48 distances give −13″ ± 33″. The
  scatter about each star’s nightly mean is 59″ with the DE441 parallax and 107″
  with the log’s. The pairs differ by far more than that formal error, so it
  understates the uncertainty.
- **The method could show 5′ and could not show 13″.** The most favorable pair
  changes its distance by 0.91 of the horizontal parallax. A parallax of 302″
  would move it by 4½′, and one of 13″ by 12″. Three whole sessions stand 1¼′
  to 4¼′ from the computed distances.
- **Refraction is as large as the signal.** Between sessions, refraction
  changes the five distances by 26″ to 185″. With Tycho’s table of
  refractions for the fixed stars from the *Progymnasmata*, which ends at an altitude of 20°, the fit
  gives 22″ ± 41″.

## From the log alone

The log also records [two experiments to find the refraction of Mars](march-refraction.md). Arcturus reached the height Mars had occupied earlier. Spica and Regulus supplied an angle the observers proposed correcting. The reconstruction follows these checks separately so that the reader can distinguish what they proposed from the atmospheric assumptions used below.

The method and its rules are those of the
[campaign of 1582 and 1583](mars-parallax-1583.md#from-the-log-alone), fixed
before any result was read. A star’s nights form a block while no more than
three days pass between them. In a block the distance follows a line or a
parabola in time, and one horizontal parallax is shared. The stars come from
Tycho’s catalog, and the approximate places of Mars and the Sun from
[Longomontanus’s Tychonic theory](longomontanus-mars.md).

The pages of 1587 give [11 neighboring distances](../examples/mars-parallax-log-neighbors.csv):
eight of the heart of Leo and three of Arcturus on the evenings of March 12
and 13. With 20 of the selected distances of March 10 they make the 31 that
enter. A neighboring distance here needs a date marked evening or after
noon, which fixes the origin of its clock. Morning entries on other nights are
left out, because these pages do not say which date a morning carries.

| Estimate or case | Distances | Blocks | Implied parallax | Standard error | Session error |
| --- | ---: | ---: | ---: | ---: | ---: |
| Readings alone | 31 | 2 | 127″ | 40″ | 1,230″ |
| No refraction | 31 | 2 | −83″ | 37″ | |
| Modern refraction | 31 | 2 | 76″ | 34″ | |
| Every clock 10 minutes earlier | 31 | 2 | 97″ | 46″ | |
| Every clock 10 minutes later | 31 | 2 | 166″ | 36″ | |
| Mars placed half a degree farther east | 31 | 2 | 132″ | 41″ | |
| Theory’s path, a line or parabola for each block | 31 | 2 | 133″ | 41″ | 1,214″ |
| Theory’s path, a constant for each night and star | 48 | 9 | 20″ | 41″ | 284″ |

| Star | Nights | Sessions | Distances | Curve | Parallax from the block alone |
| --- | --- | ---: | ---: | --- | ---: |
| Heart of Leo | March 10, 12, 13 | 4 | 15 | parabola | 463″ ± 81″ |
| Arcturus | March 10, 12 | 3 | 16 | line | 62″ ± 24″ |

Counting each star in each session, the fit has seven session means and six
unknowns. The value therefore rests on single sessions, and the session error
measures that. Refraction alone moves the result from −83″ to 127″, because Mars was
followed toward its setting on March 10.
[Every estimate and case](figures/mars-parallax-log-summary.csv) · [Block file](figures/mars-parallax-log-blocks.csv) · [Each distance](figures/mars-parallax-log-readings.csv)

In the trial with a Keplerian orbit and a known parallax, the readings alone
return a parallax 7″ to 9″ below the one put in. With modern refraction in the
trial sky and Tycho’s table in the fit, a parallax of zero comes back as
48″. With reading errors of 60″ and session errors of 30″ the estimate
scatters by 53″, and a parallax of 148″ is detected in 80 percent of trials.
[Trial file](figures/mars-parallax-log-trial.csv)

### What does each star contribute?

[Withhold one session at a time](mars-sessions.md#why-the-answer-changes-in-1587). The three predictions between known dates reduce to two independent differences after estimating motion. Regulus and Arcturus favor opposite distances with Tycho’s stellar table. Correcting for the unequal sensitivity of the predictions to reading errors makes the comparison depend on whether we use that table or his own Spica observations.

## Beside a modern ephemeris

The sections that follow take the motion of Mars from DE441 and the stars from
a modern catalog, with one free offset for each star on each night.

## Pairs of sessions

The explorer follows each session mean back to its timed readings. Select a star and refraction model to compare the remaining shift with the projected parallax at the historical and DE441 distances. [February 23 session comparison](mars-explorer.html?view=sessions&night=1587-02-23) · [March 10 session comparisons](mars-explorer.html?view=sessions&night=1587-03-10)

Each row compares the mean distance of one star in two sessions. The motion of
Mars and the change of refraction come from the computation. The implied
parallax is what remains, divided by the change of the parallax factor.

| Night | Star | Sessions | Measured change | Motion of Mars | Refraction | Parallax, DE441 | Parallax, log | Implied parallax |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| February 23 | Third star in the wing of Virgo | Evening to setting | 374″ | 457″ | 185″ | 11″ | 260″ | −312″ |
| March 10 | Heart of Leo | Evening to meridian | −354″ | −294″ | 97″ | −7″ | −165″ | 289″ |
| March 10 | Tail of Leo | Evening to setting | −416″ | −354″ | 26″ | −5″ | −103″ | 259″ |
| March 10 | Spica | Meridian to setting | 350″ | 297″ | 33″ | 6″ | 131″ | 47″ |
| March 10 | Arcturus | Evening to setting | 243″ | 356″ | −139″ | 12″ | 276″ | 28″ |

The stars are Regulus, Denebola, Spica, Arcturus, and Gamma Virginis. A second
star of the wing, Eta Virginis, and three further sessions have distances in
one session only. They enter the fit and add nothing to it.
[Every distance](figures/mars-parallax-1587-readings.csv) and
[every pair](figures/mars-parallax-1587-pairs.csv) are published.

## The fit

The readings alone give 127″, with a session error of 1,230″
([cases](#from-the-log-alone)). The table below takes the motion from DE441.

| Case | Distances | Implied parallax | Standard error |
| --- | ---: | ---: | ---: |
| Both nights | 48 | −13″ | 33″ |
| February 23 | 14 | −312″ | 22″ |
| March 10 | 34 | 88″ | 23″ |
| Without the third star in the wing of Virgo | 41 | 88″ | 21″ |
| Every clock 10 minutes earlier | 48 | −42″ | 40″ |
| Every clock 10 minutes later | 48 | 12″ | 30″ |
| Clocks toward setting 10 minutes later | 48 | −8″ | 34″ |
| Cold air, −10 °C and 1030 hPa | 48 | −9″ | 36″ |
| Refractions from Tycho’s table for the fixed stars | 48 | 22″ | 41″ |
| Mean of the five pairs | | 62″ | 108″ |

The standard errors assume independent errors of one size. The disagreement
between pairs shows errors shared by a whole session, so the last row is the
fairer measure. [Summary file](figures/mars-parallax-1587-summary.csv)

## Clocks

The explorer applies the offset inferred from each supported session to its individual reading times. The evening and setting sessions on February 23 have five and one altitude readings respectively. On March 10, the Regulus and Spica intervals each include a meridian session without a timing estimate. Their printed-time results and the evidence from the other session remain available. [February 23 clock comparison](mars-explorer.html?view=sessions&night=1587-02-23&clock=altitudes) · [March 10 clock comparisons](mars-explorer.html?view=sessions&night=1587-03-10&clock=altitudes)

The printed hours are taken as apparent solar time at Uraniborg. The log
records the altitude of Mars beside most distances, which tests the clock
against the computed altitude. That altitude includes Bennett refraction at 10 °C and 1010 hPa. Selecting another prescription for the Mars–star distance in the explorer retains these session clock estimates.

| Night | Session | Altitudes | Recorded − computed | Clock behind by |
| --- | --- | ---: | ---: | ---: |
| February 23 | Evening | 5 | +11.7′ | 1.4 min |
| February 23 | Toward setting | 1 | −86.4′ | 10.9 min |
| March 10 | Evening | 8 | +4.9′ | 0.6 min |
| March 10 | Toward setting | 17 | −36.5′ | 4.4 min |

The log agrees about the first night. Its entry ends with a note that the
clock ran 9½ minutes slow by the following noon (p. 182). The fit moves by
25″ to 30″ for a shift of ten minutes. On March 10 the log gives the meridian
altitude of Mars as 39° 40¾′ (p. 186). The computation gives 39° 40′.
[Clock file](figures/mars-parallax-1587-clocks.csv)

## Distances that stand apart

- **The third star in the wing of Virgo, toward setting.** On February 23 the
  log gives 4° 45¾′ and 4° 45⅓′ where the computation gives 4° 49¾′. On March 10
  it gives 10° 11′ against 10° 23′. The evening distances from the same star
  agree within 1¼′. Neither parallax nor refraction changes these distances by
  more than 30″.
- **The heart of Leo near the meridian on March 10.** The three distances are
  2½′ shorter than computed. The same star near the meridian on February 23
  agrees within 15″. The log calls the meridian observations of March 10 very
  good.

The edition prints all of these values as the catalog has them. The study
keeps them.

## Limits

- **Two nights.** The log marks these two nights as parallax observations.
  [The 108 other distances](../examples/mars-parallax-excluded.csv) on pages
  181 to 187 fall on other nights, lack a single complete date, or use a star
  that the log does not identify. The campaign of 1582 and 1583 has
  [its own study](mars-parallax-1583.md).
- **Rules.** The selection rules were fixed before any distance was computed.
  The grouping of the fit and the list of cases were settled after a first
  look at the residuals, so every case is shown.
- **The log’s parallax.** The 302″ is the value the log applies in a reduction
  at this opposition. This page does not reconstruct how Tycho derived it.
- **Refraction.** Modern refraction uses one standard air for both nights. The
  air of those nights is not known.
- **Computation.** Star places use the proper motions of the modern catalog
  and the IAU 1976 precession. Annual aberration is applied to Mars and the
  stars. Nutation and the flattening of the Earth are left out. Their effect on
  a distance is below 1″.
- **The log alone.** The three-day rule and the rule for clock origins were
  fixed before the result. A [separate trial with February 21 and 27](optical-scale.md#the-missing-neighboring-night-in-1587)
  gives a negative fit under all three extensions. The theory of Longomontanus was printed
  in 1622 and supplies approximate directions only in the first estimate.

## Inputs and reproduction

The [selection script](../examples/mars_parallax_select.py) reads
[Tychonides 1.4.6](https://github.com/sweisman/tychonides/releases/tag/tychonides-1.4.6)
and writes the [selected distances](../examples/mars-parallax-readings.csv)
with their clocks, recorded altitudes, and catalog identities. All 48
distances, clocks, and altitudes were compared with the text of the edition,
*Opera Omnia* XI pp. 181 to 187, and agree with it. The
[star file](../examples/mars-parallax-stars.csv) holds the positions and
proper motions of the six stars from SIMBAD. The
[ephemeris script](../examples/mars_parallax_ephemeris.py) caches the
[JPL Horizons positions](../examples/mars-parallax-ephemeris.csv): astrometric
right ascension, declination, and distance of Mars from the center of the
Earth. The [analysis script](../examples/mars_parallax_1587.py) then runs
offline and writes the tables and the figure. The log’s parallax comes from the
[inputs of the parallax study](../examples/parallax-inputs.csv), and its
refractions from the [refraction study](refraction-tables.md).

```sh
python examples/mars_parallax_select.py downloads/tychonides.sqlite
python examples/mars_parallax_ephemeris.py
python examples/mars_parallax_1587.py --output docs/figures
```

The estimate from the log alone has its own
[selection script](../examples/mars_parallax_log_select.py) and
[analysis script](../examples/mars_parallax_log.py), which state the rules
and serve both campaigns.

```sh
python examples/mars_parallax_log_select.py downloads/tychonides.sqlite
python examples/mars_parallax_log.py --output docs/figures --figure
```

The equation of time follows Meeus, *Astronomical Algorithms* (1998). Modern
refraction is Bennett’s formula at 10 °C and 1010 hPa. Tests regenerate the
tables from the committed inputs, check the input files against the catalog,
recover a parallax placed in the distances, and compare the computed meridian
altitude with the log.
