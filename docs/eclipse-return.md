# Where could Riccioli’s predicted eclipses be seen?

Riccioli assembled predictions from successive ephemerides to compare them with observations and to study the return of eclipses. In 1620 his list contains six eclipses. **All six have a worldwide counterpart within a day. Only the two lunar eclipses could be seen from Frankfurt on the Oder**, the town for which the year’s ephemeris was calculated.

The places in the solar entries explain the apparent paradox. Two point to the Magellanic region, one toward Mexico and one beyond the Arctic. An ephemeris calculated for a town could include events far from that town. This comparison tests visibility from the reference town only. It makes no claim of an observation there or at the other places named in the entries.

| Printed date in 1620 | Body | Calculated peak in UT | Worldwide type | From Frankfurt |
| --- | --- | --- | --- | --- |
| January 4 | Sun | January 4, 20:48 | Annular | No |
| May 31 | Sun | May 31, 20:31 | Partial | No |
| June 14 | Moon | June 15, 00:48 | Total | Yes |
| June 29 | Sun | June 30, 03:43 | Partial | No |
| November 23 | Sun | November 24, 04:14 | Partial | No |
| December 9 | Moon | December 9, 17:16 | Total | Yes |

[Printed dates, times and classifications](figures/sky-eclipses.csv) · [Date comparisons](figures/eclipse-return-comparison.csv) · [Calculated events](figures/eclipse-return-reference.csv) · [Annual counts](figures/eclipse-return-years.csv)

## How the list changed

The [*Almagestum Novum* I, pp. 388–392](https://arsastronomica.com/works/giovanni-battista-riccioli-almagestum-novum-tomus-primus-pars-prior/) gives inclusive spans for each ephemeris on p. 388, and the list follows on pp. 389–392. The [list of 501 predictions in 1485–1700](sky-research.md#how-often-does-an-eclipse-appear-in-ricciolis-list) includes dates without a numerical extent. Its 28 blank years remain blank in the printed series. No minimum eclipse frequency follows from them.

| Years | Place | Tables |
| --- | --- | --- |
| 1485–1506 | Unknown | Unknown |
| 1507–1553 | Ulm | Alphonsine |
| 1554–1576 | Antwerp | Prutenic |
| 1577–1585 | Tübingen | Prutenic |
| 1586–1594 | Venice | Prutenic |
| 1595–1600 | Frankfurt on the Oder | Prutenic |
| 1601–1640 | Frankfurt on the Oder | Tychonic |
| 1641–1660 | Bologna | Lansbergian |
| 1661–1700 | Rome | Tychonic |

![Eclipses by year for the world, the town of the ephemeris and Riccioli’s list. From the 1590s the list includes many more solar eclipses than could be seen locally. The lower panel shows intervals between printed dates.](figures/eclipse-return.png)

The shaded interval lacks a known site. The vertical line marks Riccioli’s stated change to Gregorian dates. The lower panel breaks the solar sequence at the doubtful day in September 1699. The full [interval list](figures/sky-eclipses.csv) includes the year printed as 2494 outside the counting window.

## How close do the dates come?

Use the **same body** and a unique worldwide maximum on the same or an adjacent UT date. The day can differ because the printed clock counts apparent hours from noon and the local meridian varies. The phase of the eclipse to which a printed hour refers is not always specified. A date coincidence tests the calendar and the event list. It leaves the predicted time and magnitude untested.

* **Before 1582**, the calendar is unspecified. Treating all 107 labels as Julian gives 101 coincidences. Treating them as Gregorian gives none. Both trials are in the file. No calendar is selected for individual entries by fit.
* **From 1582**, the printed rule gives 393 definite dates and one doubtful day. Of the definite dates, **385** have a unique counterpart. There are 241 on the same UT date, 142 one day before and two one day after.
* **In 1582 itself**, the two definite entries miss the window. The list has January 8 for the Moon and June 19 for the Sun. The corresponding months contain a lunar maximum on January 18 and a solar maximum on June 30. Applying the earlier Julian trial would give January 18 and June 29. Both printed dates and Riccioli’s explicit rule are retained.

For the Gregorian years the reference calculation gives 292 solar eclipses worldwide and 45 locally, plus 187 umbral lunar eclipses worldwide and 118 locally. Another 110 lunar eclipses enter only the penumbra, with 71 above the local horizon. The figure excludes these last events from the two reference bars. Among the printed dates that meet the comparison rule, the local counts are as follows.

| Worldwide counterpart | Distinct dates | Visible at the town | Outside local visibility |
| --- | ---: | ---: | ---: |
| Solar | 205 | 39 | 166 |
| Lunar, partial or total | 173 | 114 | 59 |
| Lunar, penumbra only | 7 | 5 | 2 |

Even among the 108 solar coincidences with a numerical clock entry, only 37 are locally visible. An hour alone gives insufficient evidence that an eclipse was intended for local observation.

## Geometry and limits

The [calculation](../examples/eclipse_return.py) searches independently for worldwide eclipses and for solar eclipses at the town using [Astronomy Engine 2.1.19](https://pypi.org/project/astronomy-engine/2.1.19/). Local solar visibility requires the Sun’s center above the modeled horizon at either outer contact. For the Moon, sample the topocentric, refracted center at the peak and at intervals of at most five minutes between umbral contacts. For an exclusively penumbral eclipse use penumbral contacts. Any sample above zero qualifies. A rising or setting eclipse can count even if its maximum is below the horizon.

The six [gazetteer positions](../examples/geographical-places-identities.csv) and a rounded trial location for Rome (41.9° N, 12.5° E) stand for towns at sea level. The horizon is level. In six reference events from 1582 onward, the highest sampled altitude is within 1° of the horizon. The local counts depend on the assumed site, atmospheric refraction, contact sampling and historical Earth rotation. The calculation gives no information about cloud, glare or whether an observer noticed a slight dimming.

Use the analysis dependencies in [the project configuration](../pyproject.toml). The [checks](../tests/test_eclipse_return.py) cover the Julian leap day in 1500, changes of station, ambiguous dates, the published totals and the June 1620 lunar eclipse.

```sh
python examples/eclipse_return.py downloads/tychonides.sqlite --plot
python -m unittest tests.test_eclipse_return
```
