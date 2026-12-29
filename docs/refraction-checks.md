# How much of the shift came from the air?

Tycho’s observers wanted to know how close Mars came to Earth. On [March 10, 1587](march-refraction.md#the-comparison-at-the-same-height) they waited until Arcturus reached much the same height that Mars had occupied earlier. Then they measured the angle between Arcturus and another star. **Why spend precious observing time on two stars when the question was about Mars?**

Imagine Mars low in the sky with a bright star well above it. Compared with a view from Earth’s center, an observer on the surface sees nearby Mars lower. That can widen the gap. Air makes both objects look higher. If it lifts Mars more, it can narrow the gap again. The instrument gives one angle. It cannot tell the observer which part of that angle came from the air.

Two distant stars offer a way to check. Their own separation should scarcely change in a few hours. Watch what happens as one approaches the horizon. A change in the gap can reveal how much the air bent the light, provided the instrument itself stayed steady. Tycho’s choice of **height** gives his experiment its force.

[Tycho’s letters](tycho-mars.md#what-tycho-concluded-about-mars) put Mars beyond the Sun at opposition in 1584 and nearer in 1588. He described readings to 15″ or 30″. That explains why a shift of several arcminutes seemed worth pursuing. Even a very repeatable measurement can carry the same error from the air every time. And multiplying both distances by twenty preserves which body comes nearer.

[Move through ten sights](figures/refraction-checks.html) · [Try Tycho’s measurements](#can-tychos-observations-predict-another-morning) · [Check Flamsteed](#what-did-flamsteeds-calculators-change) · [Work a star pair by hand](#one-star-seen-twice)

## Two ways to ask how much disappeared

Take the ten angles from Mars to Arcturus toward dawn. Keep the directions from the [Danish theory](mars-sessions.md#how-the-test-works) fixed. Start each calculation at Earth’s center without air. Use Tycho’s stellar table for **both** objects. A plus sign widens the gap. There are 60 arcseconds (″) in one arcminute (′).

![On Tycho’s scale parallax widens the gap by 235.3 arcseconds and air narrows it by 222.3. At twenty times the distance the changes are plus 11.8 and minus 220.3.](figures/optical/march-shifts.svg)

**How far from the starting angle does Mars finish?** On Tycho’s scale, with the Sun at 1,150 Earth radii, the average change is **+235.3″ − 222.3″ = +13.0″**. Most of the widening disappears. The table raises Mars by about 249″ vertically. Only about 222″ of that lift acts along the sloping arc to Arcturus.

**What if the distances were twenty times greater?** Moving the observer now widens the gap by only 11.8″. The rays still pass through nearly the same air. The result is **+11.8″ − 220.3″ = −208.5″**. The two predictions finish **221.5″ apart**. The slight difference in bending comes from the different altitudes of Mars as seen from Uraniborg.

The distinction has a practical consequence. If an observer could establish the starting angle and the bending independently, the two distances would give quite different readings. If the observer only knew the final angle, more bending could compensate for a nearer Mars. **An error in the correction can pass into the inferred distance.** A large correction can be accurate. What matters is how well the observer knows it.

### What the instrument actually read

The mean recorded separation is **35°48′39.5″**. The mean starting angle in the calculation is **35°58′25.2″**. The two predictions are **35°58′38.2″** and **35°54′56.7″**. Both are too wide by several arcminutes. The starting positions, the clock and instrument errors also enter that comparison. The [test using neighboring nights](mars-sessions.md#why-the-answer-changes-in-1587) takes a different route to the starting angle. Regulus and Arcturus then favor different distances.

There is a second cancellation in the average. On Tycho’s scale the calculated change goes from **+101.3″** on the first sight to **−86.1″** on the last. Six angles widen and four narrow. The smallest absolute change is 25.0″. **No individual change was as small as the 13″ mean.** That mean is a calculated change in separation. It cannot be read as a measurement of the horizontal parallax of Mars.

[Step through the sights](figures/refraction-checks.html?sight=1&law=Tycho) or compare the [ten readings and both predictions](figures/optical/march-shifts.csv). Change the atmospheric rule while keeping the times, directions and readings fixed.

| Rule applied to both rays | Net at 1,150 | Net at 23,000 | Difference between predictions |
| --- | ---: | ---: | ---: |
| No bending | +235.3″ | +11.8″ | 223.5″ |
| Tycho’s stellar table | +13.0″ | −208.5″ | 221.5″ |
| Tycho’s measured Spica bands | +66.9″ | −154.9″ | 221.8″ |
| Flamsteed’s table | +75.1″ | −147.2″ | 222.3″ |
| Bennett, standard air | +45.6″ | −176.5″ | 222.1″ |

These are ten sights of one pair. Changing the rule can have a larger effect when the test depends on the **change between sessions**, especially when different stars or heights enter. [The whole campaign](refraction-parallax.md#what-changed-in-1587) tests that question.

## Can Tycho’s observations predict another morning?

In 1586 Tycho’s observers measured Spica to find a correction for Mercury. They also [reported trouble leveling the armillae](refraction-logs.md). Their six mornings offer a test before any planet enters the calculation.

Set aside one whole morning. Use the other five to make a curve of how far the air lifted Spica at different heights. Predict the readings on the missing morning. Repeat until each of the 41 readings has had its turn outside the calculation. Compare on the axis the observers read, **declination**, the star’s angle north or south of the celestial equator.

| Rule | Typical error with the log’s reference | Error after allowing a different zero each morning |
| --- | ---: | ---: |
| No bending | 319.2″ | 107.0″ |
| Tycho’s printed stellar table | 67.9″ | 22.8″ |
| Tycho’s measurements on the other mornings | **32.0″** | **15.3″** |
| Flamsteed’s table | 34.9″ | 24.1″ |
| Bennett, standard air | 66.1″ | 20.3″ |

The first column tests actual levels. The second asks whether the correction follows the **change** as the star rises. Subtracting each morning’s average error uses that morning’s data and loses the ability to test its zero. Both columns give root mean square errors, so a large miss counts heavily.

Tycho’s own measurements predict other mornings at Uraniborg well. Flamsteed’s table comes closer on October 31 and November 1. The measured curve comes closer on the other four mornings. Only two mornings supply each of three height bands. A common error in the adopted declination or instrument could follow the whole series. Transferring this curve to another season, another object or another observatory is a further test.

**What about the leveling warning?** On November 8 the observers said the armillae had previously been insufficiently level. Set aside the 27 earlier readings. On the remaining 14 the original-zero errors are 68.6″ for Tycho’s table, 45.6″ for Flamsteed and 76.2″ for Bennett. Those three mornings omit the entire 4°–6° band. They cannot supply the complete five-band curve on their own. The change of heights also prevents attributing the differences to leveling alone.

[All omitted mornings](figures/optical/spica-omissions.csv) · [The five height bands and original log references](refraction-parallax.md#six-mornings-with-spica) · [Four settings at Danzig](hevelius-angles.md#did-the-angle-change-as-regulus-set)

## What did Flamsteed’s calculators change?

On January 14, 1679, Flamsteed and Halley watched Mars against stars in Leo. [The printed summary on p. 398](https://www.digitale-sammlungen.de/en/view/bsb10485039?page=480) gives angles before and after a correction at two apparent hours, 8h42m and 16h41m. For Regulus the calculators added 40″ in the evening and 15″ in the morning. The quantity that passes into the overnight motion is **15″ − 40″ = −25″**. Adding the same amount twice would have left the change untouched.

Here the sign gives the correction **added to an observed angle** to undo the bending. This reverses the direction of the arrows in the Mars diagram. Each cell gives the evening and morning corrections in arcseconds.

| Star | Printed | Tycho’s stellar rule | Flamsteed’s 1698 table | Bennett |
| --- | ---: | ---: | ---: | ---: |
| Regulus | +40, +15 | 0, 0 | +44.5, +10.2 | +52.4, +12.7 |
| *n*, provisionally η Leonis | +10, +10 | 0, 0 | +24.6, +10.2 | +28.8, +12.8 |
| γ Leonis | +10, +20 | 0, 0 | +21.5, +17.1 | +25.6, +21.4 |

Tycho’s stellar table gives zero at these reconstructed heights. The five Spica bands do not reach them either. For γ Leonis the published correction **increases** the overnight change by 10″. The later table **decreases** it by 4.4″. This is large enough to matter beside the small shift Flamsteed sought.

The [1698 table](diurnal-mars.md#calculation-and-limits) postdates the observations. This comparison uses the summary hours and reconstructed directions, without fitting a distance to the corrections. It shows what the calculators did and how closely a later rule reproduces it. Finding the true displacement that night would require a separate control. The [journal’s two instrument scales](flamsteed-parallax.md) already give different changes on the same pointings. [All six reductions](figures/optical/leo-reductions.csv)

### Did anyone check a star on the same night?

The [first screen of both observing months](figures/optical/sextant-controls.csv) found 29 possible star settings in January 1679 and 58 in March 1681, including 13 on March 9. The [printed headings and clocks](leo-controls.md) change the answer. All 29 January candidates belong to later years. Two March 9 settings move to 1688 and one morning pair comes back from 1680. That gives twelve among the complete dates. [Checking the other 667](leo-controls.md#what-did-the-667-incomplete-dates-conceal) of [3,066 stellar settings with two scales](optical-scale.md) adds eight on [p. 59](https://www.digitale-sammlungen.de/en/view/bsb10485039?page=123), giving **20 stellar settings on March 9, 1681**.

The eleven evening settings end less than nine minutes before Mars. The morning settings begin over an hour after Mars. Eight use Yed Ophiuchi with different partners. The last compares Rasalhague and Altair, both over 40° high. Mars had descended below 14°. None repeats the same two stars that night. [Predicting the morning pair from three other nights](leo-controls.md#predict-the-morning-pair) brings the diagonal closer under Tycho’s rule and the screw closer under Flamsteed’s. A screw and a diagonal reading at the **same pointing** share the same air. Their difference alone cannot reveal the bending.

### A second record from Greenwich

In June 1678 Flamsteed recorded [distances of the Sun’s limb from the zenith](https://www.digitale-sammlungen.de/en/view/bsb10485039?page=443). The printed pages put the observed distance, computed distance and inferred refraction side by side. Of 77 refraction entries, 32 have both a numerical correction and an explicit observed height in the Spica range of 4° up to 18°. For 28, the printed subtraction also checks exactly.

| Rule | Median absolute difference from 32 printed corrections | On the 28 with matching arithmetic |
| --- | ---: | ---: |
| Tycho’s solar table | 330.0″ | 330.0″ |
| Tycho’s stellar table | 60.0″ | 60.0″ |
| Spica bands | 38.9″ | 34.8″ |
| Flamsteed’s 1698 table | 35.0″ | 28.5″ |
| Bennett | 60.5″ | 60.5″ |

Two of the 32 lack a complete numerical computed distance and two show a disagreement. On [p. 373](https://www.digitale-sammlungen.de/en/view/bsb10485039?page=447) the distances 85°00′ and 85°08⅔′ differ by 8⅔′. The refraction column reads **18⅔′**. [All four discrepancies across the full series](edition-findings.md#solar-refractions-in-june-1678) remain in the [77-row audit](figures/optical/solar-reductions.csv).

The 1698 table comes close to the earlier Greenwich reductions. The computed position of the Sun, choice of limb, clock and treatment of solar parallax enter those reductions. The later table could also draw on the earlier observations. A star offers a cleaner check.

## One star seen twice

A star near the north celestial pole crosses the north–south line twice a day. At one crossing it is high. At the other it is low. In the absence of bending, its angular distance from the pole should be practically the same on the two passages. The observer can use that symmetry without knowing the star’s distance or even its exact position.

![At Greenwich the high and low passages of gamma Draconis bracket the north pole. Atmospheric bending lifts the low star much more than the high star.](figures/optical/polar-passages.svg)

Try the [Greenwich Transit Circle](observatories-1859.md) on December 21, 1859, register B, p. 147. The zenith is the point directly overhead. Both passages of γ Draconis were north of it.

1. The observatory placed the pole **38°31′22″** from overhead. Double this to get **77°02′44″**, the expected sum of the two angles from overhead.
2. The [high passage](../resources/catalog/search.html?source=airy-greenwich-1859&id=assertion-sairy-greenwich-1859-5ae09e527102a094bcce) was **0°01′36.56″** from overhead. The [low passage](../resources/catalog/search.html?source=airy-greenwich-1859&id=assertion-sairy-greenwich-1859-489439ff515e4cf0c33a) was **76°56′56.65″** away. They add to **76°58′33.21″**.
3. The sum falls short by **4′10.79″**, or **250.79″**. That is the combined lift the two readings call for, subject to the instrument, pole position and small change in the star’s direction between passages.
4. Now look at Greenwich’s reduction. It allows **248.57″** low and **0.03″** high. Together they explain **248.60″**, leaving **2.19″**. Tycho’s stellar rule leaves **12.32″**, the Spica curve **87.45″**, Flamsteed’s table **42.58″** and standard Bennett **0.34″**.

### Does the result repeat?

The [1859 register](https://books.google.co.uk/books?id=ZLY0AQAAMAAJ&pg=PP5) has 618 passages of 39 stars recorded both above and below the pole. There are 133 pairs on the same or adjacent calendar dates. Five have the lower star in the Spica height range. Here are **all five** differences left after correction. Positive means the sum still calls for more lift on the north side.

| Star | Upper / lower date | Low height | No correction | Tycho | Spica | Flamsteed | Bennett | Greenwich |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Capella | Jun 24 / 25 | 7.44° | +400.3″ | −55.0″ | +18.5″ | +41.5″ | −17.7″ | +0.9″ |
| β Draconis | Dec 14 / 13 | 13.95° | +242.3″ | +30.8″ | +91.8″ | +47.7″ | +6.8″ | +0.8″ |
| γ Draconis | Jan 23 / 22 | 13.05° | +251.4″ | +12.8″ | +88.0″ | +43.1″ | +0.9″ | −0.7″ |
| γ Draconis | Dec 20 / 21 | 13.05° | +249.5″ | +11.0″ | +86.1″ | +41.2″ | −1.0″ | +0.9″ |
| γ Draconis | Dec 21 / 21 | 13.05° | +250.8″ | +12.3″ | +87.5″ | +42.6″ | +0.3″ | +2.2″ |

The last two rows share a low passage. Give each star one vote by taking its median absolute difference first, then the median across the three stars. That gives **0.86″ for Greenwich**, 6.83″ for Bennett, 30.76″ for Tycho, 42.58″ for Flamsteed and 87.45″ for the Spica curve. These are descriptive comparisons of three stars. Decimal places help check the arithmetic.

There is also a check on the pole position. Subtract the December 21 γ Draconis discrepancy from Capella’s. The same adopted pole position cancels. The uncorrected difference is **149.51″**. Greenwich leaves **−1.27″** and Tycho’s table leaves **−67.32″**. This comparison still combines two seasons, and Capella crosses **south** of the zenith at its high passage. Its upper correction enters with the opposite sign.

Extend the comparison across the year and the star’s direction can change appreciably. With Greenwich’s printed adjustments to the start of the year, 18 stars have both passages in the comparison with a low height in range. Their median absolute differences are **1.10″ for Greenwich**, 3.47″ for Bennett, 20.55″ for Tycho, 42.55″ for Flamsteed and 72.50″ for the Spica curve. Omit those date adjustments and Greenwich’s figure grows to **32.27″**. The short-gap check above avoids using them.

[Individual sights](figures/optical/polar-sights.csv) · [All close pairs](figures/optical/polar-pairs.csv) · [Annual comparisons with and without date adjustments](figures/optical/polar-year.csv)

## What this settles

Tycho had good reason to investigate the air with stars. His measurements predict the behavior of Spica on other mornings. They also show why it is risky to transfer a correction to another place and year. The Greenwich observers in 1859 accounted for nearly all the displacement these pairs require. A missing correction of several arcminutes would have left a conspicuous disagreement in those sums.

**The surviving checks do not tell us the exact bending along the two Mars rays in 1587 or 1679.** Greenwich used its own calibrated instrument, local weather and adopted pole position. Its success in 1859 cannot validate Flamsteed’s earlier reductions. The strongest further check would use stars observed with the same instrument, at the relevant heights and close in time to the planet.

For the [two-site Mars experiment](optical-baseline.md#observing-protocol), keep some stars out of the calibration at each site. Predict their positions first. If those stars appear shifted in the same direction as Mars, measure how the error varies with height, color and position in the image before interpreting a planetary distance.

## Reproduction

Run the [calculation](../examples/air_checks.py) with the [1.4.15 catalog](../resources/catalog/README.md#download), NumPy, SciPy and Astronomy Engine. The register reader uses the existing 1859 module. The calculations use no radar range or modern planetary ephemeris.

```sh
python examples/air_checks.py downloads/tychonides.sqlite docs/figures/optical
```

- [Summary statistics](figures/optical/air-checks.csv) use unrounded values. Angles are arcseconds except heights in degrees. For the March figure open the [interactive comparison](figures/refraction-checks.html) at desktop width and select **Save chart**. The [meridian diagram](figures/optical/polar-passages.svg) illustrates the geometry.
- Use the [original Spica selection](refraction-parallax.md#six-mornings-with-spica), log declination 8°57½′ south and pole altitude 55°54′28″. Recompute both coordinates of each band mean on the five training mornings. Interpolate linearly with the existing stellar anchors at 3° and 19°, and use the stellar table outside. Other tests use all 41 Spica readings. The [standard, warm and cold Bennett trials](../examples/refraction_tables.py) use 1010 hPa at 10 °C, 1000 at 20 °C and 1030 at −10 °C. The formula can give a tiny negative value very near the zenith, below 0.1″ in magnitude.
- The [paired sextant list](../examples/greenwich-pairs.csv) supplies the dated star settings in each observing month. Keep the existing heading reviews. Mark a division match only when the whole degree on the diagonal scale occurs among the Mars settings for the target date. Neither a shared date nor a degree match establishes a shared altitude.
- For Mars use the [1587 projection](../examples/optical_records.py) and [Greenwich directions](../examples/diurnal_mars.py) with Tycho’s star positions. The Leo comparison projects the air term at the summary hours before adding parallax. For the Sun use the apparent limb height from each explicit observed zenith distance and the refraction as printed. The arithmetic column gives computed minus observed zenith distance minus printed refraction.
- Follow [Airy’s introduction, pp. lvi–lix](https://articles.adsabs.harvard.edu/pdf/1861GOAMM..21....1A#page=56). Greenwich used Bessel’s tables, outside temperature and Main’s revisions near the horizon. Airy compared upper and lower passages to check the adopted distance to the pole. That calibration and the corrections share dependencies. A 1″ error in that distance changes every sum by 2″.
- Match literal star names after removing the lower-passage suffix *S.P* and its spacing variants. Let *z* be the signed apparent zenith distance, positive south, and *C* the distance from zenith to pole. Form **2C + z₁ + z₂** before applying refraction. Add the predicted lift with the sign of each *z*. The effective Greenwich term is signed geocentric north polar distance minus *C* minus *z*. Its magnitude agrees within 0.01″ on all 141 rows with a separate refraction value. That identity checks the bookkeeping. Agreement between the **two passages** tests the reduction.
- One row lacks a polar distance and 29 lack a date adjustment. Of 588 complete rows, 564 belong to 32 stars with both passages still represented. For each star take the median corrected signed zenith distance separately above and below the pole and add twice *C*. In the adjusted trial add the printed correction to mean polar distance above the pole and subtract it below. Select by median lower altitude from 4° inclusive to 18° exclusive. Neither trial fits a new pole position.
