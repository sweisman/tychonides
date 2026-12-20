# Which stars can be compared in 1859?

Both observatories recorded **Spica** in transit and on the circle in May, June, July, August, November and December. For **γ Draconis**, the four series overlap in February alone. That difference matters when the question is whether the apparent displacement changes with the seasons.

This first inventory uses the [Greenwich and Paris observing books](data-sources.md#greenwich-and-paris-stellar-observations-for-1859) and [Main’s memoir](https://articles.adsabs.harvard.edu/pdf/1861MmRAS..29..169M). The records are available in [catalog 1.4.12](../resources/catalog/README.md#download).

## A first check of common stars

Each of the first four columns counts **distinct printed dates** for the named star. The last column counts months in which all four series have a dated entry. Observations can fall on different days within a month. Greenwich contributes the concluded central-wire time and the apparent zenith distance south. Paris contributes the observed transit and the Gambey circle reading.

| Greenwich and Paris names | Greenwich transit | Greenwich circle | Paris transit | Paris circle | Months in common |
| --- | ---: | ---: | ---: | ---: | ---: |
| Spica · L’Épi | 42 | 27 | 60 | 20 | 6 |
| Arcturus | 25 | 21 | 54 | 19 | 5 |
| Regulus · Régulus | 21 | 15 | 40 | 20 | 5 |
| Pollux | 13 | 9 | 47 | 15 | 5 |
| Capella · La Chèvre | 9 | 9 | 31 | 31 | 5 |
| α Cygni · α Cygne | 14 | 14 | 32 | 23 | 5 |
| Aldebaran · Aldébaran | 23 | 10 | 58 | 24 | 4 |
| α Lyræ · Véga | 14 | 7 | 48 | 19 | 4 |
| α Orionis · α Orion | 16 | 10 | 57 | 25 | 4 |
| Sirius | 12 | 11 | 46 | 12 | 3 |
| Rigel | 20 | 13 | 46 | 5 | 3 |
| α Andromedæ · α Andromède | 15 | 13 | 29 | 15 | 3 |
| Procyon | 14 | 9 | 55 | 23 | 2 |
| Antares · Antarès | 7 | 5 | 30 | 23 | 2 |
| Fomalhaut | 5 | 5 | 4 | 5 | 1 |
| γ Draconis · γ Dragon | 11 | 12 | 6 | 6 | 1 |

The selection uses the plain star labels in the table, with trailing leaders removed. Entries carrying additional designations, reflection marks or lower-passage labels fall outside this count. The separate Reflex Zenith Tube series and Paris movable-wire observations also fall outside it. The screen includes qualified expressions. It gives a lower bound on the number of common stars and says nothing yet about independence, calibration or the precision of a fitted constant.

## How does Main’s table relate to the Greenwich settings?

The [Greenwich observations](https://books.google.co.uk/books?id=ZLY0AQAAMAAJ&pg=PP5), section D, pp. 62–67, give 162 apparent north zenith distances on 84 dates. Matching the star, date and printed hour links all 78 entries in Main’s Table I for 1859 to left and right settings. Six dates have a single setting and no corresponding Table I entry. They are February 1, August 12, September 17, November 16, December 15 and December 19.

On 76 of the 78 matched dates, the simple average of the two Greenwich settings is within 0.005″ of Main’s entry. The two exceptions are below. The difference is Main’s figure minus that average.

| Date | Greenwich page | Left | Right | Average | Main, p. 177 | Difference |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| March 8 | D 62 | 78.51″ | 79.37″ | 78.940″ | 78.91″ | −0.030″ |
| June 16 | D 63 | 97.37″ | 101.12″ | 99.245″ | 99.63″ | +0.385″ |

June 16 starts group 96. The six Table I entries total 612.29″, giving 102.05″ to two decimal places. Table II prints 102.85″. Substituting the June 16 Greenwich average would lower the calculated group mean further. The setting comparison therefore leaves the discrepancy unexplained. All other 1859 groups agree within 0.005″. The catalog preserves both publications and leaves [Main’s equations](aberration-1859.md#what-did-main-actually-measure) intact.

## What the counts include

| Source | Quantities | Exact numerical values | Expressions awaiting interpretation |
| --- | ---: | ---: | ---: |
| Main, 1859 entries and calculation context | 366 | 366 | 0 |
| Greenwich | 144,163 | 135,638 | 8,525 |
| Paris XV | 88,800 | 86,302 | 2,498 |
| **Total** | **233,329** | **222,306** | **11,023** |

Each quantity represents one printed field or compound reading. The counts include instrument checks, correction terms, earlier steps and published results of the same calculation. The 38,564 groups include calibration and reduction rows. Neither count measures independent observations. An exact conversion of a value in its printed unit gives no assurance about observing error.

Greenwich section A, column 19, contributes 170 adopted clock errors at 0h, 87 daily rates and one separate editorial proposal. A clock correction can apply to several transits. The [source checks](catalog-record-audits.md#historical-selections-in-1412) also establish numerical values for six apparent right ascensions of Polaris and 55 north polar distances. These interpretations leave the counts of stellar observations unchanged.

Greenwich uses a centered decimal point and the Paris registers use a comma. A missing degree or hour, uncertain sign or qualified numeral can prevent conversion. The original expression remains available. The Paris [errata on p. 367](https://www.persee.fr/issue/aopo_2022-8635_1861_num_15_1) supply six numerical corrections or additions and one instruction to delete a collimation entry. The original fields remain separate. No earlier Greenwich observing year enters the sample. Main’s eight-year solution supplies historical context only.

The next check is to trace the clock stars and circle zero points for the same observing sessions. Spica’s six months make a useful starting point for following those dependencies. The [two-observatory test](aberration-1859.md#the-two-observatory-test) also needs stars with different predicted displacements, a wider identification review and an explicit treatment of shared calibration.

## Reproduce the checks

Run [the inventory script](../examples/observatories_1859.py) with a local
SQLite catalog that includes the three sources. The script reads the dated
fields and the links between settings, Table I and Table II. It reports the
months by number and compares exact fractions before rounding for display.

```sh
python examples/observatories_1859.py path/to/tychonides.sqlite
```
