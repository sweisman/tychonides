# The fixed-star checks during Tycho’s Venus experiment

Could the difference between Tycho’s armillary rings and his altitude-derived declinations be measured independently of Venus? **Yes, for particular stars and instrument settings.** During March 1590 his observers measured fixed stars by both methods, recorded the differences, and twice described how they aligned the instrument. The dates and directions matter when applying these checks to Venus. [Fixed-star comparisons, *Opera Omnia* XII, p. 86](https://archive.org/details/operaomniaedidit12brahuoft/page/n99/mode/1up) · [March 15–17 adjustments, p. 87](https://archive.org/details/operaomniaedidit12brahuoft/page/n100/mode/1up)

## The rings before and after adjustment

The signed values below are the direct ring declination minus the star’s declination from a meridian altitude. Ranges retain the individual sights. These are comparisons the observer could make without knowing Venus’s motion, distance, or parallax.

| Date, Julian | Independent star check | Rings minus meridian declination |
| --- | --- | ---: |
| March 1 | Head of Medusa (Algol), explicitly compared in the log | +60″ |
| March 6 | Aldebaran, 22°30′ high and 82°54′ west from the meridian | +165″ to +170″ |
| March 6 | Arcturus, 28° high and 87°07′ toward the east | −105″ to −60″ |
| March 15 | Bright star of Perseus, before adjustment | +170″ |
| March 15 | Capella | 0″ to +30″ |
| March 16 | Capella, after adjustment | −105″ |
| March 16 | Arcturus, after adjustment | +45″ to +90″ |
| March 17 | Algol, before and after the second alignment, against the March 15 reference | −120″ to −90″ before, +15″ to +30″ after |

On March 6 the fixed-star table gives ring readings, stellar heights and azimuths taken from the globe. It supplies a meridian-derived declination for ten rows. The nine western rows give individual offsets from +45″ to +170″. The eastern Arcturus row has the opposite sign. Aldebaran’s position comes especially close to the geometry of the early Venus evenings. Its two sights average +167.5″ relative to its meridian reference. A note at the end of the evening says clouds prevented the intended correction. The output retains the rows with blank reference columns and keeps repeated notes outside the table from counting as independent measurements. [Full March 6 table](https://archive.org/details/operaomniaedidit12brahuoft/page/n99/mode/1up) · [Reviewed star inputs](../examples/venus-1590-calibration-stars.csv)

On March 16 the observers set the rings to **48°19′30″** on the bright star of the side of Perseus, using its meridian altitude. Agreement on that star follows from the adjustment. The other stars test its transfer. The sights on the star in the right hip of Perseus fall between −30″ and +15″, while Capella and Arcturus differ in opposite directions. On March 17 the observers again aimed the rings using 48°19′30″ on the Perseus reference. The mean of the two Algol readings moved by +127.5″ across that adjustment. The March 17 calculations explicitly identify the earlier dates of the meridian references. [Alignment and independent checks](figures/venus-1590-stellar-calibration.csv) · [March 17 continuation, p. 88](https://archive.org/details/operaomniaedidit12brahuoft/page/n101/mode/1up)

## What transfers to Venus?

For the first three complete Venus pairs the rings give a larger afternoon change than the altitude reduction, by +65″ to +165″. After the March 16–17 alignments the four later complete pairs have differences of −65″ to −140″. The new four-night reconstruction also changes with the choice of meridian quadrant. The star observations establish that disagreements of this size occurred independently of Venus and that the instrument settings changed during the campaign. [Seven published pairs](venus-nightly-1590.md) · [March 27–30](venus-four-nights-1590.md)

The stellar references were derived on the meridian, and the globe furnished the March 6 azimuths. The record does not give a star observed with both Venus setups at the meridian and due west on every Venus date. A single offset measured on Aldebaran, for example, cannot specify both offsets for Venus across all eleven afternoons. The available result is a dated check of the scale and sign of the instrument differences. It leaves the few-arcsecond modern parallax contribution unresolved. [Parallax recovery assumptions](planetary-parallax-recovery.md) · [Offline calculation](../examples/venus_1590_campaign.py)

Allowing a separate offset after the March adjustments gives a 3.3% chance of detecting an injected 800″ horizontal parallax across all eleven afternoons under the study’s stated errors. [Eleven-afternoon recovery test](venus-parallax-recovery-1590.md)
