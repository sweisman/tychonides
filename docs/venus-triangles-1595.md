# Two triangles for the parallax of Venus in 1595

How large a parallax should Tycho allow when reducing his February 3 and 5 observations of Venus at about 12° altitude? The observing log gives the distance on February 4 and then converts it to an angular correction. The two diagrams on the same printed page preserve enough information to check both steps independently. [Original diagrams, *Opera Omnia* XII, p. 463](https://archive.org/details/operaomniaedidit12brahuoft/page/n476/mode/1up) · [Ars Astronomica edition](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-tertius/)

**The first triangle gives about 334.5 Earth radii, compared with 343 in the log.** The second can be checked with either distance. One Earth radius here is the distance from Earth’s center to its surface.

| Operation | Printed | Reconstructed from the stated inputs |
| --- | ---: | ---: |
| Earth–Venus distance BC, first triangle | 343 Earth radii | 334.475 Earth radii |
| Parallax at B, second triangle, retaining 343 | 9′20″ | 9′48.57″ |
| Parallax at B, carrying forward 334.475 | — | 10′03.58″ |
| Printed parallax less 6′ refraction | 3′20″ | 3′20″ |
| March 7 comparison at 3° altitude and 348 Earth radii | 9′52″ | 9′51.90″ |

## From angle to distance and back

**First triangle.** The diagram places A at the center of the drawn orb. The text gives BA = 1,112 and CA = 822 in terrestrial semidiameters, and angle BAC = 10°. The cosine rule gives BC = 334.475. Keeping both sides, an angle of 10.994° would yield 343. This inverse calculation shows the size of the discrepancy. The printed angle is 10°, and the separate 2°50′ in the preceding line is the corrected anomaly. [Printed inputs](../examples/parallax-inputs.csv)

**Second triangle.** The letters start afresh. A is Earth’s center, C the observer, and B Venus. The diagram specifies CA = 100,000, BA = 34,300,000, and angle CAB = 78°. It therefore carries forward exactly 343 Earth radii. From those sides and their included angle, `tan(CBA) = sin(78°) / (343 − cos(78°))`. The result is 28.57″ above the printed angle. The text also calls 12° the observed altitude. Using that convention gives `asin(cos(12°) / 343)`, or 9′48.21″. The choice of angle changes the reconstruction by 0.35″. Both discrepancies remain visible in the printed witness. [Calculations and signed differences](figures/venus-1595-triangles.csv)

**Applying the correction.** The left column subtracts 6′ of refraction, taken approximately midway between the solar and stellar values, from 9′20″ of parallax. It carries 3′20″ into additions of 2′40″ in longitude and 2′ in latitude. Those are the increments printed for the February 5 place in the right column. The separately revised February 3 calculation adds 3′30″ and 2′40″. A marginal note records a later choice of stellar refraction for Venus. [February reductions and marginal note](https://archive.org/details/operaomniaedidit12brahuoft/page/n476/mode/1up)

The March 7 calculation uses 348 Earth radii and 3° altitude. Its recomputed parallax rounds to the printed second. Stellar refraction is now 12′30″ and exceeds the printed parallax by 2′38″. The log adds 32″ in longitude and subtracts 2′30″ in latitude. This second case shows how the balance can reverse at low altitude. It supplies a separate calculation without establishing which input produced February’s 9′20″. Run `python examples/venus_reductions.py` to reproduce the table. [March 7 reduction, p. 468](https://archive.org/details/operaomniaedidit12brahuoft/page/n481/mode/1up) · [Reduction script](../examples/venus_reductions.py)
