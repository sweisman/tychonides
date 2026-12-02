# How solar parallax changes the duration of a lunar eclipse

Tycho used a solar parallax of 3′ and recorded when the Moon entered and left the Earth’s shadow. Riccioli later brought together fourteen observers’ contact times for a single eclipse. How far would the predicted contacts move if the construction used a different solar distance? Over the ten eclipses in the shadow study, including the Sun’s dated horizontal parallax of **8.65″ to 8.92″** makes the umbral passage **31 to 85 seconds longer** than setting that angle to zero. Changing the dated value to **3′** adds a further **10 to 25 minutes**. The Moon follows the same path in each comparison. [Earth’s shadow measured from the eclipses](eclipse-shadow.md) · [Tycho’s and Riccioli’s shadow constructions](semidiameters.md)

## Contact by contact

The *whole passage* runs from the Moon’s first contact with the dark central shadow (U1) to its last (U4). *Totality* runs from the moment the whole lunar disk lies inside that shadow (U2) until the first part reappears (U3). Each row follows one eclipse. A negative change means the contact comes earlier. The first four numerical columns change only the solar parallax from zero to the dated value. The final two change it from the dated value to Tycho’s 180″. All changes are in seconds. [NASA’s lunar eclipse contact definitions](https://eclipse.gsfc.nasa.gov/LEcat5/LEcatkey.html)

| Eclipse | First contact, dated − zero | Last contact, dated − zero | Whole passage, dated − zero | Totality, dated − zero | Whole passage, 180″ − dated | Totality, 180″ − dated |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Apr. 2, 1577 | −16 | +16 | +31 | +33 | +612 | +642 |
| Sept. 15, 1578 | −43 | +43 | +85 | — | +1,516 | — |
| Jan. 31, 1580 | −22 | +21 | +43 | +141 | +821 | +1,835 |
| Jan. 19, 1581 | −21 | +21 | +42 | +50 | +798 | +925 |
| Nov. 7, 1584 | −16 | +16 | +33 | +34 | +629 | +655 |
| Sept. 6, 1587 | −23 | +23 | +46 | — | +887 | — |
| Mar. 2, 1588 | −17 | +17 | +35 | +41 | +671 | +773 |
| June 14, 1592 | −24 | +24 | +48 | — | +940 | — |
| Feb. 9, 1598, as listed | −22 | +22 | +44 | — | +834 | +3,051 |
| Apr. 14, 1642 | −17 | +17 | +34 | +36 | +667 | +691 |

A dash means neither construction in that comparison produces totality. In **1598** the 180″ construction introduces **50 minutes 51 seconds of totality**, where the zero and dated constructions leave part of the Moon illuminated. Tycho listed 11½ digits out of 12. The date in the table is the Julian date as printed in his list. For the calculation the study uses the nearest opposition, one day later than his listing implies. Dates through 1598 follow the Julian calendar. The 1642 date is Gregorian. [Tycho’s four recorded magnitudes and the date of 1598](eclipse-shadow.md#tychos-four-partial-eclipses)

The roughly 8.7″ angle is the Sun’s horizontal parallax, the angle one equatorial Earth radius subtends at the Sun. Including it widens the predicted shadow. The Moon can cross its edge nearly head-on or at a slant. Near a grazing contact the Moon takes longer to cross the extra width. On the **1580** track, the dated angle adds 43 seconds to the whole passage and 2 minutes 21 seconds to totality. Changing the radius leaves the instant of closest approach to the shadow axis fixed.

## What could an observer time?

**September 15, 1578.** In this shallow partial eclipse the modern solar angle has its largest effect on the whole passage, 85 seconds. The two retained accounts give 104 and 105 minutes. The construction gives 104 minutes 18 seconds at zero parallax and 105 minutes 43 seconds at the dated value. The one-minute difference between accounts is itself comparable to the effect being sought. [Tycho’s timed accounts](eclipse-shadow.md#the-eclipses-timed-in-tychos-logs)

**April 14, 1642.** At the dated solar parallax the calculated passage lasts 220.3 minutes, with 98.0 minutes of totality. Among the thirteen observers with usable outer contacts, the printed durations range from **218.0 to 242.3 minutes**, with a median of 224.0. Twelve observers give totality lasting **80.0 to 104.3 minutes**, with a median of 96.0. Removing the solar parallax shortens those calculated durations by 34 and 36 seconds. The spread in the reported durations is much larger. Moreover, the two medians fall on opposite sides of their respective calculations. Increasing the shadow radius lengthens both durations together. The Pisa end time, which falls near the other observers’ emergence from totality, is retained separately. [Riccioli’s fourteen accounts](eclipse-shadow.md#the-eclipse-of-april-14-1642)

**November 7, 1584.** At Hven the reduction adopts 12:15 for total immersion and estimates the first emergence at 13:57, four minutes before a sliver was already visible. It explicitly gives **1 hour 42 minutes** in darkness. At Rostock, Heinrich Brucaeus determined times using the altitude of Procyon. His inner contacts give **1 hour 40 minutes 8 seconds** and his outer contacts give **3 hours 46 minutes 32 seconds**. The dated calculation gives **1 hour 35 minutes 2 seconds** of totality. Removing solar parallax shortens it by 34 seconds. The two historical reductions differ from each other by 1 minute 52 seconds. Their contact times include the observers’ judgments about the first and last visible light. The seconds printed at Rostock express the result of reducing an altitude. [Hven reduction, vol. X, p. 310](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Primus.pdf#page=724) · [Brucaeus’s observations and derived times, p. 313](https://books.arsastronomica.com/Tycho_Brahe_Thesaurus_Observationum_Tomus_Primus.pdf#page=731)

The account table gives every complete duration in the parent study’s selected timings, plus those three supplementary reductions. It retains source IDs and labels for the struck-out 1578 account and the queried 1642 Pisa end. A missing phase supplies no measured duration. Accounts from the same observations can share clocks, reductions, and judgments of the shadow edge. [Account-level measurements and residuals](figures/eclipse-contact-observations.csv)

## Construction and reproduction

At lunar distance the small-angle geometric radius of the umbra is the Moon’s horizontal parallax **plus** the Sun’s horizontal parallax **minus** the Sun’s apparent semidiameter. For each night the calculation holds both apparent body sizes, the lunar parallax, and the Moon’s track relative to the shadow axis fixed. It varies just the solar parallax in this expression, then applies the same 2% atmospheric enlargement in all three cases. The 180″ column isolates Tycho’s adopted solar angle within this common geometry. Predicting an eclipse entirely from his tables would also change the lunar path, the body sizes, and the shadow construction. The atmosphere makes the observed edge diffuse. [Shadow geometry and atmospheric convention](semidiameters.md) · [NASA on observing the umbral edge](https://eclipse.gsfc.nasa.gov/OH/crater/Crater.html)

Run `python examples/eclipse_contact_times.py --catalog downloads/tychonides.sqlite` from the repository root. The script uses the same cached DE441 paths and interpolated contacts as the parent study. The catalog option checks the five additional 1584 source expressions. The catalog preserves their printed numerals. The hours, minutes, seconds, and contact labels in the study input follow the adjoining prose. Each of the 30 scenario rows gives the modeled contacts in seconds from greatest eclipse and the two durations. A missing inner contact stays empty and the duration of totality is zero. [Calculation](../examples/eclipse_contact_times.py) · [Five 1584 source expressions and their interpretation](../examples/eclipse-contact-1584-inputs.csv) · [All contacts and durations](figures/eclipse-contact-scenarios.csv)
