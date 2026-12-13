# What can be calculated from Ursus’s *Fundamentum Astronomicum*?

In 1588 Nicolaus Reimers Ursus described a machine driven by a single solar
wheel. How often would its Mars return to opposition? The two wheels marked
Mars give **780.52 days** between successive oppositions on the machine. The
nine intervals in Longomontanus’s table for the years of Tycho’s logs range
from **764.50 to 809.41 days**. Ursus also describes how to find a star’s
right ascension using Venus. Tycho gives the actual readings for one such
observation of Aldebaran, making it possible to repeat both triangles.
[Ursus’s *Fundamentum*](https://arsastronomica.com/works/nicolaus-reimers-ursus-fundamentum-astronomicum/) · [Longomontanus’s oppositions](mars-oppositions.md)

## Mars on the gear plate

Chapter V leaves Earth in one place, turning once a day, and carries the five
planets around with the Sun on its annual circuit. The gear plate labels the
left Mars wheel with **156** teeth and the right Mars wheel with **73**. On
the annually turning carrier, the Mars pointer turns back 73/156 of a
revolution relative to the Sun for each full revolution of the carrier. Its
turn about the planetary center against a fixed direction is consequently
1 − 73/156 = 83/156 of a revolution per year. These are two ways of reading
the motion of the same pointer. [Original gear plate, fol. K4v](https://archive.org/details/den-kbd-all-130017588436-001/page/n96/mode/1up) · [Ursus’s explanation](https://books.arsastronomica.com/Nicolaus_Reimers_Ursus_Fundamentum_Astronomicum.pdf#page=126) · [Günther Oestmann’s working reconstruction, pp. 2–3](https://s98b15932788e1714.jimcontent.com/download/version/1775637250/module/14834402729/name/Zur%20Rekonstruktion%20des%20Planetariums%20von%20Raimarus%20Ursus.pdf#page=3)

Using Ursus’s year of 365 + 97/400 days, the pointer takes
365.2425 × 156/83 = **686.48 days** for one revolution about its center.
Relative to the Sun it takes 365.2425 × 156/73 = **780.52 days**.
In the instrument’s circular arrangement the outer planet comes into line
with Earth and the Sun once on the opposition side in each such interval.
The gear sizes and year come from the book. The periods in days are
calculated here. [Chapter V, the year](https://books.arsastronomica.com/Nicolaus_Reimers_Ursus_Fundamentum_Astronomicum.pdf#page=119)

[Try the wheel](atlas.html#wheel). Set both arms to 0° and advance a quarter
of the relative turn. Changing the Mars arm from 1.5 to 3 solar arms changes
the direction seen from Earth. With either length, the first opposition
falls on day 390.26. Start the Mars arm at 180° instead and the machine
begins at opposition. The next one still follows 780.52 days later. These
settings illustrate the geometry. They have no calendar origin.

Longomontanus gives dates and hours for fourteen oppositions referred to the
true Sun. Rows I–X fall within the years of the observing logs. Taking
successive differences of their Old Style dates and hours from noon gives
the following comparison. A positive difference means that more days elapsed
in the table. [Longomontanus’s source table](../examples/mars-oppositions.csv) · [How the recorded positions were reduced to oppositions](mars-opposition-reductions.md)

| Opposition intervals | Number | Shortest | Longest | Mean | Mean minus gear |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1580–1600, I–X | 9 | 764.50 d | 809.41 d | 777.84 d | −2.68 d |
| 1580–1597, I–IX | 8 | 764.50 d | 809.41 d | 779.33 d | −1.19 d |

The second row shows the effect of the last date. Row X prints June, while
its mean longitude points to January 1600. The interval ending at row X uses
January. These are spacings between Longomontanus’s
tabulated events. Neither the period nor any instrument setting was fitted to
the table. [All nine intervals with source row identifiers](figures/ursus-oppositions.csv) · [The January 1600 date](mars-1600.md)

### What would place Mars on a particular night?

A dated longitude needs the Sun’s direction at an epoch and the Mars
pointer’s setting at that same epoch. It also needs the length of the
Sun-to-Mars arm relative to the Earth-to-Sun arm. The longitude viewed from
Earth is the direction of the sum of those two arms. Different arm lengths
or starting settings give different longitudes at the same gear rate. The
text places Mars between the Sun and Jupiter and leaves open whether the
planets’ common center lies in the Sun or a short distance from it. The
figure shows the order of the circles, and Chapter V gives neither a dated
Mars setting nor a numerical Mars arm length. The five-degree inclination in
the chapter belongs to the Moon. An independent nightly Mars longitude and
latitude therefore remain undetermined from this construction.
[Chapter V, planetary order](https://books.arsastronomica.com/Nicolaus_Reimers_Ursus_Fundamentum_Astronomicum.pdf#page=119) · [Center and lunar inclination](https://books.arsastronomica.com/Nicolaus_Reimers_Ursus_Fundamentum_Astronomicum.pdf#page=123) · [Figure of the world system](https://books.arsastronomica.com/Nicolaus_Reimers_Ursus_Fundamentum_Astronomicum.pdf#page=127)

## From the daytime Sun to Aldebaran at night

Ursus gives the observing instructions in Chapter IV. Measure the distance
from the Sun to Venus by day, then from Venus to a star at night. The angular
distance and the two declinations determine the angle at the celestial pole
in each triangle. That angle is the difference in right ascension. Add or
subtract according to the order of the bodies. Ursus credits the Prince of
Hesse with a 1588 right ascension for Aldebaran. The edition preserves an
uncertain minute figure, **63° 1[?]′**, beside a value in words that reads
**63°10′**. It gives no two measured distances or paired observing hours for
that determination. [Ursus, Chapter IV, pp. 110–112 of the translation](https://books.arsastronomica.com/Nicolaus_Reimers_Ursus_Fundamentum_Astronomicum.pdf#page=110)

Tycho documents both observations in a different determination on February
26, 1582. At 3h35 after noon, Venus was 46°10½′ from the Sun. At 7h05, it
was 30°59′ from Aldebaran. For distance *d* and signed declinations *a* and
*b*, the cosine of the angle at the pole is
(cos *d* − sin *a* sin *b*) / (cos *a* cos *b*). Both differences are added
in this observation. [Tycho’s *Progymnasmata*, printed pp. 157–159](https://books.arsastronomica.com/Tycho_Brahe_Astronomiae_Instauratae_Progymnasmata.pdf#page=244)

| Stage | From the two triangles and printed corrections | Tycho’s value |
| --- | ---: | ---: |
| Afternoon Sun–Venus difference in right ascension | 41°54′57.4″ | 41°54′58″ |
| Apparent right ascension of Venus at the second observation | 30°49′40.4″ | 30°49′41″ |
| Evening Venus–Aldebaran difference in right ascension | 32°11′05.5″ | 32°11′06″ |
| Right ascension of Aldebaran, February 26, 1582 | **63°00′45.9″** | **63°00′47″** |

The afternoon calculation begins with the apparent Sun at 348°47′30″.
Tycho adds 32″ for parallax and 30″ for refraction to the apparent right
ascension of Venus, advances Venus by 8′18″ over the 3½ hours, then subtracts
2′07″ for evening parallax. We carry the unrounded angles and use his
evening triangle’s polar distance of 74°34⅚′. The preceding prose gives the
Venus declination as 15°25⅛′, with an uncertain denominator in the edition.
The final 1.1″ difference measures the repeatability of the printed
calculation. Tycho’s table for the end of 1585 gives Aldebaran as 63°03¾′,
6′15″ below the 1588 Hesse value in words. The epochs differ and the Hesse
observations would be needed to trace that difference to individual
measurements. [Arithmetic by stage](figures/ursus-aldebaran.csv) · [Tycho’s triangle](https://books.arsastronomica.com/Tycho_Brahe_Astronomiae_Instauratae_Progymnasmata.pdf#page=247) · [Tycho’s star table](https://books.arsastronomica.com/Tycho_Brahe_Astronomiae_Instauratae_Progymnasmata.pdf#page=307)

## Ursus’s own worked examples

In Chapter II Ursus shows how to recover one part of a sine table from the
other two. With the radius set to one, sin 87° − sin 33° gives
**0.453990499740**, the sine of 27°. His second example gives sin 54° by
subtracting sin 6° from sin 66°. His third gives sin 66° by adding sin 54°
and sin 6°. All three agree with the direct sine at the twelve decimal
places shown in the downloadable table. The last example says to count down
from 70, although its rule says 60 and its stated operand is 54°. The
calculation uses the stated operand. [Ursus, Chapter II](https://books.arsastronomica.com/Nicolaus_Reimers_Ursus_Fundamentum_Astronomicum.pdf#page=33) · [The three calculations](figures/ursus-sines.csv)

## Reproducing the study

Run `python examples/ursus.py` from the repository root to regenerate the
three result tables. Add `--catalog downloads/tychonides.sqlite` to verify
the selected source readings against the released catalog. Its 43 entries
from the *Fundamentum* include the gear numbers, the year, and both renderings
of the Hesse value. The labels on the gear plate and the Chapter II operands
are read directly from the cited pages. [Source quantities](../examples/ursus-inputs.csv) · [Calculation](../examples/ursus.py)
