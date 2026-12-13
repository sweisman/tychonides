# Venus rising beside Jupiter on December 19, 1590

Tycho attributed a change in the angular distance between Venus and Jupiter before sunrise to changing refraction as Venus rose. The log gives six distances and six Venus heights over 31 minutes 20 seconds. **The separation grew by 3′25″.** Airless topocentric positions predict 1′25″ of growth. Applying Tycho’s stellar refraction table to both planets gives 3′23″ between the endpoints, although individual readings depart from that curve. [Original observing page, *Opera Omnia* XII, p. 69](https://archive.org/details/operaomniaedidit12brahuoft/page/n82/mode/1up) · [Ars Astronomica edition, p. 209](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Tertius.pdf#page=209)

![Separation growth from the first reading. The six measurements rise unevenly from zero to 3.42 arcminutes. Airless geometry gives 1.42 arcminutes at the endpoint, the two historical refraction scenarios about 3.4, and Bennett 4.15.](figures/venus-1590-jupiter-dawn.png)

| Clock in the log | Height of Venus | Measured separation | Growth from first reading | Modeled growth, Tycho stellar |
| --- | ---: | ---: | ---: | ---: |
| [8:23:55](../resources/catalog/search.html?source=tycho-oo-12&id=assertion-v12-7abc09a03a18b8ff8524) | 2°23′ | [39°09′50″](../resources/catalog/search.html?source=tycho-oo-12&id=assertion-v12-070a0f8ed998c2c78696) | 0″ | 0″ |
| [8:26:00](../resources/catalog/search.html?source=tycho-oo-12&id=assertion-v12-a9130ac4fa42416a95b4) | 2°35′ | [39°09′50″](../resources/catalog/search.html?source=tycho-oo-12&id=assertion-v12-658082fc819c5a436e01) | 0″ | 16″ |
| [8:29:50](../resources/catalog/search.html?source=tycho-oo-12&id=assertion-v12-d44f299df8ea6521df38) | 2°51′ | [39°10′15″](../resources/catalog/search.html?source=tycho-oo-12&id=assertion-v12-f652ba0837526c04bc6a) | 25″ | 45″ |
| [8:33:50](../resources/catalog/search.html?source=tycho-oo-12&id=assertion-v12-bb09e84d2eee39059aa2) | 3°12′ | [39°11′15″](../resources/catalog/search.html?source=tycho-oo-12&id=assertion-v12-f794f28579b4653dca3d) | 85″ | 74″ |
| [8:37:30](../resources/catalog/search.html?source=tycho-oo-12&id=assertion-v12-56692325ca261927104f) | 4°00′ | [39°12′40″](../resources/catalog/search.html?source=tycho-oo-12&id=assertion-v12-e3fdfcede7227a45d465) | 170″ | 98″ |
| [8:55:15](../resources/catalog/search.html?source=tycho-oo-12&id=assertion-v12-c2ef896363f89fd162f9) | 5°05′ | [39°13′15″](../resources/catalog/search.html?source=tycho-oo-12&id=assertion-v12-ee29ea934b6c5844b1b3) | 205″ | 203″ |

At 8:37:30 the measured growth exceeds the stellar-table result by 72″. The absolute calculated separations exceed the first and last readings by 98″ and 96″ respectively. Comparing the change cancels any constant offset common to the interval. It preserves departures within it. [Six observations and catalog IDs](../examples/venus-1590-jupiter-dawn.csv) · [All modeled separations and differences](figures/venus-1590-jupiter-dawn.csv)

Catalog 1.4.9 identifies each angle as a measured separation of Venus from Jupiter and associates it with the observing clock on the same printed row. The times and separations in the table link to their individual catalog records.

## Clock, geometry, and atmosphere

The same page records Spica crossing the meridian at 7:02:40 on the clock. Its modeled transit at Uraniborg is about 6:34:32 local mean solar time on December 19, Julian. The calculation adds each **recorded elapsed interval** to the transit, treating the clock rate as uniform over the session. It uses Spica’s Hipparcos position carried to the date, apparent sidereal time, and airless JPL DE441 directions from Uraniborg. The log also gives sunrise at 8:12 on the clock while describing the last observation as near sunrise. Its ordering leaves an additional timing ambiguity. Shifting the Spica-based epochs by two minutes either way gives endpoint growth of 198″ to 214″ under the stellar rule. This is a sensitivity test, not a measured clock error. [Spica and epoch calculation](../examples/venus_1590_ephemeris.py) · [Cached topocentric directions](../examples/venus-1590-dawn-ephemeris.csv)

The airless directions include the observer’s displacement from Earth’s center. Each refraction prescription raises both planets along their own vertical circles and then recomputes the angular separation. Tycho’s stellar table adds 118″ of growth to the 85″ airless change. Taking the mean of his solar and stellar tables for Venus, a later choice described by Longomontanus, gives 209″ total growth. This last comparison inherits Tycho’s adopted solar parallax through the solar half of the mean. Bennett’s formula at 1010 hPa and 10 °C gives 249″. The log provides no pressure or temperature for these six sightings. [Historical refraction tables](refraction-tables.md) · [Longomontanus’s Venus rule](venus-copenhagen-1610.md)

With the stellar table, the modeled apparent Venus heights at the endpoints are 2.99° and 5.55°. The corresponding recorded heights are 2.38° and 5.08°. Using each recorded Venus height as the argument to the refraction table, while retaining the same airless directions and Jupiter correction, gives **242″** of endpoint growth. The observations support a refraction contribution of the size Tycho describes. Their absolute elevations and intermediate separations limit how precisely they distinguish among the prescriptions. [Offline calculation and plot](../examples/venus_1590_campaign.py)

## Reproduce the comparison

The [campaign calculation](../examples/venus_1590_campaign.py) uses saved inputs for all three comparisons. Run `python examples/venus_1590_campaign.py --output work/venus-check` from the checkout. Compare the file for [the six dawn readings](figures/venus-1590-jupiter-dawn.csv) with the published rows. [Explore the eleven afternoons](venus-explorer.html) · [Instrument choices and parallax](venus-parallax-recovery-1590.md)
