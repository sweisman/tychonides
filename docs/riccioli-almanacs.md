# Using Riccioli’s solar clock tables in 1504 and 1736

How would an astronomer turn a time observed by the Sun into the equal time used by the astronomical tables? Riccioli offered two ways. Table 12 requires two lookups, one for the Sun’s place in the zodiac and one for its distance along the zodiac from apogee. Table 13 combines them into a single correction for each of two years. Of its **744 printed positions, 710 agree within five seconds of time** with a reconstruction from his component tables, using the catalog’s adopted readings. The 1650 example shows why the year and the zodiac column both matter. [*Astronomia Reformata*, Precept 16](https://www.e-rara.ch/zut/content/pageview/142165) · [Tables 12 and 13, p. 8](https://www.e-rara.ch/zut/content/pageview/142205)

## How to read the almanac

Start with the Sun’s apparent time and find its zodiac sign and degree. An **A** adds the tabulated minutes and seconds. An **S** subtracts them. Four columns in each almanac change operation partway down, at a letter printed beside the entry. To recover apparent time from equal time, reverse the operation. For example, in the 1736 table at Taurus 16°, subtract 6 min 35 s from an apparent 5:20:00 after noon to obtain an equal 5:13:25. Adding those 6 min 35 s returns 5:20:00. [Printed column headings and reversal instruction](https://www.e-rara.ch/zut/content/pageview/142205)

Riccioli gives the solar apogee as Cancer 6° in 1504 and Cancer 10° in 1736. At Taurus 16° the Sun has longitude 46°. Subtracting the two apogees around the circle gives anomaly arguments of 310° and 306°. The obliquity correction at this longitude is 9 min 55¾ s to subtract in either year. The anomaly correction is 3 min 08 s to add in 1504 and 3 min 18 s to add in 1736. The reconstructed subtractions are therefore 6 min 47¾ s and 6 min 37¾ s. Table 13 prints 6 min 48 s and 6 min 35 s in the two Taurus cells. [1504 Taurus entry](../resources/catalog/search.html?q=assertion-sriccioli-astronomia-reformata-cf3a1b955eea01bb55b9) · [1736 Taurus entry](../resources/catalog/search.html?q=assertion-sriccioli-astronomia-reformata-7157bc6a7f0c1042d1a7)

## Where the tables agree

| Almanac | Printed positions | Within 5 s of Table 12 | Median absolute difference | Largest absolute difference |
| --- | ---: | ---: | ---: | ---: |
| 1504 | 372 | 356 | 1.97 s | 179.37 s, Scorpio 13° |
| 1736 | 372 | 354 | 0.37 s | 15.32 s, Cancer 21° |

![Two curves show the minutes to add to apparent time across the zodiac. A second panel shows each almanac entry minus its reconstruction, with the largest difference at Scorpio 13° in 1504.](figures/riccioli-almanacs.png)

At Scorpio 13° in 1504 the almanac says to subtract 10 min 08 s. The two components give 13 min 07.37 s to subtract. The comparison keeps both values. At Sagittarius 30° in 1736 the print gives 8 s to subtract. The edition marks a correction to 42 s, which agrees with both the component sum and the next sign at 0°. The export keeps the printed and adopted values side by side. The 372 positions per year include both appearances of each sign boundary. These are checks on the construction of the tables. Their differences measure internal agreement in seconds of time. [Printed tables](https://www.e-rara.ch/zut/content/pageview/142205) · [Every position and difference](figures/riccioli-almanacs.csv)

## The worked example for 1650

Riccioli starts at **5:20:00 apparent time** with the Sun at Taurus 16°. He directs the reader to take 146/232 of the change between 1504 and 1736. The book’s prose quotes **3 min 05 s** for 1736. On the table page that value is one column to the right, at **Gemini 16°**. The Taurus cell gives **6 min 35 s**. The original printing preserves both readings. [Worked example, p. 4](https://www.e-rara.ch/zut/content/pageview/142165) · [Table 13, p. 8](https://www.e-rara.ch/zut/content/pageview/142205)

| Reading of the example | Correction to subtract | Equal time after noon |
| --- | ---: | ---: |
| Conclusion printed in the prose | 5 min 31 s | 5:14:29 |
| Apply the stated proportion to the two values quoted in the prose | 4 min 27.66 s | 5:15:32.34 |
| Apply the same proportion to the two Taurus 16° cells | 6 min 39.82 s | 5:13:20.18 |

There are two arithmetic steps to check in the prose. Its quoted endpoints differ by 223 s. Multiplying by 146/232 gives **140.34 s**. The book gives **146 s**. Even using that 146 s, subtracting it from 6 min 48 s leaves **4 min 22 s**. The final subtraction of 5 min 31 s from the clock does give the stated 5:14:29. Riccioli’s preceding perpetual-table example uses a separately supplied anomaly of 9 signs and 8°. Its two component readings give the stated correction of 5 min 52¾ s. [The two examples in Precept 16](https://www.e-rara.ch/zut/content/pageview/142165) · [The perpetual-table calculation](equation-of-time.md#origanus-and-riccioli)

## Reproduction

Run `python examples/riccioli_almanacs.py downloads/tychonides.sqlite` to regenerate the [744 comparisons](figures/riccioli-almanacs.csv). The calculation checks the [186 component entries](../examples/equation-time-comparison-cells.csv) and reads the [62 almanac rows](../examples/riccioli-almanac-rows.csv) from the released catalog. The eight changes of operation follow the printed letters. All signs in the export describe what to add to apparent time. Fractions retain the sixtieths of a second in the component table. Add `--plot docs/figures/riccioli-almanacs.png` to reproduce the figure. [Calculation](../examples/riccioli_almanacs.py)
