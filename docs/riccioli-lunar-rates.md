# The Moon’s daily motion from two eclipses

How did an interval between lunar eclipses give Riccioli a rate for the Moon’s motion relative to its apogee? He adopted Boulliau’s count of complete revolutions and the angle remaining at the end. Dividing their sum by the elapsed time gives **13°03′53.938602″ per day**. Five of the six sexagesimal places after the degree agree with the printed daily rate. The annual rate agrees through the arcsecond. All three of Riccioli’s subsequent subtractions for the motion of the apogee reproduce to the last printed place. [*Astronomia Reformata*, book II, chapter XIII, p. 141](https://www.e-rara.ch/zut/content/pageview/141918)

## What the two eclipses supply

Riccioli reports the two lunar eclipses that Boulliau used in book 3, chapter 6 of the *Astronomia Philolaica*. One fell on 26 Thoth in year 366 of Nabonassar. The other was observed on March 3, 1635, by Boulliau in Paris, Hortensius in Amsterdam, and Gassendi. Boulliau put the times on the meridian of Uraniborg. In chapter X Riccioli gives Boulliau’s elapsed time as **736,404 days, 16 hours, 20 minutes, 5 seconds**. There he also reports Boulliau’s reduction of the two full moons to mean full moons, which changes the fractional day to 9 hours, 1 minute, 29 seconds for the calculation of the synodic month. Chapter XIII explicitly uses the original 16-hour figure for the anomaly. [Chapter X §8, p. 136](https://www.e-rara.ch/zut/content/pageview/141913) · [Chapter XIII §2, p. 141](https://www.e-rara.ch/zut/content/pageview/141918)

Here *anomaly* measures how far the Moon has advanced from its apogee, the direction in which it is farthest from Earth. An anomalistic revolution returns it to that direction. Boulliau assigns **26,725 complete revolutions plus 114°35′34″** to the interval. The eclipses provide the endpoints. The count and the remaining angle are astronomical reductions. Together they give 34,636,012,534 arcseconds in 63,625,364,405 seconds of time. Multiplying their ratio by 86,400 gives the daily motion in arcseconds. [Elapsed interval](../resources/catalog/search.html?q=assertion-sriccioli-astronomia-reformata-0e2cc621a9c26be35413) · [Revolution count](../resources/catalog/search.html?q=assertion-sriccioli-astronomia-reformata-919e899e936cf2e98c2c) · [Remaining angle](../resources/catalog/search.html?q=assertion-sriccioli-astronomia-reformata-9650002ecb3676df7fd4)

## How many printed places follow?

Read each string from left to right as degrees, minutes, seconds, thirds, fourths, fifths and sixths. Each place is one sixtieth of the preceding one. The calculation keeps exact fractions and displays the first six places without rounding. The annual entry uses the book’s 365-day common year and removes thirteen whole turns to give the remaining angle. [The 365-day multiplication, p. 140](https://www.e-rara.ch/zut/content/pageview/141917) · [The printed rates, p. 141](https://www.e-rara.ch/zut/content/pageview/141918)

| Period | From the eclipse interval | Printed anomaly | First differing place | Calculated minus printed |
| --- | --- | --- | --- | ---: |
| One day | 13 03 53 56 18 57 **58** | 13 03 53 56 18 57 **45** | Sixth | +0.00000104″ |
| 365 days | 88 43 07 **35** 22 40 33 | 88 43 07 **34** 20 51 43 | Third | +0.01717056″ |
| One hour | 0 32 39 44 50 **47** 24 | 0 32 39 44 50 **37** 24 | Fifth | +0.00004637″ |

Carrying the *printed* daily rate forward for 365 days gives **88°43′07″ 35 21 18 45**, still 0.01679182″ above the printed annual rate. The daily figure’s last place therefore accounts for only part of the annual difference. The 1665 print repeats the same daily and annual anomaly values in both tables on p. 141. [Recalculated rates and exact differences](figures/riccioli-lunar-rates.csv)

## How the apogee moves

The Moon’s motion in zodiacal longitude includes both its advance from apogee and the motion of apogee itself. Riccioli obtains the latter by subtracting the printed anomaly from the printed zodiacal motion for the same period. He had derived his daily zodiacal motion separately in chapter XII. The leading signs in the book’s annual rows are converted here at 30° per sign. [Daily motion in longitude, chapter XII](https://arsastronomica.com/works/giovanni-battista-riccioli-astronomia-reformata/) · [The subtractions, chapter XIII §4](https://www.e-rara.ch/zut/content/pageview/141918)

| Period | Printed zodiacal motion | Printed anomaly | Difference, also printed for the apogee |
| --- | --- | --- | --- |
| One day | 13 10 35 01 17 15 49 | 13 03 53 56 18 57 45 | 0 06 41 04 58 18 04 |
| 365 days | 129 23 02 49 50 20 00 | 88 43 07 34 20 51 43 | 40 39 55 15 29 28 17 |
| One hour | 0 32 56 27 33 13 10 | 0 32 39 44 50 37 24 | 0 00 16 42 42 35 46 |

The annual result is an advance of about **40°40′**. The six-place agreement in the subtraction establishes the arithmetic of the table. The precision of the historical rate also depends on the eclipse times and the adopted anomaly at each endpoint. Riccioli notes their different distances from apogee when discussing this pair and supplies no error estimate for them. [Chapter X §§8–10, p. 137](https://www.e-rara.ch/zut/content/pageview/141914)

## Reproduction

The [14 catalog inputs](../examples/riccioli-lunar-rates-inputs.csv) retain the two appearances of the daily and annual anomaly as separate source rows. Run `python examples/riccioli_lunar_rates.py` to regenerate the [exact comparisons](figures/riccioli-lunar-rates.csv). Add `--catalog downloads/tychonides.sqlite` to check the page, printed expression, unit, and exact value of every input against the release. [Calculation](../examples/riccioli_lunar_rates.py)
