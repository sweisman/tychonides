# From a measured star distance to an opposition of Mars

On December 30, 1582, the log gives the distance of Mars from the lower foot
of Erichthonius as 29°13½′. The log describes that star elsewhere as shared
with the horn of Taurus, and it is β Tauri. With the two printed declinations, that single
distance yields a difference in right ascension of **32°58′14.3″**. The log
gives **32°58′14″**. Several more steps lay between the instrument reading
and a line in a table of oppositions. The observer had to place Mars among the
stars, estimate its daily motion, and specify which position of the Sun it
would oppose. [Tycho’s first observing volume, pp. 198–199](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-primus/)

The logs usually calculate when Mars faced the **mean Sun**, an imaginary Sun
moving uniformly along the ecliptic. Longomontanus says that his fourteen
oppositions refer to the **true Sun**, whose apparent speed varies through the
year. Ten fall within the years covered by the logs. We repeat the surviving
arithmetic and then ask where the log’s Mars would stand opposite the Sun
from Longomontanus’s own solar theory. [*Astronomia Danica*, chapter on Mars](https://arsastronomica.com/works/longomontanus-astronomia-danica/) · [Solar theory and printed epochs](longomontanus-sun.md)

## What the recorded star readings give

| Observations | Calculation from the readings | What the log adopts |
| --- | --- | --- |
| December 30, 1582 | Adding the recovered right ascension difference to the star’s 74°59′12″ puts Mars at 107°57′26.3″ in right ascension. Rotating the printed Mars coordinates to the ecliptic at an obliquity of 23°31′ gives 16°02′27″ Cancer. | 107°57′26″ in right ascension and 16°02′45″ Cancer in longitude. The subsequent opposition worksheets use other reductions of the December 30 position. |
| October 27, 1595 | Four star distances and the printed declinations give four right ascensions of Mars. Recomputed minus printed is +18″ from the first star of Aries, +7″ from the bright star of Aries, +47″ from Aldebaran, and −3″ from the bright foot of Gemini. | The log adopts 46°24¼′ in right ascension. Its 18°51¼′ Taurus in longitude becomes 18°52¼′ after the stated 1′ addition for parallax. |
| January 23, 1600, New Style | The adopted distances from the bright foot of Gemini, Regulus, Pollux, and the third star of Virgo’s wing are respectively 3′00″, 2′00″, 3′20″, and 3′50″ below the first readings. The final adopted right ascension and declination give 10°37′30″ Leo with obliquity 23°31′. | The log gives 10°38′46″ Leo, 76″ farther east. It lists four right ascensions, two intermediate adoptions, and a final 134°24′33″, without stating the last weights. |

The calculation uses the spherical cosine rule for the angle between Mars and
each star, taking the east or west branch indicated by their order in the
log. The coordinate rotation uses the published adopted right ascension. The
1582 triangle supplies 23°31′ for the obliquity. Trying Tycho’s 23°31½′
moves the three calculated longitudes by less than 2″. [Calculations by star](figures/mars-opposition-stellar-steps.csv) · [October 1595, vol. XII, p. 453](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-tertius/) · [January 1600, vol. XIII, pp. 220–221](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-quartus/)

## Repeating the log’s mean-Sun calculation

Near opposition Mars moves west and the Sun east. Divide the signed angle
remaining to opposition by the sum of their daily speeds to recover the
elapsed days. Carry the starting Mars longitude west through that interval.
In 1582 the log gives both bodies’ positions about midnight on December 26
and 30. The first pair of reductions gives a Mars rate of 23′54″ per day.
Using the separate positions on a small leaf gives the same rate but moves the
calculated opposition about 34½ minutes later. The editor notes that the leaf
was inserted later and is written in another hand. The leaf attributes its 2′
change in Mars’s starting longitude to the treatment of refraction.
[Source quantities by calculation](../examples/mars-opposition-reduction-inputs.csv)

For 1591, the text gives a gap of 2°38′21″, a daily Mars motion of 18′13″,
and a mean solar motion of 59′08″. Together they give 2 days, 1 hour,
7 minutes, 57 seconds. The working gives 2 days, 1 hour, 8 minutes. The
calculation takes June 6 to June 8, and the check is headed June 8. A closing
sentence says June 7. Both date statements are recorded here. [Vol. XII, pp. 150–151](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-tertius/)

In 1600 the eleven days from January 23 to February 3, New Style, give 4°21′
of retrograde motion, or 23′43.6″ per day. The log rounds this to 23′44″.
Its revised joint daily motion of 1°22′52″ gives a crossing 1 minute
38 seconds before the stated 9:40 PM and a longitude 8.7″ west of the stated
8°18¾′ Leo. Its earlier extrapolation, using 23′45″ per day, has its own
result at 9:32 PM. The later *Astronomia Danica* prints 8°37′ Leo for
opposition with the true Sun. [The calendars and clocks in 1600](mars-1600.md)

## From the log to Longomontanus’s table

Starting at each dated log position, we carry Mars at the local retrograde
rate and solve for its crossing opposite Longomontanus’s true Sun. The
tabulated longitude and instant enter only **after** the crossing is found.
Positive longitude differences mean that the reconstruction places Mars east
of the printed position. Positive time differences mean a later crossing.

| Year | Reconstructed minus tabulated time | Mars longitude at the reconstructed crossing minus the table |
| --- | ---: | ---: |
| 1580 | +111 min | +3.6′ |
| 1582 | +29 min | +0.1′ |
| 1585 | −3 min | +2.0′ |
| 1587 | +78 min | +2.9′ |
| 1589 | +33 min | +1.0′ |
| 1591 | +6 min | −0.2′ |
| 1593 | −22 min | +1.5′ |
| 1595 | +1 min | +0.3′ |
| 1597 | −4 min | −0.4′ |
| 1600 | +36 min | +0.4′ |

The chosen calculation for each year, its printed dates, and three alternative
workings for 1582, 1585, and 1600 are supplied with the results. The final
four oppositions in the book fall after the end of the observing logs.
[Epochs and selection](../examples/mars-opposition-reduction-epochs.csv) · [Results, including Mars at each printed epoch](figures/mars-opposition-reductions.csv)

- **1580.** Tycho describes averaging places on a brass globe on November 17.
  We use the reduction then and the one from November 12 to estimate a local
  rate and extrapolate beyond the last reading. His individual globe weights
  and a timed mean-Sun calculation are unavailable in this passage.
- **1593 and 1597.** Both passages give a Mars rate. For an independent check
  of the time relative to the mean Sun, we use the mean daily solar rate of
  59′08″ explicitly printed in 1587. In 1597 we use the repetition of the
  calculation from Fabricius’s observations at the Uraniborg meridian. Its
  initial result of 2°29′ Cancer precedes a 6′ correction and an alternative
  adoption of 2°34′. [Fabricius’s calculation, vol. XIII, pp. 154–155](https://arsastronomica.com/works/tycho-brahe-thesaurus-observationum-tomus-quartus/)
- **1595.** The revised passage gives the October 28 Mars position and the
  adopted Mars rate. Carrying it to the printed mean-opposition hour gives a
  longitude 54″ east of the log. The passage leaves the starting mean solar
  longitude unstated, so this step tests longitude at its printed hour.
- **Clocks and motion.** The primary comparison uses the printed hours from
  noon directly on the Uraniborg solar tables’ time scale. Interpreting the
  common clock as mean time and applying the equation of time to the solar
  theory moves the ten crossings by −11.3 to +10.8 minutes. Rates can change
  over several nights, and observers used different meridians. The differences
  above describe this reconstruction. Longomontanus does not specify all his
  individual reductions or weights. [The published table compared with DE441](mars-oppositions.md#the-opposition-table-against-de441)

## Reproduce the numbers

The calculation runs offline. The catalog option checks the 99 selected
inputs by identity, volume, page, type, expression, unit, and exact value.
The observing epochs count Old Style dates from noon. The 1600 entries retain
the documented conversion from New Style. [Analysis script](../examples/mars_opposition_reductions.py) · [Edition and catalog sources](sources.md)

```sh
python examples/mars_opposition_reductions.py --catalog downloads/tychonides.sqlite --output docs/figures
```
