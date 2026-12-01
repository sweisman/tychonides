# Riccioli’s distances between the fixed stars

Riccioli describes the distances between fixed stars as permanent. He sets
his and Grimaldi’s sextant observations beside Tycho’s, distances quoted
from other observers, and distances calculated from published coordinates.
For Sirius and Procyon, for example, the later book gives 25° 41′ 30″ from
Tycho’s correspondence, 25° 41′ 50″ from a calculation using Tycho’s
equatorial coordinates, and 25° 40′ 30″ from Tycho’s ecliptic coordinates.
Riccioli’s own entries give 25° 41′ 40″ and 25° 42′, and two entries
ascribed to Gassendi give 25° 40′ and 25° 42′. The Hipparcos separation
at epoch 1650 is approximately 25° 41′ 41″. [*Almagestum Novum*,
pp. 425–426](sources.md) · [*Astronomia Reformata*, p. 222](sources.md)

The input covers all 616 separations in the *Almagestum* collection and all
1,019 in the *Reformata* collection. Twenty-five cataloged separations in
the surrounding *Almagestum* pages belong to a separate chapter on coordinate
methods. Both stellar endpoints have identifications for 961 occurrences.
One of these prints a blank seconds cell, leaving 960 numerical comparisons.
There are 191 different identified pairs with values in the earlier
collection and 244 in the later one. Of these, 137 occur in both books.
[Source-linked selection](../examples/riccioli-star-distances.csv)

| Book and role of the value | Compared occurrences | Median printed minus modern | Median absolute difference |
| --- | ---: | ---: | ---: |
| *Almagestum*, adopted | 323 | −0.25′ | 1.08′ |
| *Almagestum*, historical input | 69 | −0.19′ | 1.11′ |
| *Almagestum*, alternative | 2 | −0.87′ | 0.87′ |
| *Reformata*, recorded reading | 262 | −0.25′ | 1.22′ |
| *Reformata*, adopted | 157 | −0.25′ | 1.17′ |
| *Reformata*, calculated | 138 | −0.15′ | 1.37′ |
| *Reformata*, historical input | 9 | −0.46′ | 1.37′ |

The signed difference uses the printed angle minus the modern separation at
1650. At some pairs the differences are much larger than the medians. For
example, the *Reformata* gives 24° 38′ 15″ under Gassendi for the tail of
Leo and the heart of Scorpius and follows it with a proposed 24° 39′ 45″.
The difference from Denebola–Antares at 1650 is about −54.8° for either
reading. The source labels, both numbers and the identification are retained
for inspection. The full table also preserves repeated reports and
alternative readings. An occurrence can repeat another author’s published
angle or repeat the same angle under the other star. The medians describe
the compared entries. [*Astronomia Reformata*, p. 225](sources.md)

## Beside Tycho’s own stars and distances

Tycho’s ecliptic catalog provides a second comparison for 379 occurrences
in the *Almagestum* and 551 in the *Reformata*. In each book the median
absolute difference from the separation of his catalog positions is 0.90′.
Fifty-seven and 65 occurrences, respectively, also have a counterpart among
the directly printed distances in the existing Tycho study. The calculation
returns every matching Tycho quantity ID for a pair. An angle calculated
from coordinates and a directly quoted distance have different evidentiary
roles. [Tycho’s distances and log observations](star-distances.md) ·
[Tycho’s catalog positions](../examples/stellar-catalog-places.csv)

The identifications use the printed name or a constellation-qualified
description and the corresponding historical catalog entry. For example,
Riccioli identifies the shoulder of the Lesser Bear as the ancient Cynosure,
Kochab. He distinguishes it from the present pole star in the tail. A bare
anatomical term such as “the leg” can remain unidentified. Angular agreement
was excluded as a means of assigning identities. [Riccioli’s editions](sources.md)
· [Historical catalog identifications](../examples/stellar-catalog-identifications.csv)
· [IAU Working Group on Star Names](https://www.pas.rochester.edu/~emamajek/WGSN/IAU-CSN.txt)

Each modern position uses Hipparcos proper motion from epoch 1991.25. Since
the compilation seldom supplies an individual observing date, the row-level
results include both 1600 and 1650. Their largest difference for a matched
pair is 1.86′. Neither calculation applies an atmospheric correction or
models the position of an individual star within the aperture of a historical
instrument. Riccioli marks some less often observed readings with an
asterisk and suggests a possible error of two or three minutes. The printed
mark remains with the entry. [Hipparcos new reduction, VizieR I/311](https://cdsarc.cds.unistra.fr/viz-bin/cat/I/311)

Run `python examples/riccioli_star_distances.py --catalog downloads/tychonides.sqlite`.
Add `--rows` for all occurrences, both reference epochs, Tycho’s comparisons
and the unresolved endpoints. The catalog check verifies Riccioli’s readings,
the Tycho positions and printed distances used for comparison, and, from
release 1.4.8, the reviewed endpoint identifiers.
[Calculation](../examples/riccioli_star_distances.py)
