# Four more nights in Tycho’s Venus parallax experiment

Tycho compared Venus near the meridian and due west to see whether its declination changed by more than its own motion could explain. His March 1590 recap gives seven complete pairs. Four more rows, March 27–30, give the two clocks and the western results but leave the meridian angles blank. On all four dates the daily log explicitly marks both crossings and names the instruments. Those observations make four further comparisons possible. [Recap, *Opera Omnia* XII, p. 69](https://archive.org/details/operaomniaedidit12brahuoft/page/n82/mode/1up) · [The seven recap pairs](venus-nightly-1590.md)

## What the four nights add

The table gives the evening change from the meridian in arcseconds of declination. The altitude column uses the mean of the steel and revolving instruments at each crossing, since both instruments observed both crossings every day. The rings column averages the direct declination readings at each crossing. The last column shows what happens if the mural quadrant supplies the meridian height. These choices are modern reconstructions. Tycho’s blank cells remain visible in the source.

| March 1590, Julian | Change from altitude | Change on the rings | Rings minus altitude change | Same difference using mural meridian |
| --- | ---: | ---: | ---: | ---: |
| 27 | +127″ | +75″ | −52″ | +98″ |
| 28 | +285″ | +100″ | −185″ | −93″ |
| 29 | +238″ | +97.5″ | −140″ | −45″ |
| 30 | +204″ | +105″ | −99″ | −29″ |

The four comparisons with the steel and revolving instruments continue the sign seen on March 18, 19, 21, and 26. Using either of those instruments alone also gives a negative difference on all four new dates. On March 27 the mean mural height exceeds their mean by 2′30″, enough to reverse that night’s result. The differences among instruments are larger than the modern modeled evening-minus-meridian parallax in declination, −3.02″ to −3.17″ across these dates. [All sixteen reductions](figures/venus-1590-late-crossings.csv) · [Independent checks of the rings](venus-stellar-calibration-1590.md)

## Which entries were paired?

The selection uses the date, the stated meridian transit, and the crossing explicitly labeled 90° west. At the meridian the calculation subtracts 34°05′15″ from the observed altitude, the common difference in all seven completed recap rows. Due west it uses `sin(declination) = sin(latitude) × sin(altitude)` with the implied latitude of 55°54′45″. The reconstructed evening declinations from the two-instrument mean differ from the printed evening reductions by −3.3″, +0.1″, −2.4″, and −15.6″ in date order. The four nightly ring means differ from the evening recap by 0″, −15″, −15″, and −30″. The readings and alternatives are retained individually. [Nightly inputs and recap fields](../examples/venus-1590-late-crossings.csv) · [March 27](https://archive.org/details/operaomniaedidit12brahuoft/page/n75/mode/1up) · [March 28–29](https://archive.org/details/operaomniaedidit12brahuoft/page/n76/mode/1up) · [March 29–30](https://archive.org/details/operaomniaedidit12brahuoft/page/n77/mode/1up)

The ephemeris uses the nightly clock marked corrected at the crossing when available, otherwise its recorded clock. March 29 illustrates why the distinction matters. The corrected 7:16:15 printed in the recap is bracketed with the **89°** row in the daily log. The 90° crossing has its own clock of 7:17:20. Using the recap clocks throughout changes the modeled geocentric motion by at most 0.57″ across the four nights. At the nightly epochs that motion falls from +134.49″ on March 27 to +110.99″ on March 30. Comparing geocentric and airless topocentric DE441 declinations isolates the predicted diurnal contribution at the same epochs. Historical clocks are treated as local mean hours after noon, as in the seven-pair comparison. The instrument comparison uses the reported heights as they stand, with no extra refraction correction. [Cached directions](../examples/venus-1590-late-ephemeris.csv) · [Offline calculation](../examples/venus_1590_campaign.py)

## Reproduce the comparison

The [campaign calculation](../examples/venus_1590_campaign.py) uses saved inputs for all three comparisons. Run `python examples/venus_1590_campaign.py --output work/venus-check` from the checkout. Compare the file for [the four evenings](figures/venus-1590-late-crossings.csv) with the published rows. [Explore the eleven afternoons](venus-explorer.html) · [Instrument choices and parallax](venus-parallax-recovery-1590.md)
