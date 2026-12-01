# Printed predictions for the Moon and planets

**In plain terms.** Beside his own observations, Tycho wrote down where the
astronomical tables of his day said each planet should be. This study measures
how far each table stood from the place Tycho recorded, and holds a modern
ephemeris to the same test. The [plain-language guide](plain-language.md)
explains the terms.

Tycho’s logs print positions computed from the tables and ephemerides of his
day beside his own observations. This study collects every such longitude and
latitude of the Moon and the five planets, 612 in all from 1563 to 1601. Each
is measured first from the log’s own value for the same date. The modern JPL
DE441 ephemeris is measured from the log in the same way. It then stands in
for the log on the dates where the study has no log value.

The [Mars opposition study](mars-oppositions.md) compared the predictions
printed near nine oppositions of Mars. This study adds the other bodies and the
rest of the logs.

![Printed longitudes minus the log’s longitudes for each planet, by table or ephemeris](figures/printed-predictions.png)

A filled marker measures a prediction from the log. The study has a log value
for 258 of the 286 longitudes shown. The other 28 are open markers measured
from DE441.

## The modern ephemeris against the log

Before DE441 stands in for the log anywhere, it is measured against the log.
DE441 is fitted to modern measurements and uses none of Tycho’s, so his logs
test it independently. Each cell is DE441 minus the log, in arcminutes, on the
dates where the log prints the hour of every value it gives. The ephemeris is
read at those hours.

| Body | Quantity | Dates | Mean | Median size | Largest |
| --- | --- | ---: | ---: | ---: | ---: |
| Mercury | Longitude | 2 | −4.0 | 4.0 | 5.0 |
| Mercury | Latitude | 2 | −1.0 | 1.0 | 1.8 |
| Mars, away from opposition | Longitude | 9 | +6.0 | 4.5 | 46.9 |
| Mars, away from opposition | Latitude | 9 | +2.7 | 1.8 | 28.6 |
| Mars, near opposition | Longitude | 31 | −0.1 | 0.8 | 12.4 |
| Mars, near opposition | Latitude | 29 | −0.8 | 2.0 | 9.3 |
| Jupiter | Longitude | 1 | +0.1 | 0.1 | 0.1 |

Near the oppositions of Mars, where the log is densest, DE441 lies a median of
0.8′ from Tycho’s longitude on 31 dates. The two largest differences both fall
in 1578: 47′ in longitude on September 15 (*Opera Omnia* X, p. 63) and 29′ in
latitude on October 23 (X, p. 65). Apart from those two, no difference exceeds
12.4′. The samples for Mercury and Jupiter are one or two dates. The
[check file](figures/printed-predictions-ephemeris-check.csv) holds these
numbers.

Venus and Saturn have no row, because the log prints no date of theirs with
the hour of every value. Venus has one date with a printed hour, September 27,
1591, but the log prints a second longitude for that day without an hour, 3°
from the first. The [longitudes](#longitudes) section gives both. Saturn’s log
values carry no hour. Saturn moves at most 3′ in twelve hours, so noon serves:
there DE441 lies a median of 2.5′ from the log’s longitude of Saturn on 18
dates, and within 3′ on 15 of them.

## Main results

- **In longitude the ephemeris lies closer to the log than any table.** Body
  by body, the median difference of DE441 from the timed log values is 0.1′ to
  4.5′, and for Saturn it is 2.5′ at noon. The closest table medians are 4′
  for Saturn (Copernicus, 14 predictions), 8′ for Jupiter (Prutenic, three),
  14′ for Mercury, and 17′ for Mars away from opposition (both Copernican).
  The largest is 3.6°. The dates of the two sets differ, so this compares
  sizes and is not a matched test.
- **For Mars, the Copernican difference depends on where Mars is.** More than 60
  days from an opposition, the 13 Copernican longitudes have a median
  difference of 17′ from the log, and the largest is 58′. Near opposition the
  median is 1.9°. The Alphonsine medians are 1.4° and 3.6°. Measured from
  DE441 the Copernican medians are 20′ and 1.9° and the Alphonsine ones 1.6°
  and 3.6°.
- **Mercury in February 1592.** On the two dates where the log prints its
  hours, the Copernican longitudes are 8′ ahead of the log and 14′ behind it.
  The Alphonsine ones are 31′ and 83′ ahead. DE441 lies 3′ and 5′ from the log
  on those dates.
- **Jupiter.** Six of the seven Alphonsine longitudes with a log value fall
  16′ to 106′ behind the log, and the seventh is 1′ ahead. The Copernican ones
  lie between 33′ behind and 25′ ahead of it, and the Prutenic ones between 8′
  behind and 11′ ahead.
- **Saturn.** The log has a value for 17 of the 18 Alphonsine longitudes and
  14 of the 15 Copernican ones. From 1586 to 1595 the sixteen Alphonsine
  longitudes run 2.2° to 3.2° ahead of the log. The one of March 1570 runs 28′
  ahead. The Copernican longitudes of 1585 to 1594 stay within 12′ of the log,
  with a median of 4′. The four Prutenic ones lie 5′ to 22′ ahead.
  Leovitius’s longitude of September 1590 runs 3.0° ahead, and Maestlin’s two
  of August and September 1590 are 14′ and 12′ ahead.
- **Saturn’s latitudes rest on the ephemeris alone.** The study has no log
  latitude for Saturn. The seven Copernican latitudes of 1591 lie 53′ to 61′
  south of DE441. The eight Alphonsine latitudes stay within 7′. Maestlin’s
  two of 1590 lie 27′ and 32′ south.
- **Venus on September 27, 1591.** The log prints its own longitude of Venus
  twice, 3° apart. The study counts both, which moves the Alphonsine and
  Copernican longitudes of that day from 32′ and 31′ behind the log to 122′
  and 121′ behind it. The [longitudes](#longitudes) section gives the detail.
- **In May 1564 the log and the ephemeris part.** The log’s own longitudes of
  that day lie 91′ to 107′ from DE441, so the two measures rank the
  ephemerides of Stadius and Carelli differently. The
  [section below](#may-1564) gives both.

## Longitudes

Each cell is the printed value minus a reference, in arcminutes: first the
log’s own value for the same date, then DE441. The log columns cover the
predictions with a log value. The DE441 columns cover every prediction.

| Body | Source | Predictions | With a log value | From the log: mean | Median size | Largest | From DE441: mean | Median size | Largest |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Mercury | Alphonsine | 7 | 7 | +88 | 61 | 179 | +84 | 45 | 167 |
| Mercury | Copernicus | 3 | 3 | +4 | 14 | 17 | +14 | 11 | 38 |
| Mercury | Prutenic | 6 | 6 | +75 | 97 | 112 | +38 | 89 | 99 |
| Mercury | Leovitius | 4 | 4 | +28 | 60 | 179 | +6 | 55 | 166 |
| Mercury | Maestlin | 4 | 4 | +57 | 69 | 112 | +37 | 37 | 99 |
| Venus | Alphonsine | 7 | 7 | −55 | 37 | 122 | −24 | 20 | 82 |
| Venus | Copernicus | 6 | 6 | −62 | 66 | 121 | −22 | 35 | 53 |
| Venus | Stadius | 2 | 1 | −126 | 126 | 126 | −20 | 20 | 21 |
| Venus | Carelli | 2 | 1 | −57 | 57 | 57 | +48 | 48 | 48 |
| Mars, away from opposition | Alphonsine | 25 | 21 | −12 | 85 | 212 | −38 | 94 | 227 |
| Mars, away from opposition | Copernicus | 13 | 13 | −3 | 17 | 58 | −5 | 20 | 37 |
| Mars, away from opposition | Prutenic | 10 | 8 | +12 | 124 | 193 | +34 | 126 | 240 |
| Mars, away from opposition | Stadius | 8 | 6 | +42 | 62 | 110 | +40 | 32 | 96 |
| Mars, away from opposition | Leovitius | 1 | 1 | −156 | 156 | 156 | −170 | 170 | 170 |
| Mars, away from opposition | Carelli | 3 | 1 | −160 | 160 | 160 | −64 | 65 | 66 |
| Mars, near opposition | Alphonsine | 57 | 55 | +81 | 216 | 355 | +89 | 219 | 318 |
| Mars, near opposition | Copernicus | 50 | 48 | −60 | 112 | 335 | −57 | 111 | 335 |
| Mars, near opposition | Prutenic | 10 | 10 | +2 | 57 | 140 | +21 | 37 | 124 |
| Jupiter | Alphonsine | 8 | 7 | −56 | 49 | 106 | −59 | 66 | 112 |
| Jupiter | Copernicus | 5 | 4 | −2 | 18 | 33 | +4 | 19 | 33 |
| Jupiter | Prutenic | 4 | 3 | +2 | 8 | 11 | +10 | 10 | 14 |
| Jupiter | Stadius | 2 | 1 | −90 | 90 | 90 | +1 | 1 | 1 |
| Jupiter | Carelli | 2 | 1 | −130 | 130 | 130 | −39 | 39 | 39 |
| Saturn | Alphonsine | 18 | 17 | +159 | 176 | 192 | +150 | 174 | 189 |
| Saturn | Copernicus | 15 | 14 | −2 | 4 | 12 | −1 | 6 | 33 |
| Saturn | Prutenic | 4 | 4 | +16 | 18 | 22 | +12 | 14 | 16 |
| Saturn | Stadius | 2 | 1 | −144 | 144 | 144 | −37 | 37 | 37 |
| Saturn | Leovitius | 2 | 1 | +177 | 177 | 177 | +167 | 167 | 176 |
| Saturn | Maestlin | 4 | 2 | +13 | 13 | 14 | +9 | 11 | 11 |
| Saturn | Carelli | 2 | 1 | −7 | 7 | 7 | +100 | 100 | 100 |

“Near opposition” means within 60 days of an opposition in Longomontanus’s
table, the window of the opposition study. The sources are named as the log
names them, and the catalog’s
[model names](catalog-data-dictionary.md#model-names-schema-7-and-later)
define each. Stadius, Leovitius, Maestlin, and Carelli published ephemerides.
The others are tables. The log keeps “Copernicus” and “Prutenic” apart, and so
does this page, although the Prutenic Tables rest on Copernicus’s models. The
log’s headings over three tables for Mercury describe Leovitius’s values as
from the Alphonsine calculation and Maestlin’s as from the Prutenic.

The samples cover different years, so two rows are not a like-for-like test of
two sources. The Copernican and Prutenic rows for Mars away from opposition,
for example, share one date.

Where the log prints its hours, the two measures agree within the few
arcminutes of the first table. Where it prints none, the log’s value and the
prediction can belong to different hours, and the two measures separate. The
log’s longitudes of Mercury for January 23, 1586 and April 11, 1588 lie 83′
and 87′ from DE441 at noon, more than the 42′ that Mercury moves in twelve
hours anywhere in the study. Both are open questions for the reading of those
pages (*Opera Omnia* XI, pp. 77 and 293).

For September 27, 1591, the log prints its own longitude of Venus twice, and
the two values differ by 3°. The entry for the day on *Opera Omnia* XII p. 153
has 0° 31′ 43″ of Sagittarius at 6h 11m in the evening. The collected table on
p. 156 has 3° 31′ 43″ of Sagittarius and no hour. DE441 lies 3.6′ from the
first at its hour. The study counts each value as printed and does not choose
between the two, so its log value for the day is their mean. The Alphonsine
and Copernican longitudes of that day, each printed on both pages, fall 122′
and 121′ behind that mean and 27′ to 35′ behind DE441. Both pages are listed
for a check against the print.

## Latitudes

| Body | Source | Predictions | With a log value | From the log: mean | Median size | Largest | From DE441: mean | Median size | Largest |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Mercury | Alphonsine | 5 | 2 | −6 | 9 | 15 | −24 | 30 | 50 |
| Mercury | Copernicus | 3 | 2 | +2 | 8 | 10 | +1 | 5 | 10 |
| Mercury | Prutenic | 2 | 0 |  |  |  | −78 | 78 | 86 |
| Mercury | Leovitius | 1 | 0 |  |  |  | −53 | 53 | 53 |
| Mercury | Maestlin | 1 | 0 |  |  |  | −32 | 32 | 32 |
| Venus | Alphonsine | 4 | 2 | +68 | 68 | 68 | +22 | 53 | 74 |
| Venus | Copernicus | 4 | 2 | +102 | 102 | 162 | +49 | 34 | 168 |
| Mars, away from opposition | Alphonsine | 15 | 13 | −9 | 16 | 37 | −5 | 17 | 60 |
| Mars, away from opposition | Copernicus | 10 | 10 | −23 | 29 | 44 | −16 | 14 | 42 |
| Mars, away from opposition | Prutenic | 3 | 2 | −13 | 17 | 30 | −33 | 43 | 59 |
| Mars, away from opposition | Stadius | 1 | 1 | −3 | 3 | 3 | −19 | 19 | 19 |
| Mars, away from opposition | Leovitius | 1 | 1 | 0 | 0 | 0 | −13 | 13 | 13 |
| Mars, near opposition | Alphonsine | 45 | 44 | −7 | 12 | 94 | −9 | 12 | 53 |
| Mars, near opposition | Copernicus | 46 | 46 | +19 | 35 | 80 | +20 | 35 | 74 |
| Mars, near opposition | Prutenic | 5 | 4 | +15 | 63 | 75 | −5 | 40 | 54 |
| Jupiter | Alphonsine | 7 | 5 | +6 | 12 | 15 | +10 | 14 | 32 |
| Jupiter | Copernicus | 3 | 2 | +2 | 35 | 37 | +7 | 33 | 40 |
| Jupiter | Prutenic | 2 | 2 | −2 | 2 | 4 | −1 | 2 | 3 |
| Saturn | Alphonsine | 8 | 0 |  |  |  | −4 | 5 | 7 |
| Saturn | Copernicus | 7 | 0 |  |  |  | −59 | 60 | 61 |
| Saturn | Prutenic | 1 | 0 |  |  |  | −50 | 50 | 50 |
| Saturn | Leovitius | 1 | 0 |  |  |  | +4 | 4 | 4 |
| Saturn | Maestlin | 2 | 0 |  |  |  | −30 | 30 | 32 |

A positive difference is north of the reference. For September 27, 1591, the log
prints the Copernican latitude of Venus twice, and the two values differ by
2°. The entry for the day on *Opera Omnia* XII p. 153 has 0° 43′ south. The
collected table on p. 156 has 2° 43′ south. Both pages give the Alphonsine
latitude as 2° 17′ south. DE441 gives −3° 31′, and the mean of the log’s four
values is −3° 25′. The study counts each value as printed and does not choose
between the two.

The [summary](figures/printed-predictions-summary.csv) gives both sets of
differences and the medians for the rows with a printed hour. The
[results](figures/printed-predictions-results.csv) list each prediction.

## May 1564

The earliest entries compare the ephemerides of Stadius and Carelli on May 1
and 2, 1564, when Tycho was seventeen. Here the two measures disagree.

| May 1, 1564 | Stadius − log | Stadius − DE441 | Carelli − log | Carelli − DE441 |
| --- | ---: | ---: | ---: | ---: |
| Venus | −126′ | −21′ | −57′ | +48′ |
| Jupiter | −90′ | +1′ | −130′ | −39′ |
| Saturn | −144′ | −37′ | −7′ | +100′ |

Measured from the log, Carelli’s Saturn is the closest value and Stadius’s the
farthest. Measured from DE441, Stadius’s Jupiter is 1′ off and Carelli’s
Saturn 100′ ahead. The difference lies in the log’s own values. On May 1 its
longitudes for Venus, Mars, Jupiter, and Saturn are whole degrees, and all
four lie 91′ to 107′ east of DE441. This study does not explain that shared
offset. It is recorded as a question for the reading of that page.

## Hours of the lunar predictions

The logs print 107 predictions of the Moon on 39 dates. Ten are from Magini’s
ephemerides for December 1594 (*Opera Omnia* XII, p. 330). One is given to
Peurbach and one to Tycho’s own calculation. The log has values of its own on
35 of those dates. The catalog selection used here supplied no usable hour
for those comparisons. Since the Moon moves 6° to 7° in longitude in twelve
hours and an observed place can include up to a degree of parallax, the
lunar differences in this study’s original export are blank.

The [lunar epoch comparison](lunar-predictions.md) traces all 107 predictions to their observing passages. It gives signed differences for 90 predictions with a common epoch and identifies the evidence for the other seventeen. The [study of the Moon’s variation](lunar-inequalities.md) uses the hours
printed alongside the December 1594 positions to compare all ten dated pairs
of ephemeris predictions with the log and the observed positions with DE441.
It also reproduces Tycho’s variation calculation for August 18, 1587.

## Rows flagged or set aside

- **Flagged longitudes.** The rule flags any longitude more than 10° from
  DE441, together with the other predictions of that body in the same printed
  entry. It flags none.
- **Mercury, October 25, 1586.** The heading over the four predictions on
  *Opera Omnia* XI p. 79 prints October 25, before noon. The Alphonsine
  longitude is 179′ ahead of the mean of the log’s five longitudes for that
  day, and the Prutenic one 112′. DE441 lies 13′ from that mean. Page 80 repeats
  both places to within half a minute, and p. 87 gives them under Leovitius
  and Maestlin.
- **Predictions whose label names no table.** Seventeen predictions carry a
  label that gives the place to tables it does not name. Nine are longitudes
  of Mars from “our restitution” in 1585 and 1600. Eight are places of the
  Moon, among them values from “our Tables,” “the corrected tables,” “the
  Tables *P.*, with corrected motions,” and “a computation according to the
  restored course” of the Moon. The catalog keeps the wording and supplies no
  name. They are listed among the excluded candidates and enter no
  comparison.
- **Mars, 1599 and 1600, and Mercury, 1601.** The catalog records no calendar
  for 42 predictions from these years, 40 of Mars and two of Mercury. Read as
  Julian, the log’s own longitudes of Mars in October 1599 lie 4.3° to 4.7°
  from DE441, the pattern of a ten-day calendar shift. Its longitude of
  Mercury for April 29, 1601 lies 3.1° from DE441. These predictions are
  reported as a separate set in the original summary. The [1600 Mars study](mars-1600.md) compares the eight March longitudes in their printed rows.
- **One Copernican entry for Mars in 1591** is printed as 4 sexagenae 7° 42′.
  The catalog records it as a mean longitude counted from the first star of
  Aries. It is not a place in the zodiac and is left out.

| Left out | Count | Reason |
| --- | ---: | --- |
| Predictions without a printed latitude direction | 64 | A direction is never supplied from neighboring entries. |
| Predictions without one complete date | 76 | The date claim is missing, partial, or multiple. |
| Predictions whose label names no table | 17 | The page gives the place to “our” or “the corrected” tables, or to a calculation it does not name. |
| Prediction that is a mean longitude | 1 | It is counted from the first star of Aries, not from the equinox. |
| Log values superseded on their date | 58 | The log prints an adopted value for the same date. |
| Log values without a printed zodiac sign | 38 | A sign is never supplied from neighboring entries. |
| Log values without a printed latitude direction | 37 | As above. |

The [excluded candidates](../examples/printed-predictions-excluded.csv) are
listed one by one. Fifty predicted longitudes have no printed zodiac sign and
are compared within the sign.

## Limits

- **The hour of a prediction is often not stated.** DE441 is taken at the
  hours of the log’s own values for that date where the log prints them all,
  which covers 167 predictions. For 65 more the log prints the hour of the
  calculation itself, and DE441 is taken there. The other 273 compared
  predictions use local noon. Two of them carry an hour marked “A.M.”, which
  the rule does not place, because it can mean a clock hour or hours before
  noon. In twelve hours DE441 moves by up to 42′ in longitude for Mercury,
  37′ for Venus, 22′ for Mars, 4′ for Jupiter, and 3′ for Saturn. The
  noon-based differences carry that much uncertainty, and so does a
  difference from a log value without an hour. The Jupiter and Saturn results
  hardly depend on it.
- **Small samples.** Mercury appears on 12 dates, Venus on 8, Jupiter on 12,
  and Saturn on 24. Mars appears on 98.
- **Repeated entries count each time.** A later summary page can repeat a
  prediction from an earlier page. In 1593, *Opera Omnia* XII p. 291 prints the
  values of pp. 284 to 286 with dates one day earlier, so a date can itself be
  uncertain by a day. The Mercury predictions of October 25, 1586 appear on
  three pages of volume XI, and the Venus longitudes and latitudes of
  September 27, 1591 on two of volume XII.
- **These are the values as printed.** A slip in the arithmetic of a printed
  calculation counts here as a difference of its table.
- **One observing site is assumed.** Local time is converted with the
  longitude of Uraniborg for every year. Tycho worked elsewhere before 1576
  and after 1597. The difference is at most about ten minutes of time, under
  1′ for every planet.
- **Nothing is fitted.** Under the project’s
  [model-comparison protocol](research-plan.md#model-comparison-protocol) this
  compares printed predictions with published values. It is not a predictive
  test of any model.

## Inputs and reproduction

The [selection script](../examples/predictions_select.py) states its rules and
reads the released catalog. It writes the
[predictions](../examples/printed-predictions.csv), the
[log values on the same dates](../examples/printed-predictions-references.csv),
and the excluded candidates. No ephemeris is consulted in the selection.

The [ephemeris script](../examples/predictions_ephemeris.py) caches the
[JPL Horizons positions](../examples/printed-predictions-ephemeris.csv):
apparent geocentric ecliptic longitude and latitude of date. The
[analysis script](../examples/printed_predictions.py) then runs offline:

```sh
python examples/predictions_select.py downloads/tychonides.sqlite
python examples/predictions_ephemeris.py
python examples/printed_predictions.py --output docs/figures
```

A test regenerates the tables from the committed inputs, and a second test
checks the input files against the catalog.
