# Did the same position survive publication?

**All 3,904 La Palma positions recur at full coordinate precision.** That conclusion survives a check of both coordinates jointly, including the 52 pairs of records whose shortened clock readings cannot distinguish them. The labels on those clocks present a different problem. This study extends the [observing program comparisons](modern-research.md).

[Printed fields](#which-digits-survive) · [Motion between transits](#how-far-did-the-planet-move) · [Washington residuals](#what-do-the-extra-washington-fields-mean) · [Brightness](#when-does-a-position-carry-a-magnitude) · [Mars scale](#which-micrometer-settings-matter)

## Which digits survive?

The [JPL optical format](https://ssd.jpl.nasa.gov/dat/planets/optical_format.txt) stores right ascension to 0.001 second of time and declination to 0.01 arcsecond. Its geocentric entries here have equinox code 0, the true equator and equinox of date. We compare signed values at those steps, wrapping right ascension at 24 hours. A missing or uncertain component stays blank. Matching uses program, site, target and recorded epoch before any coordinate comparison. [Candidate list with both coordinates and field status](figures/modern-followup-publications.csv)

**La Palma.** Drop the sixth decimal of each [Carlsberg I/256](https://cdsarc.cds.unistra.fr/viz-bin/cat/I/256) Julian day. There are 3,800 unique matches to JPL. Both coordinates agree in every one. At 52 additional epochs each publication has two entries. Comparing unordered pairs of positions, counting repetitions, gives 104 further agreements. Ten of those groups contain different sixth-place clock values. We retain both identities in each group. [Repeated clock entries](figures/modern-followup-duplicates.csv)

The dropped digit represents up to 0.7776 second. Carlsberg specifies TT while JPL’s general specification says UT. Searching instead for the same target 50–70 seconds later in Carlsberg gives no candidates. This is a check of sensitivity to the labels, without assuming an exact time conversion. The numerical clock agreement cannot identify the physical time scale. JPL’s La Palma records carry station code 9501, different from the 9001 listed in the general specification. The file identification supplies the site.

**Tokyo.** The [PMC88 I/188](https://cdsarc.cds.unistra.fr/viz-bin/cat/I/188) UT1 epochs exceed the JPL numbers by 0 to 0.864 second, one JPL clock step. Within that tolerance all 342 JPL entries have a single candidate. All 342 right ascensions and 340 signed declinations match. The remaining two Mars declinations in JPL lack a reliable sign near zero degrees. Their PMC88 counterparts are −0°17′55.34″ and +0°36′13.54″. We preserve the sign qualification in JPL.

**Washington.** The W2 file includes Black Birch. Restricting both USNO files to Washington is essential. Among 350 JPL 6b/6c fields with zero seconds treated as placeholders, 331 have the same component missing within one clock step. Widening the screen to the same target and day at Washington gives 337 unique omissions and one day with two candidates, one of which omits the component. The remaining **12** have no counterpart there. All 12 are declinations. The [earlier day screen](modern-research.md#shared-transits-and-printed-precision) included both sites.

The clock screen also recovers all 360 previously linked Mars candidates. Among these, equality is much rarer than at Tokyo. JPL’s catalog code 995 denotes FK5 and the [USNO solar system tables](https://arxiv.org/pdf/1605.09780#page=61) use a Hipparcos reduction. The differences include any effects of the reduction itself.

| Publications | Paired RA fields | Exactly equal | Median JPL minus USNO (time) | Paired declinations | Exactly equal | Median JPL minus USNO (angle) |
|---|---:|---:|---:|---:|---:|---:|
| 6b and W1 | 130 | 27 | −0.001 s | 102 | 4 | −0.02″ |
| 6c and W2 | 198 | 3 | −0.007 s | 202 | 0 | −0.18″ |

![Cumulative differences for the 360 Washington candidates. Both components span a wider range in 6c and W2 than in 6b and W1.](figures/modern-followup-publications.png)

## How far did the planet move?

At Washington, 29 Mars transits have identical encoded UT in the 6a and 9-inch files. Both programs give limb codes 0/0 and leave the catalog code blank. The 28 complete pairs have median separation **0.797″**. For different sites we take candidates within six hours for Washington and Herstmonceux, three hours for Bordeaux and La Palma. Windows cross midnight. Each record must be the sole candidate of its partner in both directions. We retain all competing records in the [instrument comparison](figures/modern-followup-instruments.csv).

Convert the right ascension difference to eastward angle at the mean declination and combine with the northward difference in quadrature. For a motion estimate, take the nearest complete position on each side of the first observation, between half a day and four days away, in that same program with unchanged limb codes. Carry the first position to the second time using the slope between the two neighbors. A second trial uses a quadratic through all three positions with the actual intervals.

| First and second program | Target | Complete unique pairs | With neighbors | Before motion | Linear | Quadratic |
|---|---|---:|---:|---:|---:|---:|
| Washington 6a and Herstmonceux | Mars | 34 | 20 | 160.91″ | 4.09″ | 0.76″ |
| Bordeaux and La Palma | Neptune | 60 | 23 | 3.85″ | 0.34″ | 0.39″ |
| Bordeaux and La Palma | Uranus | 54 | 27 | 6.16″ | 0.44″ | 0.43″ |
| Bordeaux and La Palma | Pluto | 4 | 1 | 2.96″ | 0.32″ | 0.31″ |

The last three columns give medians on the same rows with neighbors. Titan and Iapetus have 17 and three complete pairs with unadjusted medians of 7.54″ and 9.69″. We leave their orbital motion about Saturn unmodeled.

![Initial and adjusted separations, with logarithmic vertical scales. The two motion estimates differ particularly for Mars.](figures/modern-followup-instruments.png)

Withholding the central position and drawing a straight line through the neighbors misses it by a median 47.81″ for Mars, 1.28″ for Neptune and 1.28″ for Uranus. Over the shorter interval between sites, shifting the assumed La Palma time back 60 seconds changes the linear medians to 0.36″ for Neptune and 0.39″ for Uranus. The motion and time assumptions matter at the scale of these comparisons.

Herstmonceux gives catalog code 991 (FK4) and Mars limb pairs 6/6 or 2/6 in the complete comparisons. Bordeaux gives 3/3 with no catalog code. La Palma gives 888 (ICRF) with blank limb fields. The [JPL format](https://ssd.jpl.nasa.gov/dat/planets/optical_format.txt) identifies these reference catalogs but gives no common correction history. Interpreting the separations as instrument errors would require those histories and an independent motion model.

## What do the extra Washington fields mean?

The JPL specification points to [O’Handley, Technical Report 32-1296, §IV and Fig. A-3](https://ntrs.nasa.gov/api/citations/19690001351/downloads/19690001351.pdf#page=20). His modified card places USNO Mercury observed-minus-computed differences in columns 44–49 and 61–65, under code U001. The 832 populated pairs here have **U005**, with 352 rows in 1975 and 480 in 1976 across eight targets. Neither description specifies a numerical unit for these U005 residuals.

Seven of nine zero right ascension differences occur alongside zero seconds digits in the position. The corresponding count for declination is 114 of 144. This coincidence warrants caution in treating zero as an exact ephemeris match. The [field comparison](figures/modern-followup-washington.csv) retains the native integers. It assigns neither a scale nor an interpretation to the zeros.

## When does a position carry a magnitude?

We compare reported and missing magnitudes within each program. To group by approximate separation from the Sun, use a circular solar path with longitude zero on March 20, period 365.25 days and tilt 23.44°. Take the angle between the modeled solar direction and the recorded position. This coarse seasonal model needs no new ephemeris. The phase angle at a satellite would require distances as well.

![Reported fractions and median magnitudes at Carlsberg for Callisto and Titan by modeled solar separation and in Tokyo for Mars by applied phase correction.](figures/modern-followup-photometry.png)

For Callisto the fraction reported rises from 49/96 at 90°–120° to 114/179 at 150°–180°. The median brightens from 6.33 to 5.67. Shifting the model by five days either way keeps the outer-bin median between 5.66 and 5.71. Titan’s median changes only from 8.52 to 8.47 and its highest reporting fraction comes in the middle bin. Coverage and reported brightness can change together, but the observations alone cannot establish why a magnitude is absent.

For Tokyo Mars, the plotted quantity is the length of the published phase correction, with the right ascension term projected by 15 cos δ. The 79 positions supply 76 magnitudes. Even the smallest correction bin includes 11 values, with median −1.08 and median published magnitude difference +0.59. The corrections are already applied. They supply a measure of the positional adjustment, with no unique conversion to phase angle.

The [full grouping](figures/modern-followup-photometry.csv) retains program, target number where applicable, coordinate origin and a second count excluding quality marks. Read one model shift at a time. All 16 Geographos positions remain topocentric. Even for Uranus and Neptune in both programs we keep magnitudes separate because the records used here establish no common photometric zero point.

## Which micrometer settings matter?

Repeat the [2003 Mars reduction](modern-research.md#mars-and-the-micrometer) with each setting in turn omitted, recomputing both mean clocks, the baseline, the motion and the angular scale. The full estimate is 38.159 million miles. Omitting one of 12 calibration settings gives 38.142–38.176 million. Omitting one of 11 late settings gives **37.570–38.847 million**. These ranges describe sensitivity to individual settings. They exclude errors shared across a whole series. The 2001 experiment supplies a single scale. [All 43 omissions and the original calculation](figures/modern-followup-calibration.csv)

![The range of Mars distances obtained by omitting one calibration setting is much narrower than for the early, late or following-evening settings.](figures/modern-followup-calibration.png)

## Reproduce

The [calculation](../examples/modern_followup.py) reads the SQLite catalog. The [plots](../examples/modern_followup_figures.py) read its six CSV outputs. Both scripts accept `--output DIRECTORY`. [Numerical tests](../tests/test_modern_followup.py) · [Frame shifts and Las Cumbres exposure counts](modern-research.md)

```sh
python examples/modern_followup.py downloads/tychonides.sqlite
python examples/modern_followup_figures.py
python -m unittest tests.test_modern_followup
```
