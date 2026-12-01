# The solar refraction experiment of June 1589

How much higher did air make the Sun appear at Uraniborg? On June 11 and 12,
1589, Old Style, Tycho’s observers measured the Sun’s altitude together with
its bearing or declination. At 7° on the first afternoon, the two declination
sights give **5′11″ and 5′29″** when reduced by Tycho’s method. His solar table
gives **12′45″** at that same altitude. Tycho says that his table combines many
observations and that the clarity of the air varied. The two days let us repeat
his procedure at individual altitudes. He gives no weights or list of observations
for each of the 46 entries in the finished table. [Observing log, vol. XI, pp. 320–321](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-secundus/) · [*Progymnasmata*, pp. 79 and 93–96](https://arsastronomica.com/works/tycho-brahe-astronomiae-instauratae-progymnasmata/)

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

Riccioli also sent the June 11 observations to Cassini. Cassini’s table gives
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
unit and exact value. All calculations run offline. [Source cells](../examples/refraction-solstice-input.csv) · [Calculation](../examples/refraction_solstice.py) · [Catalog 1.4.8](../resources/catalog/README.md#download)

```sh
python examples/refraction_solstice.py --catalog downloads/tychonides.sqlite --output docs/figures
```
