# In plain terms

This page explains the words the [studies](studies.md) use, for a reader who
has looked at the night sky and has not studied astronomy. It also states the
one rule every study follows.

## The rule the studies follow

**What was observed comes first.** Tycho Brahe and his assistants pointed
instruments at the sky and wrote down what they read. Those records are the
reference in every study that has them. Every account of where a planet should
have been is measured by how far it falls from the recorded place. That holds
for the tables of Tycho’s day and for a modern ephemeris alike.

Three things follow from the rule.

- **The modern ephemeris is tested, not trusted.** It uses none of Tycho’s
  observations, so his logs can check it. Where the log prints the hour of an
  observation, the studies report how far the ephemeris lies from it.
- **Where a study has no observation, it says so.** On some dates the logs
  print a table’s prediction and no place of their own. There the ephemeris
  stands in, and the page marks those results.
- **An observation can be off too.** Instruments, clocks, and the air all add
  error. The studies keep every recorded value, name the ones that look
  doubtful, and send them back to the printed page for a check. They do not
  remove a value because a theory disagrees with it.

## Angles in the sky

Positions in the sky are angles. A full circle is 360 degrees (°). One degree
is 60 arcminutes (′), and one arcminute is 60 arcseconds (″). The full Moon is
about half a degree wide. Where the log prints its hours, a modern ephemeris
typically lies within five arcminutes of Tycho’s longitudes of Mars, a small
part of the Moon’s width.

## Two ways to give a position

The stars keep their pattern from year to year. The Sun, Moon, and planets
move across that pattern, and all of them stay near one line: the yearly path
of the Sun, called the **ecliptic**. The band around it is the zodiac.

Astronomers use two grids on the sky, as a globe uses longitude and latitude
on the Earth.

- **Longitude and latitude** are measured from the ecliptic. Longitude runs
  along it, starting where the Sun stands at the March equinox. Latitude is
  the distance north or south of it. The old books give longitude by zodiac
  sign, and each sign is 30° long. “17° Taurus” means 17° into the second
  sign, which is 47° of longitude. Planets are described this way because
  they move along the zodiac.
- **Right ascension and declination** are measured from the celestial equator,
  the circle in the sky above the Earth’s equator. Right ascension runs along
  it from the same starting point. Declination is the distance north or south
  of it. Instruments that turn about the Earth’s axis give these directly.

From Earth, use the celestial equator as the reference. The Sun’s yearly path
crosses it at the two equinoxes, reaching about 23½° north in June and 23½°
south in December. The angle at which the ecliptic crosses the celestial
equator is called the **obliquity of the ecliptic**. The two grids assign
different coordinates to the same point in the sky. Converting between them
keeps the observer, the local horizon, and the sight line fixed.

For example, a point on the ecliptic at longitude 47½° has latitude 0°. On the
other grid the same point has right ascension about 45° and declination about
17° north. At longitude 90°, the Sun’s place at the June solstice, the point
stands at right ascension 90° and declination 23½° north, the full tilt.

![The Sun’s yearly path in equatorial coordinates crosses the celestial equator at both equinoxes and reaches opposite declinations at the solstices.](figures/ecliptic-equator.png)

The chart uses Tycho’s obliquity of 23°31′30″. The horizontal line is the celestial equator. An observer’s local horizon depends on latitude and time. [Tycho’s coordinate tables and calculation](ecliptic-coordinate-tables.md)

A tabletop check uses the four positions in Longomontanus’s diagram. Carry a globe around a lamp on a **circle**, with its north pole pointing toward the same mark on the far wall. Start where the lamp shines toward the equator. At successive quarter-turns the lamp’s declination as seen from the globe is 0°, +23½°, 0°, −23½°, taking the June solstice second. The orbit has zero inclination to its own plane throughout. The angle measured on the sky is between that plane and the equator. Keeping the orbit circular also holds the distance fixed while the seasonal declination reverses. [Longomontanus’s four-position diagram, printed p. 157](https://archive.org/details/astronomiadanica00long/page/n172/mode/1up)

For a general sight line the conversion uses ecliptic longitude and latitude.

```text
sin(declination) = sin(latitude) × cos(tilt) + cos(latitude) × sin(tilt) × sin(longitude)

right ascension = atan2(sin(longitude) × cos(latitude) × cos(tilt) − sin(latitude) × sin(tilt),
                        cos(longitude) × cos(latitude))
```

Here “tilt” is the obliquity. The two-argument arctangent selects the quadrant. Count right ascension eastward from 0° to 360°. Tycho often measured on one grid and reported on the other. The catalog keeps
both the reading and the result.

## Reading, reduction, prediction

The catalog keeps three kinds of numbers apart, and so do the studies.

- A **reading** is what an instrument or a clock showed.
- A **reduction** is Tycho’s own result worked out from readings, such as the
  longitude of Mars on a given night.
- A **prediction** is a place computed in advance from a theory. The logs often
  print one beside a reduction and name where it came from.

## Tables and ephemerides

A set of **tables** lets an astronomer compute where a planet will be on any
date. The Alphonsine Tables rest on Ptolemy’s Earth-centered models. The
Prutenic Tables rest on the models of Copernicus. An **ephemeris** is the
finished list: the places of the Sun, Moon, and planets day by day. Stadius,
Leovitius, Maestlin, and Carelli published ephemerides in the sixteenth
century.

**JPL DE441** is a modern ephemeris. It follows the Sun, Moon, and planets
step by step under their pull on one another, and it is adjusted to fit modern
measurements such as radar, spacecraft tracking, and laser ranging to the
Moon. The studies ask it for the direction of a body as seen from the center
of the Earth at a given moment.

## Refraction and parallax

Two effects shift the place where an observer sees a body. Both act straight
up and down.

- **Refraction.** Air bends light, so everything looks a little higher than it
  is. The effect is about half a degree at the horizon and about 1′ halfway up
  the sky.
- **Parallax.** An observer stands on the Earth’s surface, not at its center.
  A nearby body therefore looks lower than it would from the center, and the
  nearer it is, the more it drops. The size of the drop gives the distance.
  The Moon’s parallax can reach a degree. For Mars in 1587 a modern ephemeris
  gives 13″ at the horizon, where Tycho’s log applies 302″. His readings of
  1582 and 1583, taken with no modern ephemeris, give −37″ with an
  uncertainty of 48″.
  [The parallax from the log alone](mars-parallax-1583.md#from-the-log-alone) ·
  [Where the Sun’s distance came from](distance-scale.md)

The low Sun appears higher because of refraction and lower because of parallax. Tycho used a ten-foot armilla and a quadrant to measure its apparent lift near the summer solstice. To estimate refraction he added back the drop he expected from the Sun’s distance, about 3′ at the horizon. His solar table therefore depends on that distance. At 10° the solar and stellar tables differ by 4½′. The June observations show how he made the calculation, while the finished table draws on several years. [One pair of sights worked by hand](refraction-solstice.md) · [The printed tables](refraction-tables.md) · [The separate Mars parallax test](mars-parallax-1587.md)

## The Sun’s time and even time

A sundial, or a clock set by the Sun each noon, keeps **apparent time**. The
Sun moves unevenly along a tilted path, so its days are not all the same
length. **Even time**, also called equal or mean time, runs at one steady
rate. The difference between the two is the **equation of time**. It reaches
about a quarter of an hour in November and in February. Tycho printed a table
of it, and the [equation-of-time study](equation-of-time.md) measures it from
his eclipses.

## Earth-centered and Sun-centered

The Mars studies compare three old constructions of the planet’s motion.

- **Ptolemy.** The Sun and planets circle the Earth.
- **Copernicus.** The planets circle the Sun, and the Earth is one of them.
- **Tycho.** The Sun circles the Earth, and the other planets circle the Sun.

In outline, Tycho’s arrangement and Copernicus’s place the Earth, the Sun, and
the planets at the same angles and relative distances. They differ in which
body is taken to stand still. A planet’s position seen from the Earth is therefore
the same in both, and no position in this catalog can separate them. The
differences the Mars studies find between the constructions come from their
detailed circles and constants. For that reason those studies do not rank the
systems.

## Where to go next

- The [studies](studies.md) give each question, result, and limit.
- The [status page](status.md) shows what is done and what comes next.
- The [catalog](../resources/catalog/README.md) holds the observations
  themselves, with links from the values to their printed pages.
