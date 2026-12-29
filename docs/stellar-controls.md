# Can the stars check both the air and the instrument?

Tycho’s observers measured stars to find out what had happened to Mars. The stars could test the air, as in [March 1587](march-refraction.md), or tell the observer how much to add to an instrument reading. A star used to set the instrument cannot also serve as a completely independent check on the same setting.

Three tests follow that distinction from a sextant to an observatory clock. One arcsecond (″) is one sixtieth of an arcminute (′).

## What did Hevelius reproduce?

Look at the entry for Pollux and Regulus on p. 356 of Hevelius’s *Machina Coelestis*, part II. The median of the twelve numerical entries in his column is **37° exactly**. The T.O. entry attributed to Tycho’s observations also gives 37°. Could we identify its source?

On [March 14, 1596, XIII, p. 47](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Quartus.pdf#page=138), Tycho’s observers took the distance between Regulus and the lower head of Gemini to check the sextant. Their first reading is 37°. Both repeats give 36° 59¾′, or 15″ less. We have an exact counterpart and two slightly different ones. Hevelius’s heading by itself does not identify a night.

The [night preceding January 20, 1600, XIII, p. 220](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Quartus.pdf#page=565) tells us how a star check could reach Mars.

| Pair | Sextant | Expected from the record | Shortfall |
| --- | ---: | ---: | ---: |
| Regulus and Procyon | 37° 18′ | 37° 19½′ | 90″ |
| Regulus and Pollux | 36° 58′ | 36° 59⅔′ | 100″ |

The observers chose [90″](../resources/catalog/search.html?source=tycho-oo-13&id=assertion-v13-a84b0ea03db95f829aac) for the sextant. For Mars and Pollux the [measured angle](../resources/catalog/search.html?source=tycho-oo-13&id=assertion-v13-a6e8eaad6af4e2b80b92) was 24° 27⅚′. Turn the fraction into 50″, add 1′ 30″ and obtain the [adopted angle](../resources/catalog/search.html?source=tycho-oo-13&id=assertion-v13-9ed31e5648a535419d7a) of **24° 29′ 20″**. The adjustment is documented. The references leave a 10″ spread in how much to add.

Hevelius’s letters column for Procyon and Regulus on p. 305 gives 37° 19½′, exactly the **expected** angle in the 1600 check. Treating it as the sextant reading would erase the discrepancy. His own median is 37° 21′ 30″. For Castor and Pollux on p. 354, T.O. gives 4° 31′. That value also occurs among the two undated Gemini checks on X, p. 29. Keep the other one, 4° 25′, and the much smaller 4° 10′ on XIII, p. 106, in view. They cannot be resolved by choosing the closest number.

[Thirteen log entries for three additional pairs](figures/optical/danzig-traces.csv) · [Comparison headings](figures/optical/hevelius-blocks.csv) · [Individual columns and identifiers](figures/optical/hevelius-entries.csv) · [Regulus and Spica](hevelius-angles.md)

The name screen takes the lower or southern head as Pollux, the upper or northern as Castor, the two heads together as the pair, the heart of Leo as Regulus and Canis Minor as Procyon. These are working identifications. The screen retains expectations, adopted inputs and repeats with their roles. The book’s partial headings leave open which reports came through a letter or an intermediate calculation. The numerical agreements do not prove independent replications.

## Could Flamsteed predict another night?

Flamsteed’s Greenwich observations give a further test. Use the diagonal lines of the sextant to read an angle. Read the same setting again from the screw. If the air moves the stars, **both scales see that same change**. Subtract one reading from the other and the common view cancels.

On [Part II, p. 3](https://www.digitale-sammlungen.de/en/view/bsb10485039?page=67) and [p. 4](https://www.digitale-sammlungen.de/en/view/bsb10485039?page=68), Aldebaran is paired with α, β and γ in Aries. We used 24 settings with printed times. On February 7 the new heading MDCLXXX gives **1680**. The export preserves the earlier 1679 date screen alongside the worksheet date. Apparent hours run from noon. Untimed repeats receive no invented times.

| Old Style date | Timed settings | Median screw minus diagonal |
| --- | ---: | ---: |
| September 1, 1679 | 3 | −5″ |
| November 17, 1679 | 6 | 0″ |
| February 7, 1680 | 6 | +22.5″ |
| February 17, 1680 | 6 | +25″ |
| November 13, 1680 | 2 | −8.5″ |
| November 27, 1680 | 1 | −9″ |

For a comparison that keeps the same stars, take the first timed α setting on November 17 and February 17. The diagonal reads 35° 32′ 5″ both times. The screw goes from 35° 32′ 5″ to 35° 32′ 28″. **The size of the seasonal change depends on which scale we read.** This difference could arise in the instrument, the reading or its conversion. We cannot assign it to the air acting on the common image, or identify the better scale by agreement with a preferred theory.

### Hide one night at a time

Use Tycho’s star positions, the Danish solar calculation and the [same projection used for the Yed pairs](bootes-controls.md#reproduction). The working identifiers for Aldebaran and α, β, γ Arietis are HIP 21421, 9884, 8903 and 8832 in the [crosswalk](../examples/stellar-catalog-identifications.csv). The lowest reconstructed height is 36.6°. This is a useful high-sky control. The Spica measurements only supply low-altitude corrections, so their rule reverts to Tycho’s printed zero here.

For each star pair and scale, withhold a whole night. Subtract the proposed angular change from each other reading. Take the median within each night, then the median across nights. On the hidden night put its calculated change back and measure the error. Repeat for all **14 pair-nights**, six for α and four each for β and γ. The optional annual term has a fixed strength of 20.5″ projected separately onto both stars. No constant of aberration was fitted to these readings.

| Air rule | Diagonal | Diagonal with annual term | Screw | Screw with annual term |
| --- | ---: | ---: | ---: | ---: |
| No lift, Tycho or Spica extension | 11.25″ | 7.23″ | 18.00″ | 10.07″ |
| Flamsteed | 6.88″ | 7.51″ | 21.85″ | 13.76″ |
| Bennett standard atmosphere | 6.04″ | 7.97″ | 22.23″ | 13.60″ |

The entries are median absolute prediction errors. The smallest diagonal error comes from standard air alone. The screw favors the annual term with zero lift. Under Flamsteed’s rule, adding the annual term helps the screw and slightly worsens the diagonal. The six nights share one reference star, the trials reuse training nights and November has more coverage. Small differences in this table cannot establish which physical cause prevailed. The next discriminating check is another instrument or reversed settings at the same heights and seasons, including stars **below** Tycho’s cutoff.

### How much depends on February?

Use just the four nights when all three pairs were timed. Both scales now favor the fixed annual term with zero lift, at 7.87″ and 10.07″. Start again with the six nights, remove **one whole date** and repeat the predictions for those left. Removing either February night changes the best screw prediction to Bennett air alone. Removing any one of the other four dates leaves the screw favoring the annual term with zero lift. That sensitivity matters because February is precisely when the two scales disagree most. The data do not separate season from instrument behavior.

[All eight selections](figures/optical/aries-sensitivity.csv) use the complete sample, the four shared nights and each single-date omission. A date in the sample column is the night left out of the entire analysis.

[Settings with both readings and reconstructed heights](figures/optical/aries-settings.csv) · [All 280 predictions](figures/optical/aries-predictions.csv)

## How independent were the observatory clocks?

[Try the three paths through the calculation](observation-lab.html#circularity). For each comparison in 1859, take the interval between two stars on one date and subtract the interval between those stars on a second date. The four passages must have the early timings and the final corrected positions. An offset common to each night cancels. A clock changing speed between the stars survives.

The possible circle is specific. Predicted positions may already contain annual aberration. An observer can use those positions to calibrate a clock. If the adjusted positions are then used to recover the annual effect, we must ask how much came from the reference. [Greenwich](annual-motion-1859.md#greenwich-transit-clock) and [Paris](annual-motion-1859.md#paris-meridian-telescope) had different instruments but could share tabular inputs. The geographic separation alone does not make those inputs independent.

### Remove the reference entries

Split the same [nine-term calculation](calibration-1859.md#before-and-after-setting-the-clock) by how many of the four readings carry the tabulated right-ascension seconds field. The columns give the fitted strength in arcseconds. They are not individual angles on the sky.

| Observatory and table coverage | Comparisons | Distinct stars | Early | Published | Table alone |
| --- | ---: | ---: | ---: | ---: | ---: |
| Greenwich, four | 820 | 112 | 21.33 | 20.40 | 20.47 |
| Greenwich, one to three | 150 | 63 | 16.95 | 17.64 | — |
| Greenwich, none | 14 | 9 | Undetermined | Undetermined | — |
| Paris, four | 20,437 | 100 | 19.08 | 19.06 | 20.28 |
| Paris, one to three | 961 | 100 | 19.68 | 19.58 | — |
| Paris, none | 22 | 10 | Unstable | Unstable | — |

**The final corrections did not create the entire pattern.** On the fully tabulated comparisons, nearly that much is present in the earliest selected timings. Substituting the table for every measured interval also returns about 20″, as expected. That last exercise has no independent force as a measurement.

What happens if we exclude every star with a tabular entry anywhere in the selected register? It leaves the same 14 and 22 comparisons. Greenwich can separate only six combinations of the nine terms. Paris gives 76.55″ on the early timings, but dropping one star at a time leaves two unsolvable fits and eight estimates from −862.8″ to +59.4″. That range diagnoses instability. It is not a plausible interval for aberration. A missing field cannot demonstrate that the star or clock had no earlier calibration.

The strongest remaining test would use independent records of clock rate, the actual calibration stars and adjustments between passages. Observing away from the meridian can also [separate local hour from season](anomalous-refraction.md). A daily error can imitate the pattern in a simulation. We still need a measured disturbance with the required size and direction.

[Reference tests with rank and omissions](figures/optical/reference-tests.csv) · [Original clock links](figures/optical/calibration-1859-clocks.csv) · [Calculation](../examples/observational_checks.py)

Run `python examples/observational_checks.py downloads/tychonides.sqlite docs/figures/optical` with release 1.4.15 and the analysis dependencies. GT and PT mean Greenwich and Paris transits. Angles in the three stellar exports are arcseconds except for the two heights in degrees. Omissions apply to the early fit with no tabular entries. The geometry uses no radar measurements or planetary ephemeris.
