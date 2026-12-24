# How much does one worksheet choice change the result?

A note in Tycho’s log says that the instrument used at Augsburg behaves differently at short separations. The edition records that the note and its table were written in the hand of Christianus Severini (Longomontanus). Other entries in the [observing logs](sources.md#thesaurus-observationum) let us test a rapid change in Saturn’s position, an attempt to use a star to check Mercury and the timing of two oppositions. These plots extend the [observing checks](observing-checks.md) and [planetary calculations](planetary-checks.md).

## Which way should the correction go at Augsburg?

![All 60 corrections are negative. Three supplementary additions lie above zero at 5, 10 and 20 degrees.](figures/worksheet-augsburg.png)

In X, pp. 19–20, changing from the table to the short-distance examples raises the corrected angle by **16′27″ at 5°**, **26′55″ at about 10°** and **46′50″ at about 20°**. Each comparison uses the same nominal argument. The shading marks the region that the note describes. The note reports variation even at similar angles, so the sign for an individual sight can remain uncertain. [Signed corrections and additions](figures/worksheet-augsburg.csv)

## How fast did Saturn’s separation change?

![Three clocks from 4h39m to 4h46m show falling altitude, increasing declination and decreasing distance from Aldebaran.](figures/worksheet-saturn.png)

In XI, p. 50, the heading identifies the distance from Aldebaran. It fell **165″ in three minutes**, then **180″ in four**. The average rates were −55″ and −45″ per minute of clock time. Declination rose 15″ in each interval. If the geometric separation stayed constant, Tycho’s refraction explanation would have to account for 345″ along the line of separation. The three approximate heights cannot apportion that change between the two lines of sight. [Clock groups and interval rates](figures/worksheet-saturn.csv)

## Can one offset reconcile the Arcturus columns?

![Differences between paired declinations on two evenings remain scattered across altitude after subtracting 20 arcseconds.](figures/worksheet-arcturus.png)

In XII, pp. 157–159, the observers turn to Arcturus to investigate Mercury’s refraction. They distinguish the directions toward Aries and the Whale, applying only half as much refraction to the more oblique distance toward the Whale. A change common to both Arcturus columns cancels in their difference. Here we test a **relative offset** held constant over both evenings.

- Six pairs on February 18 and 13 on February 19 have heights. The median first column minus second is +20″ on each evening. Omitting one of the 19 pairs in turn gives pooled medians from +17½″ to +20″. This range measures sensitivity to individual rows.
- Subtracting 20″ reduces the sum of absolute differences from 970″ to 900″. Individual differences still span −110″ to +140″. Predicting each omitted pair from the others leaves a median absolute difference of 50″. The original median absolute difference was 30″.
- The second declination column lacks a separate heading. The revolving quadrant is named for the **altitude** of Arcturus on the 19th. The Regulus check on the 18th spans 13°56½′ to 13°57½′ at a height the observers considered free of refraction. Neither passage securely assigns two instruments to the two Arcturus declination columns. A correction specific to either instrument remains undetermined.

| Evening in 1591 | Height span of Arcturus pairs | Mercury heights inside the span | Outside |
|---|---|---:|---:|
| February 18 | 3°20′–7°12′ | 8 of 17 | 9 |
| February 19 | 3°35′–18°45′ | 11 of 19 | 8 |

The figure uses the full edition readings. On the 18th the first four catalog heights retain whole degrees. Restoring the italic minutes in the edition gives 8°36′, 8°05′, 7°35′ and 7°05′. The third then lies above the span, reducing the catalog count of nine to eight. At 6h42m the page mentions the lesser quadrant, with 3°40′ on a continuation row. We leave its clock blank.

On the 19th **both objects reached 5°56′**, Mercury at 6h25m10s and Arcturus at 7h38m30s. Even this exact match leaves 73m20s between sights. The download gives the clocks relative to the nearest bracketing star heights wherever both clocks survive. It preserves the unusual 9h50½m Mercury entry at 2°45′, below the range. [Arcturus pairs and omissions](figures/worksheet-arcturus.csv) · [Both Mercury readings and the time gaps](figures/worksheet-mercury.csv)

## How does a gap become an opposition time?

![The point opposite the Sun crosses the retrograde path of Saturn before the reference hour, and Jupiter after it.](figures/worksheet-oppositions.png)

The [opposition worksheets](planetary-checks.md#when-did-saturn-and-jupiter-reach-opposition) use the simple Sun. Subtract the planet’s backward motion from its starting longitude and advance the point opposite the Sun by 59′08″ per day. The two lines meet at the stated gap divided by the sum of the motions, with a negative time if opposition has passed.

**Saturn, XIII, p. 29.** The crossing precedes H. 12 on February 15 by 10h18m47.6s. Extending the adopted 5′15″ daily motion from the 15th gives differences of −1.25″, +14.84″ and +181.88″ from the worksheet on the 13th, 17th and 22nd respectively, taking worksheet minus calculation. The [February positions](figures/worksheet-february.csv) list the 25th separately because its supporting cell lacks an assigned role in the catalog. Changing the gap by the stated 2′05″ inclination arc would move the time by 46m36s in either direction. The text associates the arc with the place.

**Jupiter, XIII, p. 43.** The stated 1°39′12″ gap puts the crossing 35h19m55.8s after H. 11 on October 15. The compact planet entry read as 6°06′50″ and the solar entry read as 4°27′00″ instead give 1°39′50″. The extra 38″ delay the crossing by **13m32s**. With the stated gap the implied solar entry is 4°27′38″. The worksheet subsequently subtracts 40″ for latitude, carrying 5°54′40″ to 5°54′00″. Subtracting those 40″ from the gap before timing would advance the crossing by 14m15s. These are sensitivity tests. The plot keeps the stated gap. [Alternative readings and elapsed times](figures/worksheet-oppositions.csv)

## Reproduce

The [script](../examples/worksheet_figures.py) reads the existing study CSVs and the SQLite catalog. The four minute fields and worksheet interpretations above are separate inputs. The [tests](../tests/test_worksheet_figures.py) check signs, missing cells, repeated calculations and source selections.

```sh
python examples/worksheet_figures.py downloads/tychonides.sqlite
python -m unittest tests.test_worksheet_figures
```
