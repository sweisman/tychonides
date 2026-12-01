# The Moon’s apparent diameter in Tycho’s logs

Tycho used 33′ as the Moon’s apparent diameter at a distance of about 60 Earth radii. His eclipse table gives the full Moon semidiameters of 16′ to 18′, or diameters of 32′ to 36′. The logs let us ask how he obtained apparent sizes with different instruments and from the positions of the Moon’s horns. Of nine cataloged diameters, three describe direct instrument readings during one night, five come from pairs of horn declinations, and one supplies a value for an occultation calculation. [*Progymnasmata*, pp. 119 and 474](https://arsastronomica.com/works/tycho-brahe-astronomiae-instauratae-progymnasmata/) · [Semidiameter table](semidiameters.md)

| Julian civil date and local clock | What the source gives | Printed diameter | Modern full disk at Hven |
| --- | --- | ---: | ---: |
| Jan. 16, 1570 | Size assumed in reducing the occultation of Aldebaran | 30′ | — |
| Sept. 16, 1578, between 00:40 and 01:10 | Sextant, during eclipse | 25′ | 30.11′ to 30.10′ |
| Same interval | Radius, during eclipse | 29′ | 30.11′ to 30.10′ |
| Sept. 16, 02:52 | Sextant and radius, after the eclipse | 32′ | 30.03′ |
| Oct. 24, 1586, 06:53–06:55 | Upper and lower horns, difference of declinations | 30½′ | 31.59′ |
| Oct. 24, 06:56–06:57½ | Second pair | 30¼′ | 31.59′ |
| Aug. 18, 1587, 06:54 | Lower and upper horns, difference of declinations | 29¾′ | 30.44′ |
| Aug. 18, 07:13 | Next cataloged pair | 29½′ | 30.44′ |
| Aug. 18, 07:15⅓ | Next cataloged pair | 29¾′ | 30.44′ |

The September eclipse falls under September 15 in the log. The Moon crossed the meridian at 11:57 in the evening and Tycho describes the subsequent middle of the eclipse as after midnight. The sextant and radius entries sit between timed observations. Their four-arcminute difference is visible without assigning either an exact minute. At 02:52 the log gives one value for both instruments. [*Opera Omnia* X, pp. 25, 61–62](../examples/lunar-diameter-inputs.csv)

The horn measurements answer a different geometrical question. Their difference is the north–south component of the apparent separation between the two observed points, and the Moon and its orientation can change between readings. The book gives a 33′ diameter at 06:12 on the October morning. In the August example it gives 30½′ from the upper and lower meridian altitudes at 07:26. The modern disk at those times is 31.59′ and 30.45′ respectively. Each printed comparison has its own observing time. The book’s two reports supplement the nine selected log quantities. Adjacent pairs in the logs also give differences whose catalog quantity has another label. [*Opera Omnia* XI, pp. 27 and 160](../examples/lunar-diameter-inputs.csv) · [*Progymnasmata*, pp. 461–462](https://arsastronomica.com/works/tycho-brahe-astronomiae-instauratae-progymnasmata/)

The modern column uses the unrefracted angular diameter seen from Uraniborg. Clock readings are treated as local apparent solar time, converted to UT with the site longitude and equation of time. The cached DE441 values cover both ends of the recorded intervals. Refraction, the illuminated portion of the disk, and the view through each instrument can affect the measured extent. The printed full-Moon range is a reference for the eclipse and belongs to a different phase from the horn observations. The result file gives each row’s signed difference from 33′, both full-Moon limits, and both modern epochs. [JPL Horizons observer quantities 4 and 13](https://ssd.jpl.nasa.gov/horizons/manual.html) · [Ephemeris cache](../examples/lunar-diameter-ephemeris.csv) · [Differences](figures/lunar-diameter.csv)

## Reproduce

The study runs offline. Use `--select downloads/tychonides.sqlite` to regenerate the historical input and `--ephemeris` to refresh the modern cache. [Calculation](../examples/lunar_diameter.py)

```sh
python examples/lunar_diameter.py
```
