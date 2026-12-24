# From the observing nights to Tycho’s Venus recap

Tycho asked whether Venus shifted as it descended from the meridian to due west. His note on March 3, 1590 says its change in declination followed its motion from one noon to the next, and puts the expected Ptolemaic effect at about 4′. The recap in the log preserves two ways to find declination on seven dates. One uses the altitude of Venus. The other reads declination from the armillae, or astronomical rings. The nightly entries let us see how much of the difference between them survives a change of instrument reading. [Tycho’s note on p. 52](https://archive.org/details/operaomniaedidit12brahuoft/page/n65/mode/1up) · [Recap on p. 69](https://archive.org/details/operaomniaedidit12brahuoft/page/n82/mode/1up) · [Explore the seven pairs](venus-explorer.html)

## What differs between the two methods?

At the meridian, all seven recap rows give the same **34°05′15″** when the altitude-derived declination is subtracted from the altitude. This implies a working latitude of 55°54′45″. At due west the corresponding spherical calculation is `sin(declination) = sin(latitude) × sin(altitude)`. Applying it to the seven evening recap heights gives declinations within 22″ of the printed reductions. The largest difference is on March 18, when the calculation gives a declination 21.3″ lower than the recap. [Fourteen crossing comparisons](figures/venus-1590-recap-audit.csv)

The first two number columns give the rings minus the altitude-derived declination at each crossing. Their difference measures how far the two methods disagree about the change during the afternoon. The last column repeats that comparison with the individual nightly readings, allowing any recorded ring reading and any recorded height at each crossing. Endpoints describe the choices present on the page. They carry no statistical weight or allowance for a shared instrument error. [Seven differences of changes](figures/venus-1590-method-changes.csv)

| March 1590, Julian | Meridian gap | Evening gap | Evening minus meridian | Range from nightly choices |
| --- | ---: | ---: | ---: | ---: |
| [4](https://archive.org/details/operaomniaedidit12brahuoft/page/n67/mode/1up) | +10″ | +75″ | +65″ | +3″ to +123″ |
| [11](https://archive.org/details/operaomniaedidit12brahuoft/page/n69/mode/1up) | +40″ | +205″ | +165″ | +96″ to +176″ |
| [15](https://archive.org/details/operaomniaedidit12brahuoft/page/n70/mode/1up) | +55″ | +150″ | +95″ | −50″ to +119″ |
| [18](https://archive.org/details/operaomniaedidit12brahuoft/page/n72/mode/1up) | +50″ | −90″ | −140″ | −209″ to −111″ |
| [19](https://archive.org/details/operaomniaedidit12brahuoft/page/n72/mode/1up) | +75″ | −10″ | −85″ | −187″ to −81″ |
| [21](https://archive.org/details/operaomniaedidit12brahuoft/page/n73/mode/1up) | +75″ | −60″ | −135″ | Evening ring reading absent at 90° |
| [26](https://archive.org/details/operaomniaedidit12brahuoft/page/n75/mode/1up) | +5″ | −60″ | −65″ | −207″ to −73″ |

On March 15, the steel and revolving instruments differ by 70″ in meridian altitude. The recap adopts the revolving quadrant’s height. Across all the repeats that day, the method difference can pass through zero. On March 11, 18, and 19 even the closest combinations leave gaps of about 96″, 111″, and 81″ respectively. These gaps change sign over the month. A motion or refraction correction applied equally to both methods cancels from their difference. An independent calibration of the two instruments would be needed to assign the remaining shift to parallax. [Sensitivity to a relative instrument offset](planetary-parallax-recovery.md)

## How the recap uses the nightly records

Four additional dates have blank meridian columns in the recap. The daily entries supply the missing observations. The fixed-star log also records how the observers adjusted the rings during the campaign. [March 27–30 reconstructions](venus-four-nights-1590.md) · [Stellar calibration](venus-stellar-calibration-1590.md)

The association uses the date and the explicitly marked meridian transit or western 90° crossing. The downloadable readings give the page, clock, instrument and alternatives at each occurrence. On March 4 the recap meridian height is exactly halfway between the two quadrants, and its ring declination halfway between the two sights. That evening’s recap also averages the two ring readings, 18°01½′ and 18°02′. A separate note on the same page adopts 18°02′ after correcting the rings, 15″ above the recap. On March 11 the sole height at the evening crossing is 20″ above the recap height. [Nightly readings and instrument labels](../examples/venus-1590-nightly.csv) · [March 4 evening](https://archive.org/details/operaomniaedidit12brahuoft/page/n67/mode/1up)

The printed clock corrections can also be followed. The recap uses both corrected clocks on March 11 and 15, including the March 11 evening correction marked as struck through in the edition. The March 18 and 19 evening recap times are respectively 55 and 60 seconds later than the corrected times at the crossings. The March 21 evening recap is 20 seconds earlier. On March 4 the evening recap is 40 seconds later than the clock beside the reading. The note about a fast clock belongs to noon. These distinctions matter when a motion model is evaluated at the observation times. [March 11 clock and footnote](https://archive.org/details/operaomniaedidit12brahuoft/page/n69/mode/1up) · [Clocks and observing instruments](azimuth-clocks.md)

On March 21 the page gives two heights at 90° but places the 23°21⅓′ ring reading earlier. On March 26 the recap gives 24°27⅔′, 40″ above the higher ring reading at 90°. The same value appears beside 91°. Its route into the recap is undocumented. The printed summary and the nightly alternatives remain independently available. Run `python examples/venus_reductions.py` to reproduce both comparisons. [March 21](https://archive.org/details/operaomniaedidit12brahuoft/page/n73/mode/1up) · [March 26](https://archive.org/details/operaomniaedidit12brahuoft/page/n75/mode/1up) · [Reduction script](../examples/venus_reductions.py)
