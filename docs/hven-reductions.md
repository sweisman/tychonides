# Could two corrections give Tycho the same Mars position?

Tycho’s observers tell us what to do on [December 10, 1594](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Tertius.pdf#page=950). At the height of Mars, take the refraction of a **star** and subtract the mean parallax of the **Sun**. Their figures are 6′30″ for the first and 1′30″ for the second. That leaves 5′ to take off the height of Mars.

Suppose the observers could have seen a star at just that height and measured the lift independently. How much difference could it make? Tycho’s earlier sights of Spica allow a trial. A prime means an arcminute. A double prime means an arcsecond. There are 60″ in 1′.

| Calculation at 8½° above the horizon | Lift from the air | Subtract | Take off the height |
| --- | ---: | ---: | ---: |
| December worksheet | 390″ | 90″ | **300″** |
| Substitute Spica’s lift alone | 305.6″ | 90″ | 215.6″ |
| Keep the original lift but divide the subtraction by twenty | 390″ | 4.5″ | 385.5″ |
| Make both changes | 305.6″ | 4.5″ | **301.1″** |

Changing either number alone makes a difference of roughly a minute and a half. Changing both almost restores the original answer. **The same final place can conceal very different inputs.** The last three rows are experiments with the arithmetic. We have no independent observation of the actual lift on this ray in December. The 4.5″ is a deliberate trial with the term in the worksheet. It has no standing here as a measured parallax of either Mars or the Sun.

[Change the corrections on both worksheets](observation-lab.html#measurement) to compare the nights directly.

## Try the other worksheet

On [November 29](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Tertius.pdf#page=949) Mars stood lower, at 5½°. The observers called that morning less certain. They subtracted a parallax of 1′50″ from 9′30″ of refraction. The earlier calculation on that page also adjusted a distance to Spica. Here we start immediately before the final combined correction. We keep the two calculations on the page separate.

| Test | November 29 | December 10 |
| --- | ---: | ---: |
| Recorded remainder | 570″ − 110″ = **460″** | 390″ − 90″ = **300″** |
| Lift needed to keep that remainder with one twentieth of the subtraction | 465.5″ | 304.5″ |
| Lift inferred from Spica | 508.8″ | 305.6″ |
| Difference after changing both inputs | **+43.3″** | **+1.1″** |

The very close December agreement fails to repeat in November. Even in December, using nearby observations instead of interpolating gives a lift of 293.1″ and puts the answer **11.4″ below** the recorded remainder. A difference as small as 1″ deserves little weight here.

[All 28 trials](figures/optical/hven-reductions-trials.csv) keep each written parallax and try one twentieth of it. They include Tycho’s and Flamsteed’s printed rules and Bennett’s standard atmosphere. At 8½° those give 382.5″, 319.5″ and 376.0″. Tycho’s published table and the 390″ used in the worksheet differ by 7.5″ under linear interpolation.

## What Spica can tell us by itself

In [autumn 1586](refraction-logs.md) the observers followed Spica as it rose. They measured its height and its declination, the star’s position north or south of the celestial equator. A star lifted by air at Hven looks farther north in these sights. The observers gave Spica’s true position as [8°57½′ south](https://archive.org/details/operaomniaedidit11brahuoft/page/n97/mode/1up). That gives a way to work back to the lift without knowing the time or the distance of Mars.

On [November 1](https://archive.org/details/operaomniaedidit11brahuoft/page/n93/mode/1up), for example, Spica was 5°18′ high and 8°50¼′ south. The northward change is 7¼′. Only part of a vertical lift lies in the northward direction. Converting that change to a lift and following it up to the next sight gives roughly 501″ at 5½°.

For each target height, take the closest reading below it and the closest above it on one morning. Require both to be within 2°. Interpolate between the two lifts. Give each morning one vote and take the median. Of the six mornings in the [41-sight study](refraction-parallax.md#six-mornings-with-spica), two cover both heights. Four cover 8½°, with lifts from 284.8″ to 339.0″. Eight years separate the Spica readings from the Mars observations. The log also [warns of an earlier leveling problem](https://archive.org/details/operaomniaedidit11brahuoft/page/n96/mode/1up) on November 8. Both mornings covering both heights precede that warning.

**How much does the starting position matter?** Try the 8°56′20″ south in [Tycho’s printed account for the beginning of 1586](meridian-stars.md). This deliberately changes the reference by 70″. The epochs differ. We use it to test sensitivity without treating the book as a replacement position for November.

| Morning in 1586 | Lift at 5½°, log position | Lift at 8½°, log position | Fall in lift, log position | Fall in lift, book position |
| --- | ---: | ---: | ---: | ---: |
| November 1 | 501.4″ | 302.8″ | 198.6″ | 197.3″ |
| November 2 | 516.2″ | 308.4″ | 207.8″ | 206.5″ |

The absolute lifts change by about 80″. The fall between the two heights changes by only 1.3″. **Spica tells us much more securely how the bending changed as it rose than how much bending there was at any one height.** The two Mars worksheets use lifts differing by 180″ on different mornings.

### A second check without adopting a star position

For a northern star that never sets, Tycho could measure it high in the sky and again below the pole. Subtracting the two heights in the [four-star worksheet](https://archive.org/details/operaomniaedidit11brahuoft/page/n236/mode/1up) eliminates the star’s declination. It leaves the extra bending low down relative to high up, once the pole height is supplied.

Compare two stars and even the shared pole height drops out. The bright star of Lyra at 4°33′ gave 630″ of extra lift, and the head of Medusa at 5°21½′ gave 540″. That difference of **90″** can be compared with the fall in Spica’s lift between those heights. Spica gives **44″** on November 1 and **93″** on November 2. The upper sights of the northern stars stand at different heights too, 72°33′ and 73°23′. Both are above the end of Tycho’s printed stellar correction. This check assumes their upper lifts are equal. Spica failed to bracket the other two stars’ heights within our limit.

[Individual morning comparisons](figures/optical/hven-reductions-stars.csv) · [Change between heights](figures/optical/hven-reductions-gradients.csv) · [All four northern stars and the two Mars heights](figures/optical/hven-reductions-comparison.csv)

## Follow Mars into longitude and latitude

The observers converted the downward correction into a movement east in longitude and south in latitude. Changing the coordinate grid should preserve the length of a single displacement. This lets us check the arithmetic without adopting any planet theory.

| 1594 | Downward step | East | South | Length from stated components | Length between printed places |
| --- | ---: | ---: | ---: | ---: | ---: |
| November 29 | 460″ | 315″ | 360″ | 478.4″ | 478.4″ |
| December 10 | 300″ | 143″ | 260″ | 296.7″ | 297.3″ |

For a quick check, square the two components, add and take the square root. The full spherical calculation makes very little difference this close to the ecliptic. Keeping the eastward change fixed would require 335.2″ south in November and 263.7″ in December to preserve the stated lengths. The November figure could round to the recorded 6′ at whole minutes. The December result would round to 4′20″ at the nearest ten seconds. The worksheets leave the precision of the intermediate calculations open.

The November components reproduce both final coordinates exactly. In December the [longitude addition](mars-scale-geometry.md#five-pairs-at-the-same-hour) ends 3″ short of the printed place. In latitude, 19′34″ north less 4′20″ gives 15′14″ north. The printed 15¼′ differs by 1″.

How much of the longitude change comes from the subtraction? Keep the worksheet’s own ratio of eastward change to downward step. The November 315″ then consists of **+390.3″ from bending and −75.3″ from the subtraction**. The December 143″ becomes **+185.9″ and −42.9″**. These proportional splits describe how a change in the inputs would travel through the written calculation. They inherit the discrepancies above. The observers give the combined components only.

[Source identifiers and arithmetic](figures/optical/hven-reductions-steps.csv) · [The larger audit of 111 longitudes](mars-scale-geometry.md#which-corrections-are-written-down)

## What to preserve next time

A [photographic comparison](optical-baseline.md) can preserve the original images of a planet and the surrounding stars together. Keep some stars outside the calibration and follow their errors through changes of height. Record how the field’s starting direction and angular scale were established. A final corrected position alone can leave us unable to recover which of two opposing effects went into it.

## Reproduction

Run the [calculation](../examples/hven_reductions.py) from the repository root with the analysis dependencies and [released catalog](../resources/catalog/README.md).

```sh
python examples/hven_reductions.py downloads/tychonides.sqlite docs/figures/optical
```

- Use the [reviewed longitude pairs](figures/optical/mars-steps.csv) on XII, pp. 347–348 and the corresponding north latitudes and corrections in each calculation event. Longitudes in the output count arcseconds within Scorpio. Latitude changes are north positive, with the stated subtraction recorded as a positive southward amount. The length uses the great-circle distance. Vary the southward component by bisection for the length check.
- Use the [printed pole altitude](../examples/meridian-stars-inputs.csv) 55°54′45″. For each [Spica reading](../examples/refraction-logs-spica.csv), calculate the azimuth from apparent altitude and declination and solve at that azimuth for the height at the chosen reference declination. Subtract it from the apparent height. The nearby alternative takes the median within half a degree on each bracketing morning with such readings, then the median across mornings.
- In [the second northern worksheet](../examples/refraction-components.csv), subtract the upper altitude from the lower, add 180° and subtract twice the pole altitude. The table predictions likewise subtract the lift at upper passage. For Spica the comparison uses the low lift alone under Tycho’s zero upper correction. No modern ephemeris or radar measurement enters these calculations.
