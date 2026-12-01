# The comet of 1577 and its distances from the stars

On November 23 Tycho measured the comet from the mouth of Pegasus five times
with a sextant. He asked how much closer the comet should have come to the
star through its own motion, and whether parallax accounted for the
difference. The comet came **12′ closer in 3 hours 5 minutes**. Tycho's first
estimate of its motion leaves 11.1′ to explain. A note in the log revises its
daily motion from 3° to about 2°, leaving 3.4′. The nearby nights provide a
check on that revision. [*Opera Omnia* XIII, pp. 291–293](sources.md#thesaurus-observationum)

## Repeating the log's test

The November 23 clock was corrected at sunset. The five distances from the
mouth of Pegasus were 20° 58′, 20° 54′, 20° 50′, 20° 48′, and 20° 46′,
at 5:30, 6:15, 7:56, 8:23, and 8:35 after noon. The log describes the
comet as moving away from the hand of Antinous and nearly toward the mouth
of Pegasus. The calculation below follows Tycho in treating the full daily
motion as motion along that line.

| November 23 series | Interval | Measured advance along the path | Expected less measured, at 3°/day | At 2°/day |
| --- | ---: | ---: | ---: | ---: |
| Mouth of Pegasus, sextant | 185 min | 12′ | +11.1′ | +3.4′ |
| Mouth of Pegasus, radius | 142 min | 16′ | +1.8′ | −4.2′ |
| Hand of Antinous, sextant | 47 min | 2′ | +3.9′ | +1.9′ |

For the radius the last reading at 7:25 is 20° 45′. The log also gives
20° 46′ as a preferred alternative, and the 7:20 reading is 20° 44′.
From the initial 21° 1′ these give advances of 15′ and 17′ respectively,
accounting for the two changes discussed in the prose. The log expresses
doubt about its initial radius reading.

From November 21 at 6:40 to November 25 at 5:40 the distance to the mouth
of Pegasus fell from 25° 15′ to 17° 22½′. The mean closing rate is
**4.97′ per hour** over those 95 hours. At that rate the five sextant
readings on November 23 leave 3.3′. This estimate assumes that the
four-day average applies during the shorter interval. The November 25
entry mentions clouds.

## What horizontal parallax would give that change?

Horizontal parallax measures the shift that a terrestrial observing baseline
of one Earth radius can produce. Only part of it appears in the change of
distance to a given star as the Earth turns. For the November 23 interval,
that fraction is approximately **0.24**. A 1′ difference in the measured
change corresponds to about 4′ in horizontal parallax.

| Assumptions for the sextant series | Horizontal parallax, airless calculation | With standard refraction |
| --- | ---: | ---: |
| Printed distances, 3°/day | +46′ | +59′ |
| Printed distances, 2°/day | +14′ | +27′ |
| Alternative initial distance, 2°/day | −11′ | +3′ |

The alternative in the first sextant row is 21° 4′. With the same final
20° 46′, it gives an 18′ advance. At the revised daily rate, allowing both
initial readings, moving the clock by up to ten minutes either way at the
three tested offsets, and applying either refraction assumption gives signed
estimates **from −11′ to +33′**. A negative estimate describes the sense of
the measured residual. The interval gives the sensitivity to the specified
choices. Its endpoints carry no assigned probability.

The earlier calculation from the 22 complete altitude–azimuth pairs had
about 30′ uncertainty. The repeated distances recover the log's test with a
different instrument and observable. Their spread still includes zero under
the revised motion, and the two instruments give opposite signs for the
November 23 motion deficit. These readings alone do not establish a positive
horizontal parallax.

### Geometry and conditions

The calculation uses Hipparcos places of the mouth of Pegasus (ε Pegasi),
the bright star of the Flying Vulture (α Aquilae), and the left shoulder
of Aquarius (β Aquarii), with proper motions and precession to the date.
The first sextant distances to ε Pegasi and α Aquilae were taken seven
minutes apart. Treating them as simultaneous gives two possible directions.
For each, propagate the comet toward ε Pegasi to 7:00. The distance of
18° measured to β Aquarii with the radius lies within 0.14° of one
solution and more than 9° from the other. The calculation uses the first.
[Star places](../examples/meridian-stars-catalog.csv)

Assume the Hven clock gives local apparent solar time, that the comet moves
at a constant hourly rate along the great circle to ε Pegasi, and that its
distance from Earth stays constant for these three hours. At each endpoint,
the parallax factor for stellar distance is the projection of the observer's
zenith vector onto the unit tangent pointing from the comet toward the star.
The difference between those factors converts the measured change to
horizontal parallax to first order. Initial directions come from the apparent
stellar distances. At the revised rate the comet's calculated altitude falls
from about 29° to 8°. For the standard-air column, raise both rays by Bennett's
refraction at 1010 hPa and 10 °C and remove the resulting change in their
separation. Weather, instrumental offsets, and the exact clock error for the
session remain unknown. [Refraction comparison](refraction-tables.md)

## Other evenings

On December 13 five sextant distances to Scheat of Pegasus close by 8′ in
105 minutes. The printed hourly motion of 2′ 20″ gives 4.1′ in that
interval. On December 31 the first and last distances close by 5′ in
190 minutes. The two daily motions in the note, 44′ and 40′, give 5.8′
and 5.3′. On January 2, 1578, the distances close by 3′ in 140 minutes,
beside the log's expected 4′. Each comparison uses its own evening and
reference star. [Timed distances and catalog identities](../examples/comet-1577-distances.csv)

## Reproduction

[Catalog release 1.4.7](https://github.com/sweisman/tychonides/releases/tag/tychonides-1.4.7) supplies the reviewed historical inputs.

The catalog review identifies 139 comet–star distances and links 123 to
specific clocks. It also links 68 altitude or azimuth values to clocks in
the individual observing accounts, and 32 more in the closing table. That
table recapitulates 16 observations and sometimes revises the time or azimuth.
Its entries count separately as reductions. Some early distances have only a
relative time or a clock described in prose. On December 14 one row lacks
altitude, and on December 31 one altitude has two printed readings. The
January 2 observation at 9:03:20 retains separate components in a single
source field. The closing table gives its own version. These limits matter
when selecting complete pairs or counting independent observations.

Run `python examples/comet_1577.py` for the historical comparisons, both
geometric solutions, and the clock and refraction sensitivity. To recreate
the input table from the [catalog](../resources/catalog/README.md), pass
`--catalog PATH/TO/tychonides.sqlite`. The selection uses the catalog's
observing-clock relationships and source dates. The alternate initial
distance is the adjacent source reading on p. 292
(`assertion-v13-aa9ff2712014ac3a6e32`). [Analysis and selection](../examples/comet_1577.py)

An [Ars Astronomica](https://arsastronomica.com/) project.
