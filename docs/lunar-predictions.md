# The Moon in the printed predictions

Of the 107 lunar predictions selected from Tycho’s logs, 90 can be compared
with a lunar position reduced for the same observation. They comprise 67
longitudes and 23 latitudes on 35 dates. The clearest evidence is a table that
puts the observation and the ephemerides in separate columns under one hour.
In other entries the text identifies the observation to which the calculation
applies. An exact conversion to modern time is unnecessary for either comparison.
[All 107 predictions and their comparisons](figures/lunar-predictions.csv) ·
[Editions of the observing logs](sources.md)

## What Tycho compared

On October 24, 1586, the log reduces the 5:54 morning observation to 17:24
on the 23rd for the ephemerides. The Moon’s observed longitude was
26° 53⅓′ Cancer. Cyprian’s Alphonsine ephemeris gives 26° 15′, a difference
of −38⅓′. Mästlin’s Prutenic ephemeris gives 26° 5′, a difference of
−48⅓′. Tycho reports shortfalls of 38′ and 48′. At 6:11 he gives a new
observation and a new pair of predictions. On the following morning he does
this three times. Each row keeps its own hour, including the printed reduced
hour wherever one is given. [*Opera Omnia* XI, pp. 31–32](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-secundus/)

The ranges below give the smallest and largest signed differences for
longitude, in arcminutes, rounded to a tenth. Positive means the printed
prediction is farther east. Where Tycho gives two reductions of the same
event, both enter the range. The columns count distinct predictions.
[Epochs and reference readings](../examples/lunar-prediction-epochs.csv)

| Table or ephemeris as cataloged | Longitudes and latitudes with a common epoch | Longitude difference |
| --- | ---: | ---: |
| Alphonsine | 26 | −46.7′ to +44.5′ |
| Copernicus | 2 | −36.0′ to +1.2′ |
| Leovitius (Cyprian) | 13 | −64.5′ to +74.3′ |
| Mästlin | 4 | −2.3′ to +19.0′ |
| Magini | 10 | −63.5′ to +57.0′ |
| Prutenic | 30 | −56.7′ to +27.7′ |
| Prutenic with corrected motions | 5 | −29.0′ to +58.3′ |

These differences include the treatment of parallax in the log. On September
6, 1585, for example, the corrected Prutenic longitude is 15° 52′ 45″ Gemini.
It stands 45″ above the visible longitude and 29′ 02″ below the longitude
corrected for parallax in the following calculation. The log also records a
revision to the time. Both reductions are identified in the results. In the
December 1594 table the reference is the observed column at each of the ten
hours. Its separate comparison with geocentric and topocentric DE441 positions
is in the [study of the Moon’s variation](lunar-inequalities.md).
(*Opera Omnia* X, pp. 379–380 and XII, p. 330.)

## What the remaining seventeen establish

| Predictions | What the source supplies |
| ---: | --- |
| 5 | On January 6, 1587, two reductions use 3:29¼ and 3:29⅓, five seconds apart. The following comparison has no hour. Its candidate longitudes differ by 3′ 37″. The Tychonic column retains the attribution used in the catalog selection. XI, p. 142. |
| 3 | On December 28, 1590, the ephemerides occur among four timed longitudes between 10:21½ and 10:42⅗. Depending on which reading is used, Mästlin is 9.7′ to 21.4′ east, and Cyprian ranges from 0.3′ west to 11.4′ east. Cyprian’s latitude is 43.4′ to 45.5′ north of the three printed latitudes. These are differences across the printed rows. The calculation hour remains open. XII, p. 20. |
| 2 | On January 16, 1570, Leovitius’s two longitudes before and after the equation of time are for 7:05 PM. The observation is at 7:05½. At the log’s daily motion of 12° 2′, half a minute corresponds to about 0.25′ of lunar motion. The file preserves the alternative stellar reductions. X, p. 25. |
| 6 | Two predictions accompany a Moon–Mars separation in 1564. One is a latitude beside a discussion of Aldebaran in 1570. Three are longitudes in the December 1590 eclipse calculations, each model with its own mid-eclipse time. These passages supply no observed lunar coordinate of the required kind at the calculation epoch. X, pp. 5, 25 and XII, p. 24. |
| 1 | The Prutenic longitude belongs to a calculated full moon at the meridian of the tables. The computation prints March 1, 1576 under the 1577 heading, while the observing account is dated April 2. The edition calls attention to the year. X, pp. 46–48. |

The April 15, 1564 entry can still test a different claim. The observer gives
the Moon–Mars distance as 3° 20′. Stadius gives 1° 44′ and Carelli gives
3° 10′, short by 1° 36′ and 10′ respectively. That comparison needs no
separate observed lunar longitude. [*Opera Omnia* X, p. 5](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-primus/)

## Reproduction

The [script](../examples/lunar_predictions.py) joins the reviewed epochs to
the [selection from catalog 1.4.10](../examples/printed-predictions.csv) by
quantity ID. The source date follows the individual entry. For example, X,
p. 381 repeats the September 8 position in the September 10 discussion.
The results keep the earlier selection date alongside it. Eleven observed
latitude cells in XI carry a generic angle type in the release. The study
uses the latitude label, north or south direction, and observation column
printed in those rows. A few other reductions have only their original
expression in the catalog. Their exact values and IDs accompany the review.

The export gives exact fractional arcminutes. Longitude differences wrap at
360°, or at 30° where either reading gives only the place within a sign.
Latitude is signed northward. Candidate and different-hour comparisons have
their own column. The rows are source comparisons, so a repeated prediction
or an alternative reduction supplies no additional independent observation.

```sh
python examples/lunar_predictions.py --catalog downloads/tychonides.sqlite --output docs/figures
```
