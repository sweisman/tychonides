# Longomontanus’s 778 stars

Longomontanus says that he reduced the longitude of the Sun by more than a minute of arc and carried the same change into Tycho’s star catalog. He also says he dropped fractions of a minute from the places. The two books allow a direct test of that account. Of 755 pairs of longitudes that can be expressed in degrees in both books, 480 decrease by exactly 1′ and 246 by exactly 1½′. Together those two changes account for 726 pairs, or 96%. [*Astronomia Danica*, chapter on the fixed stars](https://arsastronomica.com/works/longomontanus-astronomia-danica/) · [Tycho’s *Progymnasmata*, catalog for 1600](https://arsastronomica.com/works/tycho-brahe-astronomiae-instauratae-progymnasmata/)

## Which entries correspond?

Both authors worked on the Uraniborg determinations. The books give the same succession of figures and stars, with a single addition in Longomontanus, the new star of 1600 as the nineteenth entry in Cygnus. Following the printed order within 45 figures accounts for all 778 entries in Longomontanus and all 777 in Tycho. Some coordinates lack an established zodiac sign or latitude direction in the catalog. Those rows retain both expressions, and each comparison uses the coordinates available for that purpose. [Crosswalk](../examples/stellar-catalog-identifications.csv) · [Selected quantities and catalog IDs](../examples/stellar-catalog-places.csv)

| Longomontanus less Tycho | Comparable entries | Median | Detail |
| --- | ---: | ---: | --- |
| Longitude | 755 | −1′ | 29 pairs have changes other than −1′ or −1½′ |
| Latitude | 762 | 0′ | 748 are within 1′ |
| Magnitude class | 768 | 0 classes | All agree to within one historical class |

Some individual longitude changes span an entire zodiac sign. For example, entries 13 and 14 in Sagittarius carry Sagittarius in Longomontanus and Capricorn in Tycho. The figures above include such differences as printed. Both catalogs place the stars at the completion of 1600. Their shared observing history means their difference measures the change between publications.

## Modern places and brightness

Verbunt and van Gent identify the entries of Tycho’s printed catalog with stars in Hipparcos. Their identifications use historical positions among other evidence. We retain their proposed counterparts and confidence codes, use their printed-catalog variants where available, and compare modern positions only for codes 1 and 2 with a measured proper motion. This selection favors counterparts that can be recognized in the historical sky. HIP 55203 has no entry in the new Hipparcos reduction. [Identification catalog and definitions](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/A%2BA/516/A28) · [Hipparcos new reduction](https://cdsarc.cds.unistra.fr/viz-bin/cat/I/311)

Propagating the Hipparcos positions by their recorded proper motions and precessing to the mean ecliptic at noon on December 31, 1600 (Julian), gives a median angular separation of **2.62′ for 746 Tycho entries** and **2.82′ for 743 Longomontanus entries**. These are distances on the sky. They include the effects of the original observations, their reduction and printing, the adopted epoch, and the four-century extrapolation of stellar motions. [Modern inputs](../examples/stellar-catalog-hipparcos.csv)

Historical magnitude classes run from 1 for the brightest to 6 for the faintest. The modern visual magnitudes in the identification catalog provide a reference for this ordinal scale.

| Historical class | Matched entries | Median modern visual magnitude |
| ---: | ---: | ---: |
| 1 | 11 | 1.0 |
| 2 | 42 | 2.1 |
| 3 | 145 | 3.3 |
| 4 | 258 | 4.1 |
| 5 | 172 | 4.6 |
| 6 | 126 | 5.2 |

Run the comparison offline with the supplied crosswalk, source quantities, and modern catalog. The optional selection step refreshes the historical values from the downloadable database. [Analysis script](../examples/stellar_catalogs.py)

```sh
python examples/stellar_catalogs.py --select downloads/tychonides.sqlite
python examples/stellar_catalogs.py --output stellar-catalog-differences.csv
```
