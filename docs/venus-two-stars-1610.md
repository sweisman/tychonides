# Where did the two stars put Venus on December 12, 1610?

Longomontanus needed Venus’s position to test Tycho’s solar longitude near perigee. At 16:40 in Copenhagen he measured Venus **37°08½′ from Altair** and **36°13¼′ from Markab**, at an altitude of **15½°**. Using his published star catalog, those distances put Venus at **17°55.54′ Aquarius, 1°28.11′ south**. The longitude is 0.96′ below his published 17°56½′ Aquarius. The latitude has almost his stated magnitude, but its sign is reversed. The 1640 printing explicitly says *cum latitudine Septentrionali* (“with northern latitude”) and gives 1°29′. The surviving page establishes where the discrepancy appears. It does not establish how it arose. [Original, p. 185, final lines](https://archive.org/details/astronomiadanica00long/page/n200/mode/1up) · [Ars Astronomica edition, pp. 302–303](https://books.arsastronomica.com/Longomontanus_Astronomia_Danica.pdf#page=302)

## The stars and the two possible positions

The 1640 catalog puts the bright star on the Vulture’s shoulders (Altair, α Aquilae) at 26°08′ Capricorn, 29°22′ north. It names Markab (α Pegasi) as the first star of the wing, at 17°55′ Pisces, 19°26′ north. Tycho’s catalog gives Altair at 26°09′ Capricorn, 29°21½′ north and Markab at 17°56½′ Pisces, 19°26′ north. Both catalogs refer to the end of 1600. Longomontanus says he reduced Tycho’s stellar longitudes in line with his revised solar longitude and dropped fractions of a minute. His account of the 1610 observation describes the stars’ positions as verified without specifying the actual coordinates used that night. [Altair, original p. 213](https://archive.org/details/astronomiadanica00long/page/n228/mode/1up) · [Markab, original p. 214](https://archive.org/details/astronomiadanica00long/page/n229/mode/1up) · [Catalog comparison and identifications](longomontanus-stars.md)

Each distance defines a small circle around its star. For a trial Venus direction **v**, a unit star vector **s**, and measured separation *d*, the circle satisfies **s** · **v** = cos *d*. The two resulting planes meet in a line that crosses the unit sphere twice. Both crossings reproduce both distances. The independent altitude picks out the low crossing by about 51°.

| Star places and treatment | Venus longitude | Venus latitude | Altitude at 16:40 |
| --- | ---: | ---: | ---: |
| Longomontanus, low crossing | 317.9257° | −1.4685° | 15.41° |
| Longomontanus, other crossing | 334.7249° | +54.1867° | 66.23° |
| Tycho, low crossing | 317.9489° | −1.4758° | 15.41° |
| Tycho, other crossing | 334.7174° | +54.1787° | 66.23° |
| Hipparcos with standard refraction, low crossing | 317.9547° | −1.4969° | 15.42° |
| Hipparcos with standard refraction, other crossing | 334.7062° | +54.1752° | 66.25° |

A forward check distinguishes a sign discrepancy from catalog rounding. Placing Venus at the **printed** longitude and **northern** latitude makes the distances to Altair and Markab respectively **147.55′ and 102.56′ too short** under Longomontanus’s catalog. Keeping that longitude and changing the latitude to **south** gives differences of **+1.27′ and −0.23′**. As a precision check, vary each star coordinate by ±½′, Altair’s distance by ±¼′ and Markab’s by ±⅛′. The 64 combinations of endpoints give low-crossing longitudes of 317.9054° to 317.9460° and latitudes of −1.4877° to −1.4492°. These are sensitivity ranges for stated rounding assumptions. Instrument and catalog errors may be larger. [Star centers and forward checks](figures/venus-1610-two-stars-stars.csv) · [Both intersections for each treatment](figures/venus-1610-two-stars-solutions.csv)

## Epoch, altitude and refraction

Longomontanus’s tables advance the stellar longitudes by **8′49.06″** from the completed year 1600. The calculation adds the mean motion for 1600 years, nine years, eleven months and the elapsed part of December to the epoch of Christ. At anomaly 197.61°, the additive equation interpolates between 8′00″ and 8′27″. Subtracting his stated catalog precession of 77°06′10″ gives the advance. His latitude rule uses the tabulated obliquity excess of 32.84″, diminished by one second per minute of excess and multiplied by each star’s proportional part. For the two northern stars in southern zodiac signs the increments are +0.48′ for Altair and +0.11′ for Markab. The Tycho comparison uses his own 51″ per Julian year, a longitude advance of 8.46′ over 9.95 years, with fixed latitude. [Mean motions, original p. 219](https://archive.org/details/astronomiadanica00long/page/n234/mode/1up) · [Equations and rules, pp. 222–224](https://archive.org/details/astronomiadanica00long/page/n237/mode/1up) · [Tycho’s rate](precession.md)

The altitude calculation assumes local mean time, 12.57° east and the author’s latitude of 55°43′ north. It gives 29.13° for Altair and 47.42° for Markab. Tycho’s stellar refraction table gives zero at both heights. The inferred Venus position therefore already includes whatever refraction affected the observed planet. Switching just the reference stars to Bennett’s standard atmosphere (1010 hPa, 10 °C) raises them by 1.78′ and 0.91′ and shifts the low crossing by +0.39′ in longitude and +0.73′ in latitude. As an independent check, the Hipparcos calculation uses catalog proper motions, IAU 1976 precession, approximate annual aberration and standard refraction, on the mean equinox of date. The identification comes from the two named stars. [Historical refraction tables](refraction-tables.md) · [Hipparcos inputs](../examples/stellar-catalog-hipparcos.csv) · [Star identifications](../examples/stellar-catalog-identifications.csv)

## Effect on the solar perigee comparison

Longomontanus assigns Venus about 4′ vertical parallax and 5′ refraction. He subtracts ½′ in longitude for their net effect, then 6′ for motion back to 14:20. Subtracting the daytime sextant distance of 47°02′ gives his apparent solar longitude. He subtracts a further 5′ for the solar correction. Changing the evening longitude carries through each subtraction unchanged.

| Evening Venus position used | Venus at 14:20, Aquarius | Apparent Sun, Capricorn | Corrected Sun, Capricorn | Difference from Tycho’s 0°42⅓′ |
| --- | ---: | ---: | ---: | ---: |
| Longomontanus’s reported longitude | 17°50.00′ | 0°48.00′ | 0°43.00′ | +0.67′ |
| Intersection using his published star catalog | 17°49.04′ | 0°47.04′ | 0°42.04′ | −0.29′ |
| Intersection using Tycho’s star catalog | 17°50.43′ | 0°48.43′ | 0°43.43′ | +1.10′ |

His subtraction of the sextant angle as a longitude difference uses only Venus’s longitude. The printed latitude sign therefore has no effect on that arithmetic. For a separate check, hold the reconstructed evening latitude fixed back to 14:20 and place the Sun on the ecliptic. The exact longitude interval is then arccos(cos 47°02′ / cos β), the same for either sign of β. For Longomontanus’s reconstructed low crossing, the interval is **1.05′ shorter** than 47°02′. Keeping his other corrections puts the Sun at **0°43.09′ Capricorn, 0.76′ above** Tycho’s table. The edition supplies the denominator of 42⅓′ from the stated ⅔′ difference. With either historical star catalog the agreement is on the scale of an arcminute. Its precise value depends on the star places and the treatment of the sextant angle. [Original reduction, p. 186](https://archive.org/details/astronomiadanica00long/page/n201/mode/1up) · [The four daytime separations and their refractions](venus-copenhagen-1610.md)

Run `python examples/venus_two_stars.py` to regenerate the two result tables and print the rounding ranges offline. [Calculation](../examples/venus_two_stars.py) · [Source catalog quantities and identifiers](../examples/stellar-catalog-places.csv)
