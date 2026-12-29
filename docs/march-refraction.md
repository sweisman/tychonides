# How did Tycho measure the refraction affecting Mars?

On March 10, 1587, Tycho’s observers wanted to find out how close Mars came to Earth. Before the night was over they had made **two experiments with fixed stars** to find the refraction affecting Mars. One matched the altitude of the planet. The other supplied a correction to a measured angle. Near dawn they explained why they believed a third comparison would hardly need a correction at all.

The distinction matters. A large lift of one object in altitude can leave a small change in its distance from a star. The measuring instrument gives the angle **between** the two objects. Both rays enter it.

[March 10 in the log, XI, pp. 185–187](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Secundus.pdf#page=630) · [Stellar calculations](figures/optical/march-controls.csv) · [Both rays at each Mars sight](figures/optical/march-rays.csv) · [What Hevelius found](hevelius-angles.md)

## The comparison at the same height

After the early evening observations of Mars, the observers measured the distance of Arcturus from the tail of Leo, Denebola. They [explain their choice](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Secundus.pdf#page=631). Arcturus had come to much the height that Mars had occupied when the observations began. They wanted to learn how much the atmosphere had altered the angle.

| Hours from noon | Arcturus altitude | Distance to Denebola |
| --- | ---: | ---: |
| 7h29m | 13°43′ | 35°22′30″ |
| 7h30m10s | 13°54′ | 35°22′15″ |
| 7h32m30s | 14°13′ | 35°22′00″ |

The angle changed 30″ during the short series. They also took a distance to the bright star in the neck of Leo and checked Arcturus’s declination with the other sight on the instrument. A repeated reading checks how well one can set the instrument. The known distance between the stars is a separate question.

## What the log proposes for Spica

The [next page of the edition](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Secundus.pdf#page=632) explicitly connects the following observations with finding the refraction of Mars. The heart of Leo is Regulus.

| Hours from noon | Spica altitude | Distance to Regulus |
| --- | ---: | ---: |
| Unstated | 12°45′ | 54°00′30″ |
| Unstated | 13°04′ | 54°00′45″ |
| 9h45m | 13°20′ | 54°00′20″ |
| 9h48m | 13°39′ | 54°00′20″ |

Tycho’s record gives **1½** for the refraction in distance and nearly the same in declination. It then proposes **1 40** in distance and **1 30** in declination. The edition’s note 1201 says the units are unmarked. Keep the [three original entries](../resources/catalog/search.html?source=tycho-oo-11&id=assertion-v11-4ef5208f29e14444f08e) open. We can test a reading of minutes and seconds without changing them.

The median measured separation is **54°00′25″**. Suppose the lower star has appeared too high and the observed separation is consequently too small. Adding 1½ arcminutes gives **54°01′55″**. Adding 1′40″ gives **54°02′05″**. The first agrees exactly with the median of eleven numerical readings on [Hevelius’s page for the same pair](hevelius-angles.md#regulus-and-spica). The second stands 10″ above it. The 10″ distinction is smaller than the 25″ span of Tycho’s four readings. This is a numerical check on a possible interpretation. It cannot establish the units, the correction actually used, or the atmospheric conditions in either city.

## Reconstruct each stellar check

Use Tycho’s [catalog coordinates](../examples/stellar-catalog-places.csv) and the obliquity and pole altitude of the [Mars study](mars-parallax-1587.md#from-the-log-alone). Take the printed height of the rising star as apparent. Subtract the proposed lift. Its declination and the site latitude then give its hour angle on the rising side. This fixes the zenith for both stars, even on the two rows without clocks. Compute the great-circle separation before and after raising both stars. Add the difference to the observed angle.

These are **new calculations**. Each cell gives the median corrected separation minus the separation from Tycho’s coordinates, rounded to arcseconds. The last two columns use the same data with different atmospheric rules.

| Pair | Catalog separation | Tycho’s stellar table | Tycho’s 41 Spica sights | Flamsteed | Bennett |
| --- | ---: | ---: | ---: | ---: | ---: |
| Denebola and Arcturus | 35°24′37″ | −22″ | −57″ | −61″ | −45″ |
| Regulus and Spica | 54°01′42″ | +108″ | +51″ | +67″ | +96″ |

The printed stellar table comes closest on Arcturus. The curve from the [measured Spica heights](refraction-parallax.md#six-mornings-with-spica) comes closer on Spica. The table calls for 170–193″ to be added to the second pair. That is appreciably larger than either reading proposed above. Catalog positions may depend on some of these same observations. Their agreement cannot establish the absolute accuracy of the instrument.

## What changes on the two Mars rays?

Use the [dated Mars direction and distance ratio](mars-sessions.md#how-the-test-works) with the Sun at 1,150 Earth radii. The table averages the sights in each March 10 group, in arcseconds. The first column of figures is the effect of moving the observer from Earth’s center to Uraniborg. The next two are **vertical** lifts using Tycho’s stellar table. The last column is the total signed change in **separation** from parallax and refraction together. Subtract that last number to reduce a measured separation in this trial.

| Star and session | Parallax in separation | Mars lift | Star lift | Net change in separation |
| --- | ---: | ---: | ---: | ---: |
| Regulus, evening | +207 | 205 | 0 | +46 |
| Regulus, near meridian | +58 | 0 | 0 | +58 |
| Arcturus, evening | −14 | 60 | 238 | −65 |
| Arcturus, toward setting | +235 | 249 | 0 | +13 |

### What nearly disappears?

Picture Arcturus high above a setting Mars. Moving the observer from Earth’s center to Uraniborg makes Mars appear lower. The gap widens. Air lifts the lower object more, narrowing the gap again. The 249″ in the table measures a vertical lift. The gap runs at an angle to the vertical, so only 222″ of that lift closes the gap.

![Two predictions for the same ten angles. From the same starting angle the nearer Mars finishes 13 arcseconds wider and the farther Mars finishes 208.5 arcseconds narrower.](figures/optical/march-shifts.svg)

**The average on Tycho’s scale is +235″ − 222″ = +13″.** That is the change from the angle calculated at Earth’s center without air. The first sight gives +101″ and the last −86″. No individual sight gives a change as small as the mean.

Now put Mars twenty times farther away. The widening falls to 12″, but light still travels through nearly the same air. The gap ends up about 208″ narrower than the starting angle. **The two predictions still differ by 221.5″.** [Try all ten sights](figures/refraction-checks.html) and [compare the angles with the log](refraction-checks.md#what-the-instrument-actually-read).

Using the Spica measurements changes the nearer prediction to +67″. Transferring the whole solar correction to Mars gives −225″. The solar correction already includes a term for the Sun’s parallax. The record does not establish its use here. See how the choice affects [predictions for sessions left out of the fit](mars-sessions.md#why-the-answer-changes-in-1587).

For a check with two stationary stars, [follow Regulus down toward the horizon at Danzig](hevelius-angles.md#did-the-angle-change-as-regulus-set). The observer there recorded an angle and a height in succession. The change in angle tests the slope of the correction even if the instrument zero is uncertain.

## Was Tycho right about two objects nearly level?

Toward dawn, Tycho’s observers thought refraction would have no perceptible effect on the Mars–Spica distance because the two bodies were [nearly level with the horizon](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Secundus.pdf#page=635). Mars was a little higher. The four separations span 25″. These observations lack a neighboring night in the main prediction test. Here we need only the direction at each sight.

Tycho’s stellar rule lifts the rays by about **298″ and 350″** on average in the reconstruction. Moving Mars first changes the separation by +9.5″. Moving Spica next changes it by −38.6″. The total atmospheric effect is **−29″**, comparable with the span of the readings and [Tycho’s stated 15″ to 30″ precision](tycho-mars.md#how-tycho-judged-a-measurement). The Spica curve gives about −23″. Similar heights help, but a few tens of seconds matter when the proposed parallax is small. A common error would survive repeated settings.

Tycho [recommended comparing evening and morning with refraction allowed on both occasions](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Secundus.pdf#page=636). For the separate question of the place at opposition he [particularly recommended March 4 and 10](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Secundus.pdf#page=634), citing the care, conditions and two methods. The altitude and latitude parallaxes of 3′55″ and 3′36″ on [March 7](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Secundus.pdf#page=627) belong to that earlier calculation. No final step applying a particular correction to each of the March 10 Mars rays has been identified here.

[Two later worksheets](hven-reductions.md) show the actual subtractions for Mars in 1594. Try replacing the lift with one inferred from Tycho’s sights of Spica. The December result changes by only 1.1″ if the parallax term is also divided by twenty. The November result changes by 43.3″.

## Reproduction

Run [the optical calculations](../examples/optical_records.py) with NumPy and SciPy.

```sh
python examples/optical_records.py docs/figures/optical
```

The stellar table uses the seven pairs of height and distance above. The Mars file includes 31 readings with neighboring nights and seven additional Spica readings on March 10, each under three treatments. Heights are degrees. Angular differences are arcseconds. The two separate effects depend on the order in which the rays are moved. Their sum is independent of that order. The [correction audit](mars-scale-geometry.md#which-corrections-are-written-down) follows explicit reductions from other years.
