# How many times did Tycho measure Mars?

When Tycho’s observers gave two places for Mars at the same hour, did they take a second sight, change a correction, or carry a result into a table? The distinction matters if we want to know what the observations tell us about the distance of Mars.

**On February 3, 1585, the calculation gives 20° 11′ 13″ of Leo. The comparison table gives 20° 11¼′.** A quarter of a minute is 15 seconds. The table differs by 2″. There is much more at stake in a note on the next calculation. Changing the reference star’s position would move Mars by **two whole minutes**, or 120″.

[Inspect the two days in volume X, PDF 924–926](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Primus.pdf#page=924) · [Try the corrections on a later worksheet](observation-lab.html#measurement)

## The reference star carries a correction

The February 3 and 4 calculations take the right ascension of the southern head of Gemini as 109° 56′. The note on [PDF 926](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Primus.pdf#page=926) proposes 109° 58′ because of refraction of the Sun’s rays. It says that the Mars longitude would increase by two minutes wherever that reference was used. On February 4 the calculated 19° 47′ 34″ appears as 19° 47½′, a change of −4″. Neither small change implements the proposed +120″.

The error could therefore enter **before the observer ever pointed the instrument at Mars**. A star position set using the Sun can carry the solar correction forward. Adding 120″ to every Mars record would be unjustified. We need the reference used on each occasion and evidence of when the new position took effect.

The same issue arises in December 1582. A [calculation in another hand](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Primus.pdf#page=457) explicitly discusses a two-minute increase through the stars and also changes the time of opposition. Subtracting the two final longitudes mixes those effects.

## Eleven pairs at the same hour

The [first review](mars-scale-geometry.md#which-corrections-are-written-down) examined 32 of 111 longitudes. This [second review](../examples/mars-longitude-review.csv) locates all 79 remaining entries in the four [Ars Astronomica editions](sources.md). It identifies the calculation or table in which each value appears. Where no amount or sign is given, the correction remains open. The catalog readings stay intact.

Twenty-one of the 79 have a companion at the same date and recorded time. One companion was already reviewed. The worksheet headings and the arrangement of the tables tie these eleven pairs together. The differences below are **summary minus working value**, in arcseconds. One January pair has identical expressions and no secure assignment of the two identifiers to the two occurrences. Reversing those identifiers changes nothing.

| Dates | PDF pages | Changes |
| --- | --- | --- |
| January 14, February 3 and 4, 1585 | X 911, 924, 926 | 0, +2, −4 |
| March 12 and 16, April 15, 1585 | X 948–949, 953–954 | 0, 0, 0 |
| April 5 and 8, 1589 | [XI 1274](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Secundus.pdf#page=1274) and [1280](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Secundus.pdf#page=1280) | 0, +3 |
| August 23, 24 and 29, 1593 | [XII 792–796](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Tertius.pdf#page=792) | 0, 0, +1 |

The changes are consistent with carrying a result into a comparison table at different precision. That interpretation comes from the layout. Other same-hour pairs contain explicit, much larger [changes in longitude](mars-scale-geometry.md#five-pairs-at-the-same-hour). Four seconds of agreement between entries says little about how accurately the instrument could measure the sky.

## Seven pairs across midnight

A day beginning at noon puts 2 a.m. at hour 14 of the preceding date. Compare the [morning of July 22, 1593](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Tertius.pdf#page=770) with [July 21 at hour 14](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Tertius.pdf#page=796). The detailed calculation and the table both give 17° 45′ 45″ of Pisces, the latter using ¾′. The latitude and comparisons with the planetary tables also travel with the calculation.

- The same twelve-hour conversion connects six morning entries with the summaries of July 21, 24 and 30 and August 10, 17 and 20. The existing clock rules already give the same instant in these six cases. The August 11 account reports a broken clock cord and directs the reader to equatorial distances for the times ([PDF 775](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Tertius.pdf#page=775)).
- The seventh series [begins before midnight on August 21](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Tertius.pdf#page=781). Its combined calculation uses hour 0½, while the collection has 12½ on August 21. The ordinary rule reads the first from noon, twelve hours earlier. The trial below reads it after midnight. Both give 13° 26′ 30″ of Pisces. The latitudes differ by 1″.
- On August 24 the observers explicitly prefer one longitude to an alternative obtained from the wing of Pegasus. Their combined result refers to an hour chosen to eliminate longitude parallax, with a 15″ adjustment in one contributing calculation. The table repeats the result. A zero final term does not mean that every input was independent of distance.

[All 18 links, times and exact angles](figures/optical/mars-repetitions.csv)

## Does repetition change the Danish fit?

Repeat the two-angle fit of the [Danish Mars theory](mars-scale-geometry.md). Give each printed date a total weight of one, split among its surviving rows. Reset the weights after each omission. The apogee marks the direction of the far end of the eccentric. Both columns of angles below are in **arcminutes**.

| Treatment | Entries | Dates | Change fitted to apogee | Root mean square discrepancy |
| --- | ---: | ---: | ---: | ---: |
| Original selection | 111 | 82 | +8.95′ | 8.43′ |
| Move only the August 21 half hour forward twelve hours | 111 | 82 | +8.81′ | 8.42′ |
| Remove one summary from each same-hour pair | 100 | 82 | +8.92′ | 8.43′ |
| Retain the working side of all 18 pairs | 93 | 76 | +9.55′ | 8.75′ |
| Retain the summary side instead | 93 | 77 | +9.06′ | 8.69′ |
| Remove both sides | 75 | 61 | +8.59′ | 9.58′ |

Only the second trial changes a clock. Keeping a different representative can change the date weights as well as the adopted hour. Removing both sides discards whole nights. **The fit changes little when the eleven same-hour repetitions are removed.** The wider range measures sensitivity to selection. It gives no count of independent sightings and no estimate of the distance of Mars.

## Where parallax is explicit

On [December 30, 1593, PDF 820](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Tertius.pdf#page=820), the entry immediately following 16° 2′ 23″ of Aries says that parallax is included. It gives no separate amount or direction there. Recovering the preceding steps would establish whether an additional correction would count an effect twice. Conversely, [March 1587, PDF 627](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Secundus.pdf#page=627) takes 3′ 55″ in altitude into **latitude**. Moving the longitude by that amount would change the wrong coordinate.

[Original selection](figures/optical/mars-audit.csv) · [Review by identifier](../examples/mars-longitude-review.csv) · [Refits](figures/optical/mars-repeat-fits.csv) · [Calculation](../examples/observational_checks.py)

Run `python examples/observational_checks.py downloads/tychonides.sqlite docs/figures/optical` with the analysis dependencies and catalog 1.4.15. The selection uses the printed clocks and Longomontanus’s parameters. No planetary ephemeris supplies the answer. The 18 links are editorial judgments that can be changed and tested separately.
