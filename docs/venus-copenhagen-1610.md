# Venus, refraction, and the solar perigee at Copenhagen

Longomontanus used a sextant to measure the distance between the low afternoon Sun and Venus on four days in December 1610. He wanted to test the solar longitude near perigee given by Tycho’s tables. For December 12 he supplies both the sextant reading and the steps from Venus to a solar longitude. The other three dates preserve sextant distances and progressively less information about the observing hour. [*Astronomia Danica*, Ars Astronomica edition, pp. 302–303](https://books.arsastronomica.com/Longomontanus_Astronomia_Danica.pdf#page=302) · [Four catalog readings](../examples/venus-1610-distances.csv)

## How refraction changes the sextant angle

The table gives **calculated separation minus recorded separation**, in arcminutes. All four calculations start with the same airless directions from Copenhagen. Each prescription lifts the two bodies separately along their vertical circles before their angular separation is measured. The Sun and Venus lie at different azimuths, so the change in their separation depends on which way each body moves across the sky.

| December 1610, Julian | Sextant reading | Airless | Tycho Sun and stellar Venus | Tycho Sun and mean Venus | Bennett, standard air |
| --- | ---: | ---: | ---: | ---: | ---: |
| 12 | 47°02′ | +8.57′ | +4.78′ | +5.07′ | +6.32′ |
| 13 | 47°01′ | +6.68′ | +2.77′ | +3.08′ | +4.37′ |
| 15 | 46°59′ | +1.34′ | −2.82′ | −2.49′ | −1.05′ |
| 16 | 46°55′ | +0.85′ | −3.44′ | −3.09′ | −1.58′ |

On December 12 the nominal airless altitudes are 5.35° for the Sun and 16.27° for Venus. Longomontanus reports about 4° and 17° observed. With Tycho’s solar table for the Sun and Longomontanus’s mean of the solar and stellar tables for Venus, the modeled lifts are 13.92′ and 4.57′. Together they shorten the sextant angle by **3.50′**. Over all four nominal dates the shortening under this rule is 3.50′ to 3.94′. The Venus rule gives half weight to each printed table. Its solar half carries Tycho’s adopted solar distance through his derivation. Longomontanus’s assumed distance to Venus enters separately in the longitude reduction below. [Directions and refraction calculations](figures/venus-1610-refraction.csv) · [Printed refraction tables](refraction-tables.md) · [How the solar column was derived](refraction-solstice.md)

**Observing time.** The nominal calculation interprets the printed 2⅓ hours after noon as 14:20 local mean time on December 12. December 13 is described as about the same time, December 15 as at the same altitude, and December 16 has no hour. For comparability the table uses 14:20 for all four. Moving each time 15 minutes earlier or later changes the mean-Venus result by at most 0.80′ from its nominal value. This tests clock sensitivity without assigning an uncertainty to the historical clock. If “same altitude” refers to the Sun, matching its modeled December 12 altitude puts December 15 at about 14:22:10 and gives −2.59′. The model matches the earlier modeled altitude for this comparison. The reported 4° remains a separate observation. [Cached horizons at five times per date](../examples/venus-1610-horizon.csv)

## What Longomontanus calculated on December 12

Solving the two evening star distances independently places Venus south of the ecliptic. The printed reduction on p. 185 gives north. The table of Venus observations on p. 407 of the same printing gives this observation a latitude of 1°29′ south. The altitude identifies which of the two intersections was visible. [Venus from Altair and Markab](venus-two-stars-1610.md)

At 16:40 he measured Venus 37°08½′ from Altair and 36°13¼′ from Markab, at altitude 15½°. From the fixed stars he obtained an apparent longitude of 17°56½′ Aquarius and a latitude of 1°29′, which p. 185 calls northern. His adopted distance of about 850 Earth radii gave about 4′ of parallax against about 5′ of refraction. He projected the difference into longitude and allowed for Venus’s motion back to the sextant observation. [Printed reduction](https://books.arsastronomica.com/Longomontanus_Astronomia_Danica.pdf#page=303)

| Step | Longitude after the step |
| --- | ---: |
| Venus from the two stars at 16:40 | 17°56½′ Aquarius |
| Subtract ½′ for net refraction and parallax, then 6′ for motion over 2h20m | 17°50′ Aquarius |
| Subtract the measured 47°02′ as a longitude interval | 0°48′ Capricorn |
| Subtract about 5′ in longitude for the Sun | 0°43′ Capricorn |
| Tycho’s tabular Sun | 0°42⅓′ Capricorn |

He treated the small latitude as permitting the sextant separation to stand for a difference of longitudes. For scale, the modern airless ecliptic directions at 14:20 differ by 47°09.51′ in longitude and by 47°10.57′ on the sky, a difference of 1.06′. At a true solar altitude of 3¾° Longomontanus gives a net vertical correction of 14′ after allowing for parallax, projecting it to about 5′ along the ecliptic. His final solar longitude exceeds the tabular longitude by **⅔′**. The edition supplies the denominator in 42⅓′ from that stated difference. The +5.07′ in the first table answers a different question about the angle measured by the sextant. The other three dates have no corresponding worked solar longitude in this passage. [Cached ecliptic directions](../examples/venus-1610-ephemeris.csv) · [Historical planetary theory and airless comparisons](longomontanus-planets.md#the-suns-distance-from-venus-in-1610)

Run `python examples/venus_copenhagen.py` for the offline calculation. The optional `--refresh` retrieves JPL Horizons quantity 4, airless topocentric azimuth and altitude, at 12.57° E, 55.7167° N and sea level. The computation uses Julian dates, linearly interpolates Tycho’s tables at apparent altitude, and solves for the refracted altitude of each body. Bennett’s comparison uses 1010 hPa and 10 °C. Topocentric directions already include the observer’s displacement from Earth’s center. [Calculation script](../examples/venus_copenhagen.py) · [JPL Horizons observer quantities](https://ssd.jpl.nasa.gov/horizons/manual.html)
