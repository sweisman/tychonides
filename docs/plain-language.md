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

The notes matter too. When Tycho measured the same angle three times and
got exactly the same answer, he still thought the instrument read too high.
[How did he know?](tycho-mars.md#how-tycho-judged-a-measurement)
Look for what he was trying to find out, which readings he trusted and
what he concluded. A new calculation from the same entries may answer
a different question.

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

A tabletop check uses the figure in Copernicus’s *On the Revolutions* I.11, which places the Earth at four points around the Sun. Longomontanus gives the same arrangement, with the zodiac added, in the *Astronomia Danica*. Set a lamp in the middle of a table for the Sun, with its light at the height of the globe’s center. Tilt a globe so that its axis leans 23½° from upright, and note the wall toward which its north pole leans. Move the globe around the lamp on a level **circle**. All the way round, keep the pole leaning toward that same wall. [Copernicus, I.11, in Latin](https://la.wikisource.org/wiki/De_revolutionibus_orbium_coelestium/05) · [Longomontanus’s figure, printed p. 157](https://archive.org/details/astronomiadanica00long/page/n172/mode/1up)

How the globe is moved decides whether it keeps that lean. Carried by hand and never turned relative to the room, it does. Fastened to an arm that swings about the lamp, it does not. Its pole then swings around the room once in each circuit, and the lamp keeps the same angle north or south of the globe’s equator all the way round. To hold the lean, the globe must also be turned where it sits on the arm, about an upright line through its center. The turn is made once in each circuit, in the direction opposite to the arm’s swing. Spinning the globe on its own tilted axis does not hold the lean. Copernicus states this case in I.11. If the axis simply followed the motion of the Earth’s center, he writes, no inequality of days and nights would appear. He gives the Earth a third motion, yearly like the motion of its center and opposite to it, so that the axis faces nearly the same part of the sky. [The three motions in Copernicus and in Longomontanus](equation-of-time.md#what-the-eclipses-can-and-cannot-show)

At the point where the north pole leans toward the lamp, the lamp stands 23½° north of the globe’s equator. Half a circuit later the pole leans away, and the lamp stands 23½° south. At the two points between, the lamp is on the equator. In the order of the June solstice, the September equinox, the December solstice, and the March equinox, the lamp’s declination, its angle north (+) or south (−) of the globe’s equator, is +23½°, 0°, −23½°, 0°. The distance from the lamp is the same at all four points.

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

**Could the two effects hide each other?** Suppose Mars appears lower and the gap to a higher star widens by 235″. If the air then closes the gap by 222″, only 13″ of widening remains. Now move Mars much farther away. The widening shrinks, but the air still closes the gap. The final angle can be **smaller** than the one you started with. [Try the ten sights](figures/refraction-checks.html) or [see why Tycho measured stars](refraction-checks.md).

The low Sun appears higher because of refraction and lower because of parallax. Tycho used a ten-foot armilla and a quadrant to measure its apparent lift near the summer solstice. To estimate refraction he added back the drop he expected from the Sun’s distance, about 3′ at the horizon. His solar table therefore depends on that distance. At 10° the solar and stellar tables differ by 4½′. The June observations show how he made the calculation, while the finished table draws on several years. [One pair of sights worked by hand](refraction-solstice.md) · [The printed tables](refraction-tables.md) · [The separate Mars parallax test](mars-parallax-1587.md)

Try an experiment. Hold up a finger and look at it with one eye, then the
other. Its apparent position against a distant wall changes. Move the finger
farther away and try again. Two observers photographing Mars use the same
idea. [See what the cameras would measure](tycho-mars.md#what-should-two-cameras-see-in-february-2027).
A second check asks [how the air shifts the stars themselves](refraction-parallax.md#six-mornings-with-spica).

## Why would a star shift every year?

James Bradley watched a star pass almost overhead. By March it passed farther south. By September it had come north again. **An annual displacement** describes that repeating observation. Several explanations could give a yearly rhythm.

- **Parallax** is a change of viewpoint. For Mars we can compare two places on Earth or the views at two hours of a day. The latter is diurnal parallax. For a star the proposed annual test uses different vantage points months apart. The closer the object, the larger the angle for the same baseline.
- **Annual aberration** is the name for the pattern Bradley attributed to the observer’s changing velocity and the travel time of light. In a circular orbit, position and velocity point at right angles. The predicted extremes come about a quarter of a year apart for the two effects. Aberration depends on the direction of the star and can be shared by stars at very different distances.
- **Refraction** tends to lift an object toward the point overhead. A star just north of that point shifts south, one just south shifts north. Ordinary bending becomes very small overhead. A tilted layer of air or a change in the instrument can behave differently.

Even a **daily** error deserves a test. A star crosses the meridian roughly four minutes earlier each night. A telescope that shifts as it warms through the day could show a yearly pattern when we watch the same star. Compare a second star that crosses hours later. Does the same rule still predict the sign, the date and the size of its shift?

[Try Bradley’s two stars](bradley-refraction.md) · [Check the air in 1859](annual-air.md) · [Measure the bending with one star high and low](refraction-checks.md#one-star-seen-twice)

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
- **Tycho.** Earth rests. The sky makes its daily circuit. The Sun and Moon
  circle Earth, and the other planets circle the Sun.

[Tycho concluded that Mars can come nearer than the Sun](tycho-mars.md#what-tycho-concluded-about-mars).
Both his arrangement and Copernicus’s allow this. Draw the same triangle
between Earth, Sun and Mars in each picture. An observer on Earth sees
the same angle in both. Historical tables can still disagree about when Mars
turns back or how far it is from us. The details of their circles and the
numbers used to draw them matter.

## Where to go next

- The [studies](studies.md) give each question, result, and limit.
- The [status page](status.md) shows what is done and what comes next.
- The [catalog](../resources/catalog/README.md) holds the observations
  themselves, with links from the values to their printed pages.
