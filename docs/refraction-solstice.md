# The solar refraction experiment of June 1589

Why did the low winter Sun at Uraniborg appear higher than Tycho expected? He measured the height of the celestial pole in two ways. The upper and lower crossings of Polaris and observations of other circumpolar stars gave a pole just over **4′ higher** than the Sun at the two solstices implied. Several instruments repeated the discrepancy. To explain it by refraction, he reckoned that the winter noon Sun would have to appear at least **9′ too high**. He says this prompted him to have a ten-foot armillary instrument made. [Tycho’s account in chapter I](https://books.arsastronomica.com/Tycho_Brahe_Astronomiae_Instauratae_Progymnasmata.pdf#page=29) · [Latin print](https://archive.org/details/bub_gb_CVOItHLenPEC/page/n34/mode/2up) · [Surviving Polaris readings](meridian-stars.md)

He repeated the winter geometry in summer. Near the summer solstice the Sun stood about 57½° high at noon, where he treated refraction as imperceptible. Morning and evening brought it down to about **11°**, its winter noon height, while its declination scarcely changed. The movable ring, **ten feet in diameter**, turned about an axis aligned with the celestial poles. Its sights read the Sun’s apparent declination. A separate quadrant read the Sun’s altitude at the same moment. Tycho prescribes following the Sun from rising through noon to setting. The surviving June 11–12, 1589 log supplies an afternoon series on the first day and morning and afternoon series on the second, with noon readings on both. [Armillary procedure and diagram](https://books.arsastronomica.com/Tycho_Brahe_Astronomiae_Instauratae_Progymnasmata.pdf#page=121) · [Observing log, vol. XI, pp. 320–321](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-secundus/)

The surviving numbers allow a separate check on that account. From 81 selected observing days, the uncorrected solstice altitudes imply a pole height of **55°51′48″**, or **2′57″ below** Tycho’s adopted stellar value of 55°54′45″. The two Polaris crossings of 1589 alone give **55°54′12″** as read. The selected log series gives the same direction of discrepancy. Tycho does not identify it as the exact set behind his reported difference of over 4′. [Solstice reductions](solstice-altitudes.md) · [Polaris crossings](meridian-stars.md)

## From the quadrant to the table

The steel quadrant gave a noon altitude of 57°35′30″ on both days, with 25″ as
an alternative reading of the seconds. We use 30″, Tycho’s pole altitude of
55°54′45″, and his solar distance of 1,146 Earth radii. Following his procedure,
we take refraction at the high summer noon as negligible and add solar parallax
to the noon altitude. Subtracting the altitude of the equator gives a reference
declination of 23°31′51.5″, held constant through each session. Using 25″ would
lower that reference by about 5″. [Tycho’s constants and meridian reductions](solstice-altitudes.md)

At a recorded bearing we calculate the Sun’s geometric altitude at that
declination. An armillary sight provides a second route. Its apparent declination
and the simultaneous quadrant altitude fix the bearing, from which we calculate
geometric altitude as before. Observed minus geometric altitude gives the
signed apparent lift. Tycho adds the parallax at the observed altitude to
obtain his refraction. We use his horizontal parallax multiplied by the cosine
of altitude. Between whole degrees we interpolate linearly in his printed
table. [Individual calculations and catalog identities](figures/refraction-solstice-log.csv)

**One observation by hand.** On June 11 the quadrant gives **7°** and the first armillary sight gives **23°33¾′ north**. Refraction lifts the Sun toward the zenith. At the meridian this lift runs along the declination circle. Away from the meridian it runs at an angle to that circle. In Tycho’s diagram the zenith, celestial pole, and apparent Sun form a triangle whose three sides are known from pole altitude, quadrant altitude, and armillary declination. The angle at the zenith gives the bearing. In modern notation the relation is `sin δ = sin φ sin h − cos φ cos h cos A`, with pole height φ, declination δ, altitude h, and bearing A measured from south toward west. Insert the two instrument readings to find **A = 122.4914°**. Keep that bearing, replace δ with the noon-derived declination, and solve the same relation for h. The near-horizon solution is **6°57′47.49″**. [Tycho’s two triangle solutions](https://books.arsastronomica.com/Tycho_Brahe_Astronomiae_Instauratae_Progymnasmata.pdf#page=122)

| Step at 7° altitude | First sight | Second sight |
| --- | ---: | ---: |
| Declination read on the armilla | 23°33¾′ | 23°34′ |
| Apparent altitude minus geometric altitude | 2′12.51″ | 2′30.02″ |
| Add back downward solar parallax at the adopted distance | +2′58.65″ | +2′58.65″ |
| Inferred vertical refraction, rounded from the calculation | **5′11.16″** | **5′28.66″** |
| Tycho’s finished solar table at 7° | **12′45″** | **12′45″** |

The Sun’s distance enters twice, first at noon when establishing the reference declination, then at 7° when separating refraction from the apparent lift. The two sights share the same altitude and noon reference. Tycho says he combined both observing methods over several years. His printed solar table precedes the detailed explanation in the book, and he gives no list or weights for the observations behind each entry. [Printed table, p. 79](https://books.arsastronomica.com/Tycho_Brahe_Astronomiae_Instauratae_Progymnasmata.pdf#page=102) · [Individual results](figures/refraction-solstice-log.csv)

| Route to the bearing | Estimates | Median of reconstructed minus tabulated refraction | Range of differences |
| --- | ---: | ---: | ---: |
| Recorded azimuth | 22 | −6.50′ | −12.28′ to +10.61′ |
| First declination sight | 59 | −6.66′ | −9.40′ to −0.54′ |
| Second declination sight | 51 | −6.63′ | −8.63′ to −0.66′ |

The 132 estimates share 59 measured altitudes and the noon reference. The log
marks two low altitudes on June 11 as estimates and describes vapors near the
horizon. Its last entry gives a declination and describes part of the Sun above
the horizon, without a numerical altitude. June 12 was clearer. The ranges
above are the observed spread of differences, and shared readings limit their
use as independent measures of uncertainty. [Source readings](../examples/refraction-solstice-input.csv)

[Vary the distance at both noon and the low sight](refraction-parallax.md#the-sun-enters-twice). At 7° the change from 10″ to 180″ of assumed solar parallax raises the inferred refraction by 62″ when both steps are repeated.

## Riccioli’s fourteen morning azimuths

Riccioli asked Albert Curtz for the solstice observations Tycho had relied on.
He used the morning of June 12, with a pole of 55°54′40″ and solar declination
of 23°30′20″. His columns give the complement of the meridional azimuth, the
observed and calculated distances from the zenith, and five positive
refractions. We repeat his calculation for all 14 azimuths and keep the signed
difference even where he leaves the refraction column blank. All five printed
positive values reproduce within 14″. [*Astronomia Reformata*, pp. 57–59](https://arsastronomica.com/works/giovanni-battista-riccioli-astronomia-reformata/) · [Fourteen reductions](figures/refraction-solstice-riccioli.csv)

- At a meridional azimuth of **116°20′**, the log gives an altitude of 10°42′.
  Riccioli’s copy gives 10°04′. With his constants these give signed lifts of
  −3′28″ and −41′28″, respectively. Both refer to the same recorded bearing.
- At a printed complement of **80°57′**, the recomputed true zenith distance
  exceeds the printed one by 17′40″. For the other thirteen rows, the largest
  absolute difference is 38.1″. The printed
  column and the recalculation are both retained. [Riccioli’s printed table on p. 59](https://www.e-rara.ch/i3f/v20/141836/1430,1550,1000,930/full/0/default.jpg)

## Cassini’s June 11 calculations

Riccioli also sent the observations to Cassini. Cassini’s table, headed for
June 11, 1589, gives
34 refractions at 18 altitudes, from 18°45′ to the horizon. Each falls below
Tycho’s interpolated solar table, by 4′15″ to 16′45″. At 7°, his two
refractions are 4′48″ and 5′06″. Riccioli’s copy of the second declination
there has a doubtful numeral. The copy also groups the two sights differently
from the log at 18°45′. For Cassini we use the declinations printed with each
altitude in Riccioli’s own copy. [Cassini’s printed corrections and reconstructed readings](figures/refraction-solstice-cassini.csv)

Two checks show how far Cassini’s calculation can be traced. At Riccioli’s
pole altitude, each usable apparent declination and altitude gives a bearing.
Moving the Sun down that vertical circle by Cassini’s correction gives the
true declination his number would imply. As a forward check, we use the log’s
second noon sight of 23°29′45″ as a trial reference declination, with no added
parallax. It reproduces both corrections at each of the first three altitudes
within 0.6″. Across all 32 usable sights, forward calculation minus Cassini
ranges from −63.5″ to +4.3″. His adopted declination is unreported. At 7° the
doubtful second sight prevents that check, and his 0° row has no corresponding
numerical altitude in the printed observations on p. 58. Both corrections
remain in the comparison with Tycho’s table. [*Astronomia Reformata*, pp. 58–60](https://arsastronomica.com/works/giovanni-battista-riccioli-astronomia-reformata/)

## Reproduce the study

The input groups 384 catalog cells by date, printed row and field. “First” and
“second” identify the order of the sights on the page. The reduced numbers
in the three output files use arcseconds unless the column specifies degrees.
Supply the released database to verify each input’s source, page, expression,
unit and exact value. All calculations run offline. [Source cells](../examples/refraction-solstice-input.csv) · [Calculation](../examples/refraction_solstice.py) · [Catalog 1.4.10](../resources/catalog/README.md#download)

```sh
python examples/refraction_solstice.py --catalog downloads/tychonides.sqlite --output docs/figures
```
