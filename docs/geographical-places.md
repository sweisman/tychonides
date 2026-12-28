# Copenhagen and the 184 places in the *Astronomia Danica*

Longomontanus says the table combines Tycho’s observations, distances along journeys and corrected maps, with his own assistance. He gives Copenhagen a longitude of 36°40′ and converts differences from its meridian into hours and minutes. That conversion can be tested for **all 184 places**, including those whose present identity is uncertain. For 169 rows the tabulated time is within half a minute of time of the conversion. Fifty agree exactly. [*Astronomia Danica*, pp. 197, 199–200](https://arsastronomica.com/works/longomontanus-astronomia-danica/)

## Reading the time column

Four minutes of time correspond to one degree of longitude. At Uraniborg the table gives 36°45′, five arcminutes east of Copenhagen, and adds a third of a minute of time. At Florence and Dessau it prints Copenhagen’s own longitude and zero time. At Würzburg the longitude, 33°55′, calls for subtracting eleven minutes, while the table marks eleven minutes with **A**. Reading A as add and S as subtract gives a signed difference of 22 minutes there. Geneva gives another large difference, 20 minutes 20 seconds. The edition leaves the letter column unlabeled. The interpretation comes from the author’s explanation of eastern and western meridians and can be checked against each row. [Historical inputs](../examples/geographical-places-inputs.csv) · [All 184 calculations](figures/geographical-places.csv)

Longomontanus describes a prime meridian associated by some geographers with the Fortunate Isles. He names Copenhagen explicitly as the reference for the time column. The comparison subtracts Copenhagen’s printed longitude from each printed longitude and its modern longitude from each modern one. This gives the same observable on both sides without requiring a choice of island or a modern longitude for the old prime meridian. [*Astronomia Danica*, pp. 197–200](https://arsastronomica.com/works/longomontanus-astronomia-danica/)

On [p. 200](https://archive.org/details/astronomiadanica00long/page/n215/mode/1up) the latitude of Morsburg is 51°23′. The earlier reading was 47°23′. The revised edition suggests Merseburg in brackets. The identification remains open here, so the row enters the time check and stays outside the regional comparisons.

## Comparison by region

Of the 184 rows, 161 have named modern counterparts used in the comparison, including Copenhagen. The table below omits Copenhagen, where the relative longitude is zero by construction. A further row gives the ancient site of Babylon as a conditional identification. The other 22 names retain their entries and time tests. The historical coordinates played no part in choosing between namesakes. Town coordinates represent present settlement locations. Where the source omits the observing station or acquisition method, the difference includes that uncertainty. [Place identifications and individual gazetteer records](../examples/geographical-places-identities.csv)

| Present geographical region | Places | Median absolute difference in longitude from Copenhagen | Median absolute difference in latitude |
| --- | ---: | ---: | ---: |
| Western Europe | 103 | 29.79′ | 3.97′ |
| Southern Europe | 30 | 129.21′ | 31.68′ |
| Northern Europe | 13 | 19.44′ | 2.40′ |
| Eastern Europe | 13 | 59.44′ | 14.13′ |
| Northern Africa (Alexandria) | 1 | 388.98′ | 14.11′ |

Hólar illustrates why the two coordinates should be read separately. The label identifies the northern episcopal see of Iceland. Its printed latitude is within 0.15′ of the gazetteer position, while its displacement in longitude from Copenhagen differs by 9°46′. At Messina the edition gives a latitude of 59°12′ with a possible correction to 39°12′. Both latitude differences appear in the results, +21°00′ and +1°00′ respectively. The regional median uses the printed reading. [Hólar archaeological survey](https://www.fiskecenter.umb.edu/Pdfs/HASP/HASP_Report_2022-HH23-2.pdf) · [Regional calculations](figures/geographical-regions.csv)

The crosswalk uses GeoNames place IDs and WGS84 coordinates, distributed under CC BY 4.0. London is represented by the historic City of London. Knutstorp uses the castle at Kågeröd, and the Babylon scenario uses the UNESCO site near Hillah. Regions group the present countries containing the chosen sites. [GeoNames data and terms](https://www.geonames.org/export/) · [Knutstorp estate](https://knutstorp.se/historik/) · [Castle location](https://www.slottsguiden.info/slottdetalj.asp?id=37) · [UNESCO site coordinates](https://whc.unesco.org/en/list/278/maps/)

## Reproduce

The first command reads each cell’s place name and time indicator from its catalog context and verifies the three quantity IDs per place. The second regenerates the comparisons offline. [Calculation](../examples/geographical_places.py)

```sh
python examples/geographical_places.py --select downloads/tychonides.sqlite
python examples/geographical_places.py
```
