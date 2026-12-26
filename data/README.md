# Data

These files are extracts. They were cut out of the full working record, which is the state of this
repository at commit [e6f6f13](https://github.com/ZachL111/lop-nur-1980-nimbus7/tree/e6f6f1331392a01bf408ce853cc292dcdcb93568).
The paper and this page call it the record. It holds

- [the rules and
  predictions](https://github.com/ZachL111/lop-nur-1980-nimbus7/blob/e6f6f1331392a01bf408ce853cc292dcdcb93568/PREDICTIONS.md),
  fixed before the data were opened,
- [the
  log](https://github.com/ZachL111/lop-nur-1980-nimbus7/blob/e6f6f1331392a01bf408ce853cc292dcdcb93568/DECISIONS.md)
  of all steps and mistakes,
- [the points of the separate
  sessions](https://github.com/ZachL111/lop-nur-1980-nimbus7/blob/e6f6f1331392a01bf408ce853cc292dcdcb93568/REVIEW.md)
  with our answers,
- [all
  programs](https://github.com/ZachL111/lop-nur-1980-nimbus7/tree/e6f6f1331392a01bf408ce853cc292dcdcb93568/code),
  among them `small_files.py`, which wrote the files here, and `small_pictures.py`, which drew the pictures in
  `figures/`,
- [the list of the original
  files](https://github.com/ZachL111/lop-nur-1980-nimbus7/blob/e6f6f1331392a01bf408ce853cc292dcdcb93568/data/manifest/downloads.tsv)
  with address, size and checksum.

The data were read on 24 December 2026. Times are Universal Time, positions degrees north and east,
heights km above sea level. Most arrays in the `.npz` files hold whole numbers, and the end of a name gives
the unit, so `kelvin64` is a temperature times 64. The lowest number that such an array can hold means that
there is no value.

`strip_on_other_days.csv` is newer than the record. We made it on 26 December 2026 from the original files,
with the decoder and the fit to the ground of the record.

## Images

| File | Rows | Contents |
|---|---:|---|
| `nimbus7_images.npz` | 84 arrays | THIR on Nimbus 7: single samples of the image of 16 October 1980, of five others of 14 to 17 October 1980 and of two of 28 October 1979 |
| `noaa6_images.npz` | 24 arrays | NOAA-6 on 16 October 1980: single samples of the original recording of 02:57, and the public record of 01:17 and 02:57 |
| `noaa6_sounder.csv` | 12 | Views of the sounder HIRS inside the search areas, and what a cloud like ours would show there |
| `nimbus7_passes.csv` | 2 | When the two passes around noon cross 65 degrees north, and the longest gap in each file |
| `cloud_places.csv` | 10 | The middle of the cloud as the image shows it, by every version of the positions |
| `artificial_clouds.csv` | 12 | What the method with two channels reads for artificial clouds of known temperature: the middle reading, and the range of two thirds of them |

The arrays of `nimbus7_images.npz` begin with the date and time of the image. `kelvin64` is the
temperature at 11.5 micrometres, `lat` and `lon` the corrected position times 10,000, `zenith` the
angle of the view from the vertical times 100, `azimuth` the direction to the satellite times 50,
`seconds` the time of each line after midnight, and `line_sample` the first line and sample in the
original. `x_km` and `y_km` are the cells of a 10 km grid, in km east and north of 41 N, 93 E on an
equal-area map, and `ground_m` is the height of the ground that the slanted view meets in each. The
image of 16 October also has the positions as they stand in the file, the temperature at
6.7 micrometres and the height of the ground at each sample.

In `noaa6_images.npz` the arrays without a prefix belong to the original recording, at 10.8 micrometres, and
to the grid, those with `public_0117` and `public_0257` to the public record of the two passes, which has
cells of 0.1 degree. `contrast100` is the contrast to the surroundings, `usual_clear_kelvin100` the usual
temperature of clear ground there in that month. The two arrays `pairs` compare both sources of the pass
of 02:57 in averages over nine cells. The sounder HIRS measured at 11.1 micrometres.

## Air

| File | Rows | Contents |
|---|---:|---|
| `era5_air.npz` | 11 arrays | ERA5 at every full hour from 01 to 07 on 27 pressure levels: wind to the east, to the north and upward, height of the levels, and the temperature above the cloud at 07 |
| `drift_by_height.csv` | 31 | Where air from above ground zero is at the time of the image, by start height. Drawn in Figure 2b |
| `search_area.csv` | 121 | Outline of the area where a natural cloud would have been at 02:57. Drawn in Figure 2a |
| `balloon_winds.csv` | 201 | Winds of weather balloons from 8 stations, 15 October 23:00 to 17 October 00:00, and ERA5 at the same places, in m/s |
| `humidity_samples.csv` | 2,050 | Highest humidity over ice, as a share of saturation, and highest cloud cover in ERA5 at 484 natural clouds and at 1,566 places on clear days |
| `humidity_at_the_cloud.csv` | 5 | The same at our cloud and along its path |

In `humidity_samples.csv` the places of the natural clouds are corrected for the slanted view, with a top at
9.5 km. In `natural_patches.csv` below, `lat` and `lon` are the places where the image shows them.

## Natural clouds

| File | Rows | Contents |
|---|---:|---|
| `natural_patches.csv` | 796 | The isolated natural cold patches of Test 3: contrast `colder_k`, area, clear part of the ring around them. Drawn in Figure 3 |
| `imagined_tests.csv` | 2,335 | Every imagined test: the predicted area, the parts of it that the image shows and that are clear, and the contrast of the strongest strictly or loosely isolated patch in it. The columns `words_` follow the rule word by word. The 10 rows of 16 October 1980 do not count |
| `imagined_tests_other_satellites.csv` | 2,073 | The same for TIROS-N, NOAA-6 and NOAA-7 |
| `places.csv` | 21 | The places of the imagined tests. Place 0 is ground zero |
| `recount.csv` | 14 | The count of the separate session, and the same with one choice changed at a time |
| `natural_clouds_one_pass_earlier.csv` | 131 | Natural clouds with an image from one orbit earlier, and how much of the area where they would have been is seen and clear in it |
| `strip_on_other_days.csv` | 137 | Every image of Test 3 that shows the surroundings of ground zero: how much colder than its sides the strip of Section 5.1 is, 20 to 40 km beyond ground zero |

## Ozone, records and searches

| File | Rows | Contents |
|---|---:|---|
| `ozone_october_1980.npz` | 6 arrays | TOMS ozone downwind on every day of October 1980 in Dobson units, 0 where there is none, and the two predicted areas |
| `records.csv` | 12 | What the records say about time, place and height |
| `air_bursts.csv` | 7 | The explosions in the air in Gupta's list |
| `timeline.csv` | 10 | When the rules of each test were on GitHub, and when its data were opened |
| `searches.csv` | 134 | The 316 searches for an earlier report |

## What the program takes as prepared

`verify.py` starts from these files and not from the originals. The programs in the record did the
following before.

- They decoded the THIR files, corrected the timing and the positions of the samples and fitted the
  pointing to a map of ground heights and lakes.
- They read both channels of the cloud together (217.2 K) and tried this method on artificial clouds.
- They worked out the predicted area of every imagined test, how much of it is seen and clear, and
  the strongest patch in it. `verify.py` repeats this only for the real test.
- They took the humidity at the natural clouds and on clear days from ERA5.
- They worked out the contrasts of the sounder views and the two areas for the ozone.

Another program in the record compares the extracts of the images, of the air and of the ozone with the
originals. All 46 comparisons agree. It does not cover the ground heights, the balloon winds and what our
programs worked out, such as the natural patches, the humidity samples and the clouds one pass earlier.

## Numbers of the paper that the program cannot check

- Sections 1, 2 and 5.4: what the literature says. The program compares only the numbers that stand in
  `records.csv` and `air_bursts.csv`.
- Section 3.1: the errors of 2 and 8 K, the limit of 229 K, our first temperature of 225 K, and the 10 km for
  the place.
- Section 4: the balloon air from 9.3 km, the seven passes, and how much of the area had been seen.
- Section 5.1: the 5 of 15 other ways, the satellite's 1.2 (0.9 to 1.5), and 58 to 71 and 18 to 46 of
  100 trials.
- Section 5.2: the 55 to 65 of another session, and what the test could miss.
- Section 5.3: the 9 hits and the one deep hit in both counts, the limit of 1.6 of the separate session, and
  what the rest of our own scene is.
- Section 8: the image of 12:37, and the image about 20 km too far west.

## Sources and terms

- **Nimbus 7 THIR**, product THIRN7L1CLDT version 001, NASA GES DISC,
  [doi:10.5067/4LBMY8AVCDPG](https://doi.org/10.5067/4LBMY8AVCDPG). Free to use, NASA asks to be cited. The
  author downloaded the files with a free Earthdata login.
- **Nimbus 7 TOMS**, version 8, NASA, [doi:10.5067/TOMS/N7/8301](https://doi.org/10.5067/TOMS/N7/8301). The
  same terms, no login.
- **ERA5**, [doi:10.24381/cds.bd0915c6](https://doi.org/10.24381/cds.bd0915c6), from the copy of the NSF
  National Center for Atmospheric Research, [doi:10.5065/BH6N-5N20](https://doi.org/10.5065/BH6N-5N20). The files
  under Air and all that was worked out with them (the imagined tests, the recount, the clouds one pass
  earlier, the sounder views and the areas for the ozone) contain modified Copernicus Climate Change Service
  information, 2026. Neither the European Commission nor ECMWF is responsible for any use that may be made of
  the Copernicus information or data it contains. The humidity over ice follows
  [Murphy and Koop](https://doi.org/10.1256/qj.04.94).
- **NOAA-6, original recording**: AVHRR Fundamental Data Record, Release 1, EUMETSAT (2023),
  [doi:10.15770/EUM_SEC_CLM_0060](https://doi.org/10.15770/EUM_SEC_CLM_0060), [CC BY
  4.0](https://creativecommons.org/licenses/by/4.0/), with a
  [guide](https://user.eumetsat.int/s3/eup-strapi-media/Py_GAC_AVHRR_FDR_Release_1_Product_Users_Guide_89d400fc49.pdf).
  We cut out the region and one channel and rounded the numbers. The author downloaded the file with a free
  login.
- **NOAA-6, TIROS-N and NOAA-7, public record**: PATMOS-x version 5.3,
  [doi:10.7289/V56W982J](https://doi.org/10.7289/V56W982J), and version 7,
  [doi:10.25921/8grd-2m57](https://doi.org/10.25921/8grd-2m57), NOAA. Free to use, NOAA asks to be cited.
- **HIRS on NOAA-6**: NOAA, [served by
  CEDA](https://catalogue.ceda.ac.uk/uuid/41d0dfd6d2064b158f244c0123c83972) under NOAA's open access terms.
- **Weather balloons**: Integrated Global Radiosonde Archive, version 2, NOAA,
  [doi:10.7289/V5X63K0Q](https://doi.org/10.7289/V5X63K0Q). Free to use.
- **Height of the ground**: [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/), averaged to a grid of
  0.04 degree. They ask for this credit: global ETOPO1 terrain data by the U.S. National Oceanic and Atmospheric
  Administration, SRTM and GMTED2010 terrain data courtesy of the U.S. Geological Survey. The lakes for the fit
  are from [Natural Earth](https://www.naturalearthdata.com), in the public domain.
- **Records**: the texts are not copied here. Each row of `records.csv` has the link to its source. The
  places in `air_bursts.csv` are from [Gupta 1995](https://doi.org/10.1080/08929889508426423), Table 2.

## Details that the paper leaves out

Statements marked (record) come from the record, and those marked (source) from the literature or the data
providers. Those marked (original files) we measured on the original files for this version. The program
recomputes the other numbers, except those of the French test and of the last session.

The explosion:

- The Los Alamos report lists 0.73 megatons and finds 1.15 from the records of one seismic station
  (source). It has the explosion 9 km from Gupta's place. As Gupta says, a British study without a fixed
  point among the air bursts got clearly different places (source). His other fixed point is the underground
  test of 3 October 1984 (source).
- The International Seismological Centre lists Gupta's place as a reference event. Its own solution has a
  magnitude of 4.4 (source) and lies at least 56 km from the 6 other air bursts in Gupta's list.
- All records except the soldier's have the time of the explosion to within half a minute. The soldier
  has it 30 minutes too early. He stood 80 km away, and about two hours later his group was sent to
  ground zero (source).
- A [study of the debris](https://doi.org/10.1029/JC087iC09p07343) says that the bomb exploded at a low
  altitude (source, abstract read).
- Aircraft met fresh debris over [Poland](https://www.osti.gov/etdeweb/servlets/purl/20047715) on the ninth
  day (source). That over [Michigan](https://doi.org/10.2172/6451623) in December 1980 was at 11.3 to
  13.1 km, that over North America in April 1981 at up to 19.2 km. We found no samples over America from below
  11.3 km.
- A [report from Livermore](https://doi.org/10.2172/6409007) has the debris in the upper troposphere and lower
  stratosphere, without numbers (source).
- Two more papers: [Momoshima and Takashima](https://doi.org/10.1007/BF02519650) on the fallout of this test,
  and [Christie](https://doi.org/10.1029/JC081i015p02583) on ozone and nuclear tests (abstracts read).
- General works on the effects of explosions suggest tops of about 13 to 20 km for 0.2 to 1 megatons
  (record). We noted this before the tests as a point against the claim, when we took our cloud to be 9 to
  10 km high.

Earlier cases:

- The [report on the French test of 1970](https://ntrs.nasa.gov/citations/19760003846) says that Nimbus 4
  passed directly over the bomb cloud about three hours after the explosion, and "We believe the semicircular
  cloud is the nuclear bomb cloud." (page 50, source). A white square in the printed picture is about 200 km
  wide. With it as the scale the arc is 110 to 150 km across, by where one draws the edge. Ours is about 150 km
  long (record), but one of its samples is 43 km wide, so the two lengths cannot be compared closely. The grey tones have no scale, so the picture does not say how cold
  that cloud was.
- Of the larger tests of those years the report says that the clouds were lost in the natural variability of
  the ozone field. Asked for the reason, Krueger said that the satellite did not pass over a cloud when they
  knew its place (pages 51 and 53, source).
- One of those who checked the Apollo 8 pictures reads a small brown patch in pictures from half an hour later
  as the cloud (source).

The image:

- The satellite flew 955 km high and crossed the equator northward at local noon (source).
- The lines of the image start up to 1.7 samples off, in a pattern that repeats every four lines. With
  our correction the scatter of the edge of the Earth's disc falls from 0.73 to 0.05 samples (record).
- The file has 92 positions per line, but only 32 of them were computed. The others lie on straight
  lines, which is wrong by up to a whole sample near the edge of the view (record).
- All corrections together move the cloud 43 km east and 8 km north. The fit to the terrain uses 4,301
  clear samples (record). Other choices in this fit move the cloud by up to 7 km.
- The separate session ranks our cloud first among 12 isolated cold patches over clear land in the orbit. Two
  longer cloud groups with a little more contrast just missed its size limit. Its first search rule missed our
  cloud, and it wrote the second after it had recognised the region (record).
- It has 225.6 K for the temperature of the top (record). The air of that day has
  this at 9.4 km.
- The natural cloud of 15 October, 06:15, that came near the later place lay 185 km from ground zero.
- When we wrote the rules, we knew of 12 strictly and 79 loosely isolated natural patches in the seven
  passes that we had (record).

Test 1:

- The expected error of the place is 22.6 km from west to east and 21.7 km from north to south. It combines
  the errors of the winds, the start and the image.
- Of all heights 17.5 km fits best, at 0.3 expected errors.
- Released at the moment of the explosion instead of five minutes later, the air from 11 km ends at
  1.48 expected errors from the cloud. After ten minutes it is 1.65, and without vertical wind 1.52.
  With our two earlier, wrong positions the wind seemed to fit better, at 0.7 and 1.2 errors (record).
- If debris filled the whole height of an average cloud of 0.6 megatons, 8.5 to 15.5 km, its middle would
  lie 20 km from ours, in air of 218 K. For 1.15 megatons, 10 to 18 km, it would be 21 km and 214 K. We
  worked this out after the tests, and it does not count.
- The separate session finds the cloud drawn out toward 103 degrees (record). Debris between 8 and
  12 km would lie along a line toward 100 degrees. But the same winds draw out cirrus.
- ERA5 contains the balloon data of that day. It differs from 93 balloon winds between 190 and 400 hPa
  by 2.1 m/s in each direction. We had assumed 2.5 m/s.
- The humidity is the highest value within 75 km between 8 and 11 km. The path of the cloud was followed
  over the last two and a half hours before the image.
- ERA5 has a cloud cover of 0.01 at our cloud and up to 0.86 at the look-alike of October 1979. But it has as
  little as at ours at 110 of the 484 natural clouds, among them that of 1 October 1980 near the same place.
- By the first version of its method the satellite pointed to air 1.3 times as moist as ERA5 (record).
- With our first position the strip was 4 K cooler than its sides (record). In ERA5 the lowest air moves
  30 km to the west-northwest.
- The far end of the strip, 20 to 40 km beyond ground zero, is no feature of the ground. In the 83 other clear
  images this place is on average 1.2 K warmer than its sides, with a scatter of 1.3 K. We call an image clear
  here if 19 of 20 samples around ground zero lie less than 8 K below the middle one. The 2 images that show
  one as strong belong to the 21 seen more than 60 degrees from the vertical, where it holds only 1 to 3
  samples, as in ours. Nearer to the cloud a part of the strip is the ground itself: the stretch 10 to 50 km
  from ground zero is 3.0 K cooler than its sides on the 16th, but 1.1 to 2.5 K cooler on the 14th and 17th
  too.

Test 2:

- The first version of the search areas was on GitHub before we opened any image of NOAA-6. After each
  correction of the cloud's position we computed them again by the same rule.
- The area holds 1,628 samples of the original recording. The place where our cloud stood later was clear
  as well: the 44 samples within 25 km of it read 284 to 289 K.
- All paths of a natural cloud were clear, also for heights from 5 to 18 km instead of 7 to 12.
- The positions in the recording lie about 9 km too far west and 2 km too far south, give or take 3 km
  (record). Moved by this much, the area still holds no cold patch.
- The session that read the recording again knew our outline and that the verdict was open. It put artificial
  clouds into the recording. It found every one of 500 square kilometres or more that was opaque and had a top
  at 260 K or colder. It could miss thin cloud that hides less than 10 to 21 of 100 parts of what is behind
  it. Real clouds are somewhat harder to find. The instrument looked at only 49 of 100 parts of the ground,
  but the gaps are too narrow for such a cloud (record).
- The nearest natural cloud covered 8,200 square kilometres, stood out by 41 K and lay 108 km outside the
  area. A larger one of 17,700 square kilometres stood out by 49 K, read 229 K and lay 205 km outside. The
  wind would have brought them no closer than 284 and 398 km to our cloud.
- In the public record 98 of 100 paths of a natural cloud are clear in one pass or the other. Its version
  5.3 shows 41 of 100 parts of the second area (record), version 7 shows 74. Our first run with version
  5.3 called the test passed, because we had overlooked the seam between two passes.
- For the pass of 02:57 the public record and the original recording agree. Their correlation is 0.98, and
  the median difference is 0.0 K.
- At the 2 places where HIRS fails the test in the first pass, the public record shows clear ground, at
  274 K or more within 25 km. It is the same fault as in the second pass.
- Of the 120 natural clouds with an earlier image 24 in 100 pass the test, with a range from 16 to 32. Of the
  16 strictly isolated ones 5 pass. Over 3.6 hours this makes 54 in 100, with a range from 14 to 80.
- The place where the wind would have carried our cloud by 12:37 lies about 520 km from ground zero. NOAA-6
  shows only the edge of a larger cloud field there (record).

Test 3:

- A cell is clear if it is less than 12 K colder than clear ground usually is there in that month, after the
  warmth of the whole pass is taken off. A scene is clear if this holds for at least four fifths of the area
  outside cold patches. PREDICTIONS.md did not say what clear means, but the program did before the files were
  opened. A test counts only if nine tenths of its area were seen.
- The program departs from the words of the rule in two points. It smooths the predicted areas by one grid
  cell, which makes them a tenth larger (record). And when it asks how clear a scene is, it leaves out the
  whole of a cold patch, also the part outside the area. Word by word there are 14 hits instead of 16.
- One file, orbit 9923 of 11 October 1980, is badly calibrated. Its middle temperature is 20 K too low
  (record), and over clear ground it reads 25 to 30 K less than the images of the days around it (original
  files). A separate session found this, we had not. Without this file there are 16 hits in 1,602 imagined
  tests.
- Of the 155 files 147 had never been opened before. We knew 2 as a whole and 6 in part when we wrote the
  rules (record). Six have a gap over the region, one of them the pass before ours (record). The other 149 are
  used. Of these 137 could be fitted to the ground heights on their own, and 12 use the middle value of all
  (record).
- The 16 hits fall on 15 days. Two of them are the same cloud in two passes, and 11 are less than 50 K
  colder than their surroundings. The deep hit of 4 October 1981 covers only 1,000 square kilometres. The
  two deep hits lie 22 km apart as the images show them.
- Three natural clouds of October 1980 lay within 100 km of the place of ours, with the slanted view of all
  corrected for a top at 9.5 km: 36 km away on the 1st, 67 km on the 7th and 29 km on the 15th. The paper rounds
  the first two, because the distances change by some kilometres with the assumed height. In October 1979
  and 1981 there was only one, 59 km away on 30 October 1981, loosely isolated and with 44 K. All four are among
  the 796 patches of Test 3. The coldest single sample of the cloud of 7 October reads 248 K (original files),
  2 K less than its coldest cell on the grid.
- Only 6 of the 109 strictly isolated natural patches reach 60 K. This would help the claim. It does not count,
  because how cold a test cloud is after two hours is not known.
- The images here give the look-alike 13,500 square kilometres and 52.2 K at 04:41, and 10,400 and 69.6 K at
  06:24. The paper prints the values of `natural_patches.csv`, which differ a little because their timing was
  fitted to the whole files and not to the extracts.
- The wind of ERA5 links the two views of the look-alike to within 21 km (record). It had other cold patches
  within 150 km, 2 at 04:41 and 10 at 06:24 (record), and ours had none. We saw this only afterward, and it
  does not count.
- The separate session finds 118 strictly isolated natural patches, and the deepest reaches 69 K. Its own
  program gives our cloud 6,700 square kilometres and 73 K (record).
- With loose isolation there are 4 hits at ground zero itself. One of them is deep, the cloud of 7 October 1980.
- Word by word our own scene has 81 of 100 clear parts.
- There are 8 hits in 558 imagined tests of 1979, 5 in 566 of 1980 and 3 in 480 of 1981. In any sky, clear or
  not, there are 17 in 2,268.
- NOAA-6 in October 1980, morning and evening, over cooler ground: 2 hits in 722 imagined tests, none of them
  deep.
- The deepest hit of the other satellites has 64 K. Blurred to the sharpness of Nimbus 7, their afternoon
  images give 6 hits in 679 imagined tests, none of them deep, with an upper limit of 2.3 in 100 (record).

Tests 4 and 5:

- TOMS scanned only to 51 degrees from the vertical (source) and did not see the cloud on the 16th. The
  predicted area for the 17th covers 638,000 square kilometres around 37.5 N, 109.7 E.
- A fireball makes about 0.8 x 10^32 molecules of nitrogen oxides per megaton
  ([Gilmore 1975](https://doi.org/10.1029/JC080i033p04553), source, abstract read). With the absorption of both
  gases from the [spectral atlas](https://doi.org/10.5194/essd-5-365-2013) of the Max Planck Institute in
  Mainz the signal is at most 0.9 Dobson units for up to 1 megaton, on average over the area, and 1.1 if the
  debris is at 12 to 18 km.
- The other 30 days of the month have 0.7 units on average, and 5 of them are at least as far from this as the
  17th. In the area for debris at 12 to 18 km the difference is 6.9 units, against 4.0 on average with a
  noise of 9.4.

The verdict and the missing sources:

- The strength of the evidence as a number, for both sets of values, is in the record, in
  `results/verdict.json` and in Table 4 of `paper/paper.pdf`.
- The predicted area of the real test, which should hold nine of ten test clouds, covers 21,600 square
  kilometres. Our cloud lies even in the inner 7,700 that should hold half of them.
- To weigh the place of the cloud by the heights that its temperature allows would help the claim. It does
  not count.
- A cloud like ours in the area of the NOAA-6 recording would have moved the verdict and the strength of the
  evidence far the other way. After the public record this was unlikely.
- If the missing sources and NOAA-6 disagree, the result that is worse for the claim counts.
- EUMETSAT gives the original recording of the first NOAA-6 pass to registered users.
- The Japanese agency has scanned the films of GMS-1 from April 1978 to March 1981 and gives the pictures out
  on request. By [one account](https://thespacereview.com/article/4412/2) the American military had no working
  weather satellite between August 1980 and December 1982. The
  [colour scanner](https://doi.org/10.5067/NIMBUS-7/CZCS/L1A/DATA/2) of Nimbus 7 did not look that far to the
  side.
- Four separate sessions repeated a part of the work: the reading of the image, the count of natural clouds, the
  humidity, and the image before the explosion.
- The last session checked the paper, this page and the program on 26 December 2026, with its own programs and
  from the original files. It found the time, the temperature and the place of the cloud again, the latter to
  within 8 km, and 16 hits in 1,583 imagined tests, two of them deep. 9 of these hits and one of the deep ones
  are also ours. No result changed, but it named eleven points to correct, and the present text has the
  corrections. The same session then checked the corrected text once more.
