# From the meridian to the rising degree

Origanus gives a reader at latitude 51° two tasks. First, turn the Sun’s longitude into an argument in hours. Then add the time since noon and find which point of the ecliptic is rising. **A three-second difference in the addition changes the returned ascendant by two arcminutes** when the reader rounds at each step. [*Ephemerides Brandenburgicae*, introduction, pp. 279–281](https://arsastronomica.com/works/david-origanus-ephemerides-brandenburgicae/)

## Following the example into the next table

The [first proportion](origanus.md#time-from-noon) gives 2h40m56s at Taurus 12°42′. On p. 280 Origanus adds 17h48m25s of apparent astronomical time. His stated total is 20h29m24s. Adding the two entries gives 20h29m21s. Carry each into the Aquarius table on p. 345. At 4° the time is 20h25m22s. The next degree takes 246 seconds. Over the same interval the ascendant at 51° moves from Gemini 7°29′ to 8°46′, a step of 77′.

| Argument | Seconds since the 4° row | Tenth house, Aquarius | Ascendant, Gemini | Gemini if rounded only at the end |
|---|---:|---:|---:|---:|
| Printed total | 242 | 4°59′ | 8°45′ | 8°45′ |
| Sum of intervals | 239 | 4°58′ | 8°43′ | 8°44′ |

For the printed total, 242 × 60 / 246 gives 59′ to the nearest minute. Then 59 × 77 / 60 gives 76′, just as Origanus reports. For the summed intervals, multiplying 239 directly by 77 / 246 would give 75′. Rounding the tenth house first gives 74′. [Two calculations](figures/house-columns-example.csv)

The ascendant is the cusp of the first house. In this example Origanus carries its degree and minute into successive signs for the equal houses. His separate columns headed 11, 12, 2 and 3 give other geometrical cusps. They cannot replace the tenth house in the time lookup.

## How many minutes survive?

![Recovery of meridian minutes from the rounded ascendant across sixteen table groups, followed by the error from estimating the omitted latitude between neighboring tables.](figures/house-columns-lookup.png)

The original time comparison tested 2,160 steps in the shared tenth house. Here each of the 72 tables supplies 30 steps in each additional column. The two layouts differ.

| Printed pages | Columns besides time and the tenth house | Adjacent steps |
|---|---|---:|
| 299–346 and 359–370 | Three latitude groups, each with the ascendant in degrees and minutes and four other cusps in whole degrees | 27,000 |
| 347–358 | A single group with five minute-resolution cusps, each followed by its angular difference | 1,800 |

In the whole-degree columns 20,163 of 21,600 steps have two usable positions. **1,917 give the same whole degree** on successive rows. The step supplies no finer position for the reverse lookup. We keep the two headings printed as 22, at 8° on p. 300 and 30° on p. 312, under that label. Only the former offers 12 as an editorial alternative.

Of 7,200 steps with minute columns, 7,157 yield a difference in longitude on the shorter arc. Ten go backward. Requiring a positive angular step, an increasing clock and consecutive tenth-house degrees leaves **7,110**. For each, try all sixty whole minutes of a tenth-house degree, round the time to a second, recover the meridian minute and use that fraction of the cusp change. Round the cusp to minutes and reverse the proportion. Ties round upward. The starting minute returns in **364,992 of 426,600 trials**. In 2,227 steps every minute returns. If the cusp moves less than 60′, several meridian minutes can give the same rounded result. [By column](figures/house-columns-summary.csv) · [All steps and missing entries](figures/house-columns-steps.csv)

This tests the numerical lookup at printed precision. Large jumps in the signs can produce many distinct results even where the interpretation of a column is in doubt. The top panel shows just the ascendant, with 5,690 eligible steps. The remaining 1,420 tests use the other four minute columns in the single panels.

## What does a printed difference mean?

On pp. 347–358 the difference beside each cusp gives an increment in angular minutes from the preceding row. The first difference column on each page instead measures time. Of 1,800 angular increments, 1,768 have both a readable difference and usable longitudes at both ends. **1,742 agree exactly** with the subtraction. Using the catalog’s revised readings separately gives 1,759 agreements in 1,768 comparisons.

Two [worked proportions](figures/house-columns-proportions.csv) help distinguish the columns.

- On p. 285 the right-sphere example begins with Aries 3°19′. At 3° the ascendant is Cancer 2°32′ and the next step is 50′. The share for 19′ rounds to 16′, giving the printed Cancer 2°48′. The passage also prints 60′ with an editorial alternative of 16′ and closes with Aries 3°16′. Starting with 16′ would give Cancer 2°45′.
- On p. 286 the reader at 52°20′ starts at Taurus 8°36′. The text explicitly supplies Leo 22°17′ at 8°. The next row on p. 348 gives a difference of 40′. Its 36/60 share is 24′, giving Leo 22°41′. The table lacks a sign in its ascendant heading. The general test leaves the first twenty entries without an assigned sign. The worked example supplies its own sign for this particular calculation.

## A latitude between tables

On p. 298 Origanus tells readers without a table for their latitude to find the ascendant at the two neighboring latitudes and interpolate. The lower chart tests this advice by withholding each interior latitude in turn. Take the right sphere as 0°, use each tenth-house longitude from 0° through 359° once and round the proportional part to the nearest arcminute. Of 4,680 possible trials, 4,660 have all three positions. The median absolute difference is **5′** and 1,065 are within 1′. The gaps between latitudes vary.

The single panels have no latitude in each column heading. A separate trial treats the 52°20′ caption across the openings as applying to the whole series. With this extra latitude, the median absolute difference at 51° falls from 6′ to 3′. At 52°20′ itself it is 2′. The [latitude checks](figures/house-columns-latitude.csv) preserve the two assumptions separately.

On p. 305 the ascendant at latitude 16° changes sign to Cancer with Capricorn offered as an alternative. At Libra 9° the difference from the interpolated longitude is −10,791′ under the first sign and +9′ under the second. The printed reading stays in the figure. The size of the difference alone cannot establish a sign.

## Scope and reproduction

The catalog’s **33,245** historical ecliptic-point longitude inputs include 31,285 in the house tables, comprising 2,232 meridian arguments and 29,053 other cusp entries. Another 1,175 have printed pages between 373 and 606, and 785 have no printed page number. Their [contexts and counts](figures/house-columns-other.csv) include direction calculations, calendar entries, chart positions and conditional examples. They supply no further series of the same time and cusp columns.

The [column order](../examples/house_columns_order.csv) follows the edition. Each number is the one-based rank of a distinct catalog group on that page, ordered by quantity, expression with normalized spacing, original sign, revised sign and variant expression. Equal groups share a code. The [script](../examples/house_columns.py) verifies every multiplicity against the catalog and the meridian arguments against the [clock rows](../examples/origanus-house-rows.csv). A dash represents an empty cell or a sign marker. A star marks two composite sign-and-number readings on pp. 305 and 350 lacking a separate primary longitude quantity. Neither type supplies a numerical endpoint. The calculations use interpretation 0 first and retain interpretation 1 separately where present.

```sh
python examples/house_columns.py downloads/tychonides.sqlite
python -m unittest tests.test_house_columns
```
