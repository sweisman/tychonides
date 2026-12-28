# What could an observer resolve against the Moon and stars?

How could Tycho tell whether a missing quarter degree came from his tables or the air? Could Grimaldi see the day a lunar marking turned back? The same problem runs through these records. A measured angle, an inferred position and a repeated account can look equally precise on the page. The following comparisons keep the steps separate.

[The Moon’s place](#the-moons-place) · [Eclipses and a disappearing star](#eclipses-and-a-disappearing-star) · [Dates of return](#dates-of-return) · [The new star and the comet](#the-new-star-and-the-comet) · [Three stellar catalogs](#three-stellar-catalogs) · [Reproduction](#reproduction)

## The Moon’s place

### Where did 14′30″ go?

In Tycho’s *Thesaurus Observationum* (Opera Omnia XI, p. 157), the investigation covers August 4–5. The specific meridian example after the August 5 material explicitly gives **August 4, 1587 at 9 p.m.** The upper and lower limbs stood at 15°20′ and 14°47′. Their difference is 33′ and their midpoint 15°03½′.

| Step in Tycho’s reduction | Result |
| --- | ---: |
| Subtract the maximum refraction he allows, 5′ | 14°58½′ |
| Subtract that height from the equator’s 34°05½′ | 19°07′ |
| Subtract the declination magnitude from 23°18′ at the stated ecliptic place | 4°11′ |
| Subtract this apparent latitude from 4°58′ | 47′ |
| Compare the Prutenic 61′30″ in the vertical circle with that parallax in latitude | **14′30″** |

The earlier latitude, explicitly north, is 4°16′ before accounting for refraction. The unsigned declinations are treated as southern magnitudes in the displayed subtraction. Tycho regards the altitude and latitude parallaxes as nearly equal here. These are assumptions of this reduction. The unresolved expressions in the catalog remain as recorded.

[Changing one term at a time](figures/sky-latitude.csv) gives the same balance with a table parallax of 47′, a true latitude of 5°12′30″, or refraction of 19′30″. Tycho himself considers roughly 20′ excessive and questions the limiting latitude. The arithmetic supplies one constraint on the three terms. See [Lunar parallax](moon-parallax.md).

### Two ways through Longomontanus’s example

*Astronomia Danica*, pp. 251–255 and the following examples, compares a geometric solution with a tabular one. On August 17, 1587 the observed place at Uraniborg is given as Gemini 26°21½′, already adjusted for the fixed stars. The first example gives 19h25m after noon. The secondary hypothesis gives 19h15m. Both print the same mean lunar longitude from the Sun, 9 signs 25°12′06″, and lunar anomaly, 1 sign 15°37′21″. Compare at those shared arguments without resolving the ten-minute difference.

For two included sides *a*, *b* and angle *C*, take *x* = *a* − *b* cos *C* and *y* = *b* sin *C*. The opposite side is √(*x*² + *y*²) and the angle opposite *b* is atan2(*y*, *x*). [Each triangle](figures/sky-triangles.csv) starts with the author’s displayed inputs, so rounding in one step does not propagate into the next. The computed angles KDE, DCE and BEC differ from the stated values by +3.23″, +0.13″ and −0.22″.

| Route | Subtractive terms | Total |
| --- | --- | ---: |
| First hypothesis, printed components | 3°29′16″ + 41′25″ + 29′35″ | 4°40′16″ |
| Table at the same arguments | 3°29′16″ + (9°20′15″ − 8°38′50″) + 29′35″ | 4°40′16″ |
| Secondary hypothesis | 4°10′41″ + 29′36″ | 4°40′17″ |

The first pair of terms sums to 4°10′41″, 6′ below the intermediate 4°16′41″ printed in the geometric account. The final total agrees with the components. In the first route 90°54′22″ − 4°40′16″ + 7′13″ for the equinox gives Gemini 26°21′19″, 1″ short of the stated 26°21⅓′. The secondary route gives 91°01′35″ − 4°40′17″ = 86°21′18″, 1″ short of its stated ending. The two calculated places fall **11″ and 12″** below the adjusted observation. Longomontanus identifies Tycho’s observations as a foundation of his hypothesis. Nothing here establishes that this observation was held out.

His Copenhagen example of February 12, 1608 uses the upper horn at Aldebaran. The sequence of [calculated and apparent longitudes](figures/sky-examples.csv) is particularly clear in degrees from Aries.

| Proper orbit | Ecliptic reduction | True ecliptic place | Apparent horn at Aldebaran |
| --- | --- | --- | --- |
| 57°10′20″ + 8′09″ + 7°25′28″ = 64°43′57″ | → add 2′38″ → | 64°46′35″ | → subtract 30′15″ → 64°16′20″ |

The first and last columns differ by 27′37″, close to the reported 27⅔′ after rounding the true place. The ecliptic correction takes the difference beyond 30′. The observed conjunction concerns the horn, so the calculation carries the author’s interpretation of that point. See also [Tycho’s lunar inequalities](lunar-inequalities.md).

### The distance columns

Longomontanus constructs his table from the angle at the center of the Earth on [p. 276](https://archive.org/details/astronomiadanica00long/page/n291/mode/1up). How does the parallax change as the Moon moves farther away? If *h* is the true altitude and *d* the geocentric distance in Earth radii, the parallax in the vertical circle is atan2(cos *h*, *d* − sin *h*). This is the angle between the two lines of sight before resolving it along longitude and latitude. The comparison covers all **837 lunar and 93 solar** entries in *Astronomia Danica*, pp. 279–281. The three panels repeat 30° and 60°. The [solar column](distance-scale.md#the-table-of-parallaxes-and-the-extremes) uses *d* = 1,288.

![Lunar parallax curves by distance, and a grid of printed minus computed angles including the Sun. Differences above three arcseconds in magnitude share the end colors.](figures/sky-geometry.png)

| Distance | Sun | 52 | 53 | 54 | 55 | 56 | 57 | 58 | 59 | 60 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Within 1″ out of 93 | 86 | 84 | 82 | 83 | 74 | 82 | 60 | 68 | 68 | 61 |

The spike near the right edge comes from [p. 281](https://archive.org/details/astronomiadanica00long/page/n296/mode/1up). For the Moon at 52 Earth radii and 89° altitude, the table gives **10′9″**. The triangle gives 1′10.58″. The printed value exceeds it by **538.42″**, the largest difference in the table. The next largest is +62.54″ at 58° and 58 radii.

The new translation proposes about 1′11″ at 89°, within 0.42″ of the calculation. It also proposes 5′52″ for the printed 6′52″ at 85° in the same column and 11″ for the Sun’s 16″ at 86°. The [full comparison](figures/sky-parallax.csv) keeps all three alternatives separate. The figure and counts use the print.

## Eclipses and a disappearing star

### A digit measures a diameter

Riccioli divides the diameter into twelve digits and discusses the obscured arc. In *Almagestum Novum* I, p. 367, Herwart proposes connecting an eclipse before Augustus’s death with a report by Paulus of Fossombrone of twelve points near noon at Rome on February 15, year 17. Riccioli returns to the case in chapter XX on total and annular eclipses, item 5. He disputes the chronology and attributes the latter claim to calculation. With his stated solar and lunar diameters of 32′08″ and 31′20″ even a central alignment covers at most **11.70 digits of width** and **95.08% of area**. A 24″ ring would remain on either side. The report supplies no measured chord.

For the [illustrated scale](figures/sky-digits.csv), give the disks equal apparent radii. If *d* digits of diameter are covered, put *z* = 1 − *d*/12. The obscured rim fraction is acos(*z*)/π and area fraction is 2[acos(*z*) − *z*√(1 − *z*²)]/π. At six digits these are 33.3% and 39.1%. At twelve the rims coincide and the arc column gives the limiting value on approach. A brightness measurement would also need an intensity profile. The predictions below have no inferred arc or area.

![Equal disks covering three, six and nine digits, the changing gap to Aldebaran, and required combined lift at Tübingen under two skyline assumptions.](figures/sky-contacts.png)

[Follow Kepler’s calculation from the arc to the covered width](eclipse-digits.md) and check the methods behind Tycho’s thirteen numerical summaries. In two solar cases the log and the summary give different extents.

### Aldebaran in the Moon’s glare

In Augsburg on January 16, 1570 (*Thesaurus*, X, pp. 23–24), Tycho suspected the Moon was already moving clear of Aldebaran while the star remained invisible. He timed the increasing gaps by the altitude of Regulus. Using his pole height φ = 48°15′ and declination δ = 13°46′, solve cos *H* = (sin *h* − sin φ sin δ)/(cos φ cos δ). Add the signed hour angle to 146°11′, subtract the Sun’s 308°34′, wrap to a circle and count four minutes per degree. This holds the Sun’s right ascension fixed.

| Regulus | Rising branch, apparent time after noon | Evidence |
| --- | --- | --- |
| 7°15′ | 6h52.3m | Star unseen in glare |
| 9°25′ | 7h05.5m | Clear gap of one-third of the illuminated width |
| 17°30′ | 7h54.4m | Gap of one illuminated width |

The [setting branch](figures/sky-occultation.csv) reverses the sequence. The rising branch reproduces the latter two printed times within half a minute. The first clear gap puts emergence **before about 7h05½m** on this reduction. The preceding 13.3 minutes separate reports. Glare prevents the earlier one from bounding the start. The strip diagram uses relative widths, with no assumed lunar phase, skyline correction or extrapolation to contact. Compare [Eclipse contacts](eclipse-contact-times.md).

### A clock shift at the horizon

[Mästlin’s report](maestlin-eclipse.md) concerns Tübingen, July 7, 1590 Julian. The [paired lunar contacts](eclipse-shadow.md#the-eclipses-timed-in-tychos-logs) end in 1588. **No matching eclipse, contact and site** allow an inferred time shift to be transferred between these series. A shadow width cannot be recovered by joining them.

The lower panel instead varies the trial time across the [existing airless elevation grid](../examples/maestlin-eclipse-ephemeris.csv) for July 17 Gregorian. At each time the required combined lift in arcminutes is 120 + sum of skyline heights − offset of the opposite limb above center − sum of airless center heights. For two level horizons and centers it ranges from **138.75′ to 158.40′**. Raising the combined skyline by 30′ adds 30′. Reading an upper limb 16′ above center removes 16′. These are [illustrative sensitivities](figures/sky-horizons.csv), with no measured skyline or clock error supplied. For the Moon’s reported *almost* two degrees each value is an upper endpoint with an unspecified shortfall.

## Dates of return

### How often does an eclipse appear in Riccioli’s list?

Riccioli discusses the annual counts given by Longomontanus, Kepler and Tycho. His collection from several ephemerides (*Almagestum Novum* I, pp. 389–392) allows a different count, the number of predictions a reader would actually find under each year.

The [event list](figures/sky-eclipses.csv) uses the literal date and body, including years with only visibility statements. There are **502 distinct contexts**. Of 364 extent entries (229 lunar and 135 solar), 348 give numerical values. Fourteen give a total designation and two carry crosses. There are 394 numerical clock entries. The clock heading counts apparent hours from noon, without specifying a phase. The meridian varies with the ephemeris.

One lunar prediction reads March 21, **2494**. It stays in the file and falls outside the count for 1485–1700. The remaining 501 comprise 255 lunar and 246 solar predictions. September 22, 1699 carries a doubtful day. Count that entry in the year and break the solar interval sequence there.

| Listed eclipses in a year | None | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Years out of 216 | 28 | 44 | 55 | 23 | 53 | 12 | 1 |

The year with six entries, 1620, has four solar and two lunar. In the expressly Gregorian portion beginning in 1582, the median interval between successive dates for the same body is **177 days** for both the Sun (209 intervals from 29 to 1,045 days) and the Moon (182 from 148 to 856 days). Earlier calendar assignments are unspecified. The long gaps, especially in the early part of the list, matter. A year with no entry or few entries cannot establish either a worldwide minimum or the number visible at one station.

![Annual counts of lunar and solar predictions and the dates of the 38 selected lunar libration forecasts, with agreement, later limits and the unpaired case distinguished.](figures/sky-returns.png)

[Which eclipses were visible at the town of the ephemeris?](eclipse-return.md) The worldwide and local calculations separate Riccioli’s six entries for 1620 into four solar eclipses outside the town’s view and two visible lunar eclipses.

### How early was Hevelius?

In *Astronomia Reformata* III, chapter XVI, Riccioli tests Hevelius’s table against Grimaldi’s observations. The table predicts the greatest withdrawal from the limb of the marking that Hevelius calls *Palus Mæotis* and Riccioli calls *Mare Crisium*. Hevelius’s 1,212 monthly entries supply **longitudes**. Only the comparison in prose gives the dates used here. The [intervals and evidence](figures/sky-limits.csv) retain the link to each monthly argument, including **two** forecasts in July 1652.

| Forecast year | Reports supporting the date | Later limit | No comparison |
| --- | ---: | ---: | ---: |
| 1651 | 2 | 1 | 0 |
| 1652 | 8 | 1 | 1 |
| 1653 | 1 | 8 | 0 |
| 1654 | 2 | 5 | 0 |
| 1655 | 2 | 4 | 0 |
| 1656 | 1 | 2 | 0 |

Riccioli selected these comparisons. Of 38 forecasts, 16 receive support, 21 place the limit later and the second July 1652 forecast lacks a comparison. No report in this selection puts the limit earlier. Ten entries explicitly use the opposite spot *Grimaldus*, sometimes alongside *Crisium*. A mark that hardly moves for three or four days can support an interval without identifying its maximum. “Supports” includes his tentative agreements. In the file, `~` means approximately, `>` later than, `>=` no earlier than, and `?` no judgment. Blank months contribute no evidence.

The later reports include more than a uniform one-day lag. For February 8–9, 1653 the mark was still withdrawing on the 10th. For March 8 before noon the comparison gives the 11th. For July 29, 1656 it points beyond August 1. Treating each lower bound as an exact delay would understate some differences.

### Could parallax alone move the extreme?

The [dated study](lunar-withdrawal.md) tests the 38 forecasts against lunar geometry and 148 statements from the observing register. [Explore each interval](figures/withdrawal-curves.html).

[Move one landmark and compare the days of maximum withdrawal](figures/sky-libration.html). In question 9 on lunar markings in *Almagestum Novum* I, Riccioli considers parallax, latitude and distance. The explorer separates these effects in an illustrative 27-day cycle. An orthographic projection gives a point’s gap from the limb as 1 − √(1 − *z*²) in disk radii, where *z* is the dot product of its surface normal with the direction toward the observer.

With a longitude amplitude of 5°, zero latitude amplitude and a fixed distance of 56 Earth radii, changing the site angle from 0° to 65° moves the maximum gap from 16.75% to 17.62% of the radius, on day zero in each case. Vary distance by four radii in quadrature at that second site and the peak shifts to day −0.06. At the central site, adding a 4° latitude oscillation instead puts the maximum on day **+1.06**.

In the **Parallax alone** preset both orbital amplitudes are zero. Distance varies from 52 to 60 radii. The varying site correction produces a peak on day −6.75 but a total gap change of only **0.112 percentage points**. This shows why a date by itself cannot measure amplitude. At those distances the absolute site deflection cannot exceed asin(1/*d*), about 1.10° to 0.95°. The illustrative phases, feature coordinates and fixed observing geometry have no dated tie to Grimaldi’s observing sessions. The comparisons constrain some dates without isolating the cause.

## The new star and the comet

### A visual history of the star of 1572

Tycho’s *Progymnasmata*, pp. 300–301, moves from planetary comparisons to fixed-star classes. The account on pp. 486–487 returns to the same apparition with broader seasonal comparisons and apparent size. The fifteen recorded class entries across the book include repetitions. The [timeline](figures/sky-fading.csv) groups relevant references by class in the two discussions. A class can be mentioned more than once even in the earlier passage.

| Interval | Tycho’s comparison | Color in his account |
| --- | --- | --- |
| November–December 1572 | Venus, then nearly Jupiter | Whitish and bright |
| January 1573 | Between Jupiter and the brightest first-class stars | Becoming yellowish |
| February–March | First class | Reddish around the beginning of spring |
| April–May | Second | Leaden pale by May |
| July–August | Third, like larger stars in Cassiopeia | Pale |
| October–November | Fourth, like the nearby eleventh star in November | Pale |
| End of 1573 and January 1574 | Barely exceeded fifth | Becoming duller |
| February, then March | [Sixth](../resources/catalog/search.html?source=brahe-progymnasmata-erara&id=assertion-sbrahe-progymnasmata-erara-d4ce733313a374c743fc), then lost to view | Dimming |

Colors describe broad transitions. The chart marks the intervals of stated resemblance, leaving June and September open. The classes give an order without equal steps in light output.

![Intervals when the new star resembled each of six classes, followed by differences of the six printed comet distances between Louvain and Hven.](figures/sky-stars.png)

### Did the comet take the same path at two sites?

Riccioli’s *Almagestum Novum* II, Tycho’s seventh argument, §XXIII, compares Cornelius Gemma’s radius measurements in Louvain with distances attributed to Tycho on Hven. The paired values are a later report. In particular, Riccioli disputes the attribution to Tycho on November 16 and explicitly notes the missing observing hours for Gemma.

| 1577 | Reference | Tycho | Gemma | Gemma − Tycho |
| --- | --- | ---: | ---: | ---: |
| November 16 | Bright star of Aquila | 18°00′ | 17°50½′ | −9½′ |
| November 21 | Aquila | 10°34′ | 10°40′ | +6′ |
| November 28 | Mouth of Pegasus | 12°40′ | 12°45′ | +5′ |
| November 30 | Pegasus | 10°20′ | 10°25′ | +5′ |
| December 1 | Pegasus | 9°14′ | 9°15′ | +1′ |
| December 31 | Pegasus | 13°48′ | 14°00′ | +12′ |

The [date and star-group comparison](figures/sky-comet.csv) against the [selected log distances](comet-1577.md) finds November 21 Vulture readings of 645′ and 646′ against 634′ here. On December 31 the selected Pegasus readings are 736′ to 745′ for Scheat, a different designation from the mouth. No row in this subset can be joined securely as the same measurement. The other four dates have no such candidate in the subset. Same-day differences include potential motion between observations and cannot yield a two-site parallax without the missing time and identity information.

### What did a fraction of a minute mean?

The [42 precision entries](figures/sky-precision.csv) for the new star include 41 page references and a printed erratum. The file classifies the statements by their role in the surrounding argument. For example, half a minute on p. 384 describes a discrepancy between solutions. On pp. 388 and 396 it expresses confidence in a position. On p. 425 a quarter minute compares a hypothetical parallax with the star’s apparent size. On p. 614 changing sights and subdivisions changes the claimed achievable precision. The phrase about a quarter there retains its unresolved reference.

The [six determinations](figures/sky-nova.csv) on pp. 373–380 lie **2.37″ to 20.08″** from the adopted place in the local tangent plane, using Δlongitude × cos(adopted latitude) and Δlatitude. The circle shows the scale of 30″. The solutions share distances and reference stars. Their spread describes internal agreement and cannot certify absolute accuracy. See [The new star](new-star.md).

![The six positions compared with a 30 arcsecond circle, a change of sign in the Kassel result, Spica under different rates and the Hydra offset under alternate Cancer identifications.](figures/sky-comparisons.png)

[Test the 20″ claim against the individual Augsburg readings](new-star-precision.md). At the stated pole height the 20 combinations of upper and lower readings give differences ranging from −40″ to +55″.

### Kassel’s pole height changes the sign

In *Almagestum Novum* II, the discussion of the Landgrave’s observations, §II, the upper culmination on December 26 is 79°30′. The lower one on December 29 is 23°02½′ or 23°03′. Riccioli contrasts pole heights of 51°16′ and 51°18′. The first gives distances from the pole of 28°14′ and 28°13½′ with the first lower reading.

Ignoring refraction and linearizing the altitude correction as parallax times cos *h*, divide 2φ − *h*₁ − *h*₂ by cos *h*₁ + cos *h*₂. This gives **−0.45′ or −0.91′** at the first pole height and **+3.17′ or +2.72′** at the second. [Adding the 51°19′ alternative](figures/sky-kassel.csv) gives +4.99′ or +4.54′. The sign reversal shows the dependence on the assumed pole. These are formal residuals from reused observations. Compare the [Kassel reconstruction](new-star.md#kassel-and-the-other-observers).

## Three stellar catalogs

### Spica and ten years of motion

In X, p. 53 Tycho gives Spica a declination magnitude of 8°57½′ against Copernicus’s 8°40′ in 1525. His rounded difference of 18′ over 52 years corresponds in the prose to 48′ of longitude. The parallel calculation uses 17½′ and 46′. Adding 46′ to Libra 17°21′ gives **18°07′** for 1577, exactly 15′ beyond the separate 17°52′ in the note. The adjacent 32′ would give 17°53′ if applied to the same starting place. Preserve the one-minute distinction.

The Landgrave’s Libra 17°57′, reported ten years earlier, is 10′ below 18°07′ and 5′ above 17°52′. At [51″ per year](precession.md) ten years would add 8½′, changing the differences to −1½′ and +13½′. That rate comes from a different historical interval. [Other rates](figures/sky-spica.csv) show the sensitivity to this assumption. The request to check whether two observations agree more often follows two pole-star heights. Its application to Spica is uncertain.

### Did the alignments persist?

In *Astronomia Reformata* IV, chapter II, Riccioli lists Cancer’s southern claw and its leader, the bright leading star in Hydra’s head and the bright star of Canis Minor. His criterion is visual. The four identities are not all secured by the catalog labels.

Take Cancer’s southern arm as a possible claw and Procyon as the other endpoint. For their unit vectors *A*, *B* and a Hydra candidate *C*, the signed offset is asin(((*A* × *B*) · *C*) / |*A* × *B*|). With the preceding head star, the direction is **+6.65°** in each 1600 catalog and **+6.74°** in Riccioli’s 1700 catalog. Substituting the bend or following tip of the claw yields +7.04° and +5.00°. These are the five cases in the figure.

The preceding head star is class five, a doubtful match for a bright leader. Two fourth-class head alternatives extend the [15 conditional comparisons](figures/sky-alignment.csv) down to +2.30°. Changing identity matters more here than changing epoch. No quartet or numerical tolerance for “nearly” can be inferred from the smallest offset.

### Which catalog did Riccioli carry forward?

The [complete crosswalk](stellar-crosswalk.md) extends the selection below to every printed entry, distinguishes 713 strict links from 59 candidates and tests local corrections on 524 shared targets. [Explore all 1,470 entries](figures/crosswalk-catalogs.html).

[Explore the three catalogs on one map](figures/sky-atlas.html) or [download the candidate positions](figures/sky-stars.csv). In the introduction to the 1700 catalog (*Astronomia Reformata*, tables pp. 109–122), Riccioli describes repeated local determinations with Grimaldi, Tychonic and Rudolphine positions corrected against nearby stars, an ancient group and a separate rule for navigators’ constellations. These source groups differ from visual magnitude classes. The 1,451 adopted fixed-star class entries are kept separate from 18 alternatives.

Starting with the [two 1600 catalogs](longomontanus-stars.md), select **87 candidate descriptions in 22 constellations** by names, anatomy and sequence. The map links the earlier ordinal and Riccioli’s description to the three sets of records. The two extra Cancer alternatives in the download lack a paired ordinal. The sample favors distinctive descriptions and excludes many generic or ambiguous names. Positional differences played no part in choosing matches.

* The median Riccioli minus Tycho change is **+83.0′** in longitude for 87 pairs and **−0.17′** in latitude for 86. One Tycho latitude is unresolved. One Longomontanus row lacks coordinates.
* As a scale comparison, 83 of the 87 longitude changes lie within 10′ of 1°24′27″, the century shift Riccioli gives for the navigators’ stars. The 10′ window is descriptive. The explorer can apply the uniform shift to both earlier catalogs.
* Regulus, Spica, Arcturus and Procyon advance by 81.53′, 83.78′, 84.95′ and 81.95′. Sirius advances by **689.28′** using Cancer 20°04′47″ on p. 119. Orion 6 advances by 683′ relative to Tycho but 84′ relative to Longomontanus. Both discrepancies stay visible.
* All three visual classes agree in 83 cases. In Antinous 1 Riccioli agrees only with Tycho, in Pegasus 6 and Andromeda 17 only with Longomontanus. In Orion 40 Riccioli gives class five against class three in both earlier catalogs.

These exceptions distinguish printed versions worth comparing. Shared calibration, uncertain identities and mixed sources prevent attributing the whole catalog to a single predecessor.

## Reproduction

Use the [catalog download](../resources/catalog/README.md) and the [editions and source guide](sources.md). The [analysis script](../examples/sky_measurements.py) reads SQLite in read-only mode. The parallax [panel layout](../examples/sky_parallax_cells.csv) uses the edition’s printed rows with angles expressed in arcseconds. The script checks the complete multiset for each page and distance against the catalog. This recovers the layout without assigning individual row identities by numerical agreement. [Additional stellar candidates](../examples/sky_star_candidates.csv) supplement the named examples in the script.

For catalog 1.4.13 the script applies the [five reviewed records on p. 281](../examples/danica-edition-readings.csv) by identifier, column, role and reading. It also accepts the revised catalog values directly. The `conjectural` flag marks the one alternative that the editor qualifies as approximate. See the [audit of the printed readings](catalog-record-audits.md#danica-and-the-new-translation).

The dated libration judgments and reported comet pairs are taken from the cited arguments. *Almagestum Novum* II supplies comparative testimony. These are research comparisons, with no new independent observations implied. The figures and tables also reuse the [paired stellar positions](../examples/stellar-catalog-places.csv), [new-star determinations](../examples/new-star-places.csv), [comet distances](../examples/comet-1577-distances.csv) and the Tübingen grid linked above.

```sh
python examples/sky_measurements.py downloads/tychonides.sqlite --plot
python -m unittest tests.test_sky_measurements
```

The script writes the CSVs under `docs/figures`. Use `--output DIRECTORY` for a separate copy. The plot option requires Matplotlib and NumPy and also builds the stellar explorer. The lunar explorer includes its own projection and sampling code. Both interactive views run locally. With Chromium installed, `ATLAS_BROWSER=1 python -m unittest tests.test_sky_views` checks the published controls and layouts at desktop and phone widths.
