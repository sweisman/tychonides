# What could a reader learn from the Sun?

David Origanus shows how a reader at 54° north could find the length of a day with the Sun in Scorpio, using two entries in a table and a single proportion. A reader at 51° could use a different table to turn the Sun’s position into a time argument. Running the calculations in both directions reveals which digits a reader could recover.

[Length of day](#length-of-day) · [Time from noon](#time-from-noon) · [Sunday letters](#sundays-in-1700) · [Rising and setting](#where-the-sun-rose) · [*Ephemerides Brandenburgicae*, introduction](https://arsastronomica.com/works/david-origanus-ephemerides-brandenburgicae/)

![Daylight at three latitudes, rising angles from the east point, rounding near the end of a degree and the two calendar tables across 1700.](figures/origanus.png)

## Length of day

On p. 90 the Sun stands at [Scorpio 14°20′](../resources/catalog/search.html?source=origanus-ephemerides-brandenburgicae&id=assertion-soriganus-ephemerides-brandenburgicae-e3eaee11dbfd728808d7). The table gives half the night as 7h30m at 12° and 7h35m at 15°. The Sun has gone 140 of the 180 arcminutes between those rows. Its share of the extra five minutes is 3m53⅓s.

Origanus rounds this increment to four minutes. Twice 7h34m gives a night of 15h08m, leaving **8h52m of daylight**. Keeping the fraction until the end gives 8h52m13⅓s.

The [1,302 cells on pp. 91–93](figures/origanus-daylight.csv) cover 42 latitudes and 31 positions from equinox to solstice. When the Sun is north of the equator the interval is half the day. When it is south the same entry gives half the night. We use the center of the Sun on a level horizon without refraction.

For longitude λ and tilt ε the declination δ satisfies sin δ = sin ε sin λ. At latitude φ the half-day in hours is arccos(−tan φ tan δ) in degrees divided by 15. With the first tilt of the rising tables, 23°28′, **1,099 of 1,302** printed intervals agree within half a minute. The median absolute difference is 15.66 seconds of time. With 23°31′30″, 1,069 of 1,300 comparable entries fall within that interval. At the highest latitude two positions have no horizon crossing under that assumption. These counts alone cannot identify the exact calculation.

The sharp change on the 65° curve comes from a printed half-night of 6h38m at 63° past the equinox. The edition also gives 9h38m. The two versions imply days six hours apart. The figure retains the first reading and the export separates all three such alternatives on p. 93.

## Time from noon

At latitude 51° on p. 279, Origanus finds [2h38m10s](../resources/catalog/search.html?source=origanus-ephemerides-brandenburgicae&id=assertion-soriganus-ephemerides-brandenburgicae-c64f74fce2512c8d91e7) against Taurus 12° and 2h42m07s against 13°. The difference is 237 seconds. His proportion for 42′ gives 165.9 seconds, rounded to 166. Adding that amount gives **2h40m56s**. In reverse, 166 × 60 / 237 returns 42′01.52″. The printed proportion calls the 42 units seconds in one place. The starting longitude and the proportional part both support minutes of arc.

This is the lookup argument to which the reader adds an apparent astronomical time. It cannot date a sight on its own. Page 336 puts the time and its difference first, then the tenth house, the meridian position. Houses 11 and 12, the ascendant and houses 2 and 3 follow for the different latitudes. Using any one of those later columns in place of the shared tenth house would change the question.

The [six sets of twelve tables on pp. 299–370](figures/origanus-houses.csv) give 2,160 adjacent steps. Four incomplete times affect eight steps, two steps go backward in time, and one ends with a printed 20 after 29. In **all 2,149 remaining steps**, rounding the interpolated time to the nearest second and reversing it to the nearest arcminute recovers every input minute from 0 through 59. Of those steps 2,147 also have a readable difference, of which 2,126 equal the subtraction exactly. Repeated tables test consistency of printing.

At finer resolution the distinction matters. For the 237-second step, half a second of time represents 7.59″ of longitude. The last seven whole arcseconds round to the time of the next degree. The chart counts those final seconds across the six sets of tables. For each of the 30 steps in Taurus on p. 336 the count is seven. Across all signs 2,139 steps carry six, seven or eight arcseconds into the next degree. We round ties upward and use the adjacent arguments throughout, leaving the printed differences available for comparison.

The [second lookup](origanus-houses.md) carries Origanus’s example through to the ascendant and checks 28,800 additional steps. It also tests his advice for a latitude between tables.

## Sundays in 1700

In part I, chapter III, Origanus numbers the solar cycle from 1 to 28. The year 1700 is number 1. His Julian table gives **G then F**. The Gregorian table ending in 1699 gives C then B for that cycle number. The table beginning in 1700 gives **D then C**.

Assign A to January 1 and repeat A through G. A leap year uses two letters, changing at the intercalation in February. Gregorian 1700 was a common year. January 1 was Friday, so the first Sunday was January 3. **C serves for the entire year.** The second letter in the new pair agrees with that calculation. The table heading alone leaves the treatment of the pair unstated.

The [year-by-year comparison](figures/origanus-calendar.csv) checks all 300 years from 1500 through 1799 by weekday arithmetic, extending the Gregorian rule backward for comparison. The Julian letters agree throughout. Two Gregorian century years, 1500 and 1700, need a single letter. At cycle 17 the first Gregorian table gives C D in the reverse of the calculated order D C, affecting seven years including 1688. We transcribe the letter rows separately from the numerical inputs and editorial alternatives in the catalog. No calendar is assigned to an undated observation.

## Where the Sun rose

Origanus measures amplitude along the horizon from due east. We take north as positive. He explicitly names the Prutenic and Tychonic calculations for Frankfurt an der Oder. At latitude 52°20′, p. 217 gives the amplitude A for two tilts. Page 219 gives the ascensional difference D for the same positions. For a level horizon,

- sin A = sin δ / cos φ
- sin D = tan φ tan δ
- oblique ascension = right ascension − D, wrapped to one turn.

The rising curve reverses sign in the southern half of the year. The graph shows the same geometry at 30° and 65° north. Only the 52°20′ series has printed points here.

Both pairs of pages giving oblique ascension have headings that specify **23°31′30″**. Comparing the same positions under the two tilts that Origanus has just used gives a different pattern in the two openings.

| Pages | Readable positions | Median absolute difference at 23°28′ | At 23°31′30″ |
| --- | ---: | ---: | ---: |
| 220 | 186 | 5.03″ | 217.69″ |
| 221 | 183 | 5.05″ | 212.82″ |
| 222 | 185 | 216.71″ | 1.19″ |
| 223 | 186 | 227.73″ | 1.25″ |

![In the first pair of pages the points for 23 degrees 28 minutes lie close to zero across the zodiac. In the second pair the points for the larger tilt follow zero.](figures/origanus-ascensions.png)

Each dot compares one oblique ascension with a calculation at the indicated tilt. Triangles at the edge mark differences beyond 12′. The first opening follows the smaller tilt more closely, the second the larger. The difference persists across both halves of the ecliptic. This test does not establish how the headings came to be printed. The [solar canons](figures/origanus-horizon.csv) retain the four unreadable entries, repeated sign boundaries and editorial alternatives. Differences are signed from the calculation to the printed entry, using the shorter arc.

Pages 225–233 attribute **623 further amplitudes** to the stellar catalogs of Copernicus and Tycho. The [stellar check](figures/origanus-stars.csv) derives the absolute declination from each amplitude and compares the resulting difference with the adjacent column. Of 621 comparable pairs, 578 agree within 1′. Independently, oblique descension minus oblique ascension should equal twice the signed difference. Of 621 cases with usable signs and angles, 575 close within 1′. These are internal checks on table columns. They do not require a modern identification for a star.

## Reproduction

Run `python examples/origanus_checks.py downloads/tychonides.sqlite --plot`. The [calculation](../examples/origanus_checks.py) uses the [released catalog](../resources/catalog/README.md) and the edition’s [daylight column order](../examples/origanus-daylight-rows.csv) and [house rows](../examples/origanus-house-rows.csv). These selections preserve printed numerical order where the catalog identifies only a row or page. The calculation checks every value and multiplicity within its group. Equal entries share the group citation. The Sunday-letter sequences come from the three letter tables in chapter III.

[Coordinate tables](ecliptic-coordinate-tables.md) · [Transferring a time between meridians](meridian-transfer.md) · [All studies](studies.md)
