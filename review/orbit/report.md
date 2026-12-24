# What orbit.nc shows over the area: an independent reading

## In short

- The area was scanned in one pass on **16 October 1980, 02:57:22 to 02:57:56 UTC**. No line is missing, repeated, out of order or flagged within 300 km.
- **I see no cloud in the area.** The coldest original sample is 275.5 K. No sample is 10 K or more colder than its surroundings. The deepest is 9.0 K, in one single sample.
- The positions in the file are wrong by about one sample: true position = file position + **9 km east and 2 km north, each ±3 km**. This does not change the result.
- An artificial cloud of 500 km² or more was found at every place I tried if it was opaque with a top of 260 K or colder, or half transparent with a top of 240 K or colder.
- What could still hide: very thin cloud (less than about 10 to 20 % opaque at 10.8 µm, depending on its temperature), clouds smaller than about 100 km², and low warm cloud patches up to a few hundred km².
- I see no cloud within 100 km of the outline either. The nearest one is 102 km away, to the north-north-east.

## What my start-up text told me

I was asked to state this exactly. The text loaded before the task contained:

- an index line from a memory file: "Lop Nur 1980 / Nimbus 7: private repo, all tests run, verdict undetermined, waits for the EUMETSAT file and the author's yes to publish";
- a working directory named "lop-nur-1980-nimbus7";
- two earlier messages of the user to the coordinating session: a pasted list of NOAA-06 passes of 15 to 17 October 1980 with file sizes and the question "Which do you want?", and the word "downloaded".

I opened none of the places named there and used only the task folder. From the place and the date I could guess the subject (I remember a Chinese nuclear test at Lop Nur on that day; this is from memory and not checked). I set no threshold with that in mind.

## 1. Time

| | file positions as they are | positions corrected (section 3) |
|---|---|---|
| first line | 02:57:22.2 UTC (file line 3846, counted from 0) | 02:57:23.2 (3848) |
| last line | 02:57:55.7 UTC (3913) | 02:57:56.7 (3915) |

- One pass covers the whole area. No other part of the file touches it.
- Lines within 300 km: 3756 to 4004, 02:56:37.2 to 02:58:41.2. The line numbers go up by exactly 1, the time by exactly 0.5 s, all quality flags are 0, no two neighbouring lines are identical at 10.8 µm, and no sample is missing in any channel.
- One small oddity: the stored positions make a 1.5 km step between lines 3935 and 3936, 64 km from the outline. It is harmless.
- The only gaps in the file are far away: 2 lines at 03:16:44 and 8 lines at 03:36:33. Five lines are flagged "insufficient data for calibration" (16 and 8548 to 8551), also far away.
- Independent check: I propagated the orbital elements stored in the file header with my own code. The satellite was where the file says to within about 1 second.

## 2. Coverage

- **100 %** of the area has valid 10.8 µm samples: 1,628 samples, all valid. No point is farther than 6.9 km from a sample centre.
- The area lies near the right-hand edge of the swath. View angle from the vertical at the ground: 48.3° to 59.9°, median 54.6°. Sun: 62° to 65° from the vertical (morning).
- Step along the scan: 8.2 to 13.7 km, median 10.6 km. Step between lines: 3.3 km.
- One sample sees about 9.4 km along the scan by 1.8 km along the track in the middle of the area (7.4 x 1.6 km to 12.0 x 2.0 km). This uses the general AVHRR/GAC design (four of five spots averaged, one line of three kept), which the file does not spell out.
- So only about half of the ground was really looked at, with unseen strips about 1.5 km wide between the lines.
- **Something of 500 km² cannot slip through.** A compact 500 km² disc always contains at least 7 sample centres (typically 14). Even a strip of 101 x 6 km covered at least a quarter of 12 or more samples at every place I tried. Only things a few km across can fall between the lines.

## 3. Position

True position = file position + shift.

| method | east (km) | north (km) |
|---|---|---|
| 10.8 µm against ground height, Kuruktag and Tian Shan foothills | 9.2 ± 0.7 | 3.4 ± 0.7 |
| same, Bogda Shan | 8.8 ± 0.9 | 2.9 ± 0.8 |
| same, Altun east | 8.8 ± 0.8 | 3.1 ± 0.6 |
| same, Altun west | 6.4 ± 0.4 | 5.1 ± 0.5 |
| same, Tian Shan north-west | 7.2 ± 0.3 | 5.5 ± 0.3 |
| 26 lakes, one pointing model, west / middle / east of the area | 8.0 / 9.3 / 11.6 | 1.7 / 0.6 / -1.0 |

- **Best value: 9 km east, 2 km north, error about ±3 km each.** The small errors in the table are statistical only; the spread between the methods is the honest error.
- The lakes near the area (Bosten, Ayakkum, Khar-Us and others) sit visibly wrong with the file positions and fit well after the shift (`fig_lake_*.png`). Bosten, the nearest, constrains the shift least.
- The orbital elements agree independently: at the point below the satellite they put it 6.0 km back along the track (0.9 s) and 3.3 km farther east than the file. The lakes give 7.3 km and 3.1 km for the same two numbers.
- High ground appears displaced away from the satellite. I included this in the fits. With it, high and low lakes agree better (scatter 2.3 km instead of 2.9 km).
- **No shift within this error changes the answer to question 4.** For all shifts from 20 km west to 30 km east and 20 km south to 20 km north, the coldest sample in the outline stays between 275.5 and 277.0 K. No sample within 45 km of the outline is 10 K colder than its surroundings. This also covers a high cloud, which would appear up to about 17 km too far east-south-east.

## 4. Content

**Area:** clear ground. **Surroundings out to 300 km** (share of ground): 94.7 % clear, 4.0 % cloud less than 30 K colder than clear ground (thin, broken or lower), 0.9 % thick or high cloud 30 K or more colder, 0.4 % cold high ground or snow. All of the first 100 km is clear. The clouds are in two places: north-east over the eastern Tian Shan (from 102 km) and south-east over the Qaidam side (from 164 km, mostly thick from 225 km). "Clear" means no cloud found with these rules; a very thin veil would count as clear.

10.8 µm temperatures from every original sample:

| | samples | coldest | 1 % | 5 % | median | warmest |
|---|---|---|---|---|---|---|
| file positions | 1,628 | 275.5 K | 279.5 K | 281.1 K | 285.2 K | 291.2 K |
| corrected positions | 1,641 | 275.5 K | 279.0 K | 281.0 K | 285.0 K | 290.6 K |

The coldest sample is a dark (12 % reflectance) mountain at about 2,400 m, 41.46°N 87.74°E. For its height it is normal (0.8 K below its surroundings).

**Definition of surroundings:** the median of the height-corrected 10.8 µm temperature of all original samples 20 to 60 km away. Height correction: 6.3 K per km, fitted to this scene, with the ground height averaged over each sample.

**Places colder than their surroundings by**

| 10 K | 15 K | 20 K | 30 K |
|---|---|---|---|
| none | none | none | none |

This holds for other rings (10–30, 15–50, 40–100, 60–150 km), for 5 to 7 K per km and for seven different shifts. Only if I compare with the warmest tenth of the surroundings do two single samples just touch 10.0 K.

The weak ones I did find:

| place | size | deepest | what it looks like |
|---|---|---|---|
| 41.04°N 89.06°E | 34 km² (1 sample) | -9.0 K | bright (37 %), floor of a small closed basin |
| strip around 41.86°N 89.19°E | 384 km² (12 samples) | -8.4 K | follows a closed valley floor at about 710 m |
| 41.13°N 88.98°E | 65 km² (2) | -5.2 K | bright, same small basin |
| 41.09°N 88.71°E | 36 km² (1) | -5.0 K | bright |
| 41.02°N 90.93°E | 83 km² (2) | -4.6 K | flat lake floor at 790 m |
| band around 40.35°N 90.0°E | about 30 x 80 km | -2 to -3 K | bright western edge of the dry lake floor |

I read these as **ground, most likely damp salt or lake beds**. The samples 4 K or more colder lie on the lowest ground (median 10 m above the lowest point within 10 km, against 118 m for all samples), and their brightness and 3.7 µm signal stay within the range of other bright ground in the area. For the valley strip and the lake floor this is well supported, because their shape follows the ground. For the single samples it is weaker: a small cloud covering 40 % of the coldest one, with a top near 263 K, would give the same three numbers.

I also looked for cloud shadows beside these spots and found none, but **this test proves nothing here**: the real clouds of this pass show no reliable shadow either, because they are too wide (`33_verify_claims.py`; the control in `29_shadow.py` looked better only because its reference contained cloud).

## 5. Hidden cloud

**Other channels.** Nothing in the area looks like cloud.

| | area, maximum | cold clouds of this pass (middle 80 %) |
|---|---|---|
| 0.63 µm reflectance | 38.6 % (bright sand in the south-west) | 50 to 82 % |
| 3.7 minus 10.8 µm | 23.0 K | 34 to 51 K |

Compared with the 15 most similar clear samples outside (height, sun, brightness, colour), the area is 0.8 K colder at 10.8 µm (scatter 1.6 K). Against that ground, no sample is both 4 K colder and 4 K higher in the 3.7 minus 10.8 µm difference. Over the bright sand in the south-west, reflectance and 3.7 µm help little, because weak clouds look similar there; 10.8 µm has to do the work.

**Artificial clouds.** I mixed them into the real samples and ran the same search. "Found" means at least one sample 10 K or more colder than its surroundings, which never happens in the real area. The values are the share of places where the cloud was found (800 places for 200 to 1,000 km², 200 places above).

| size | opaque 220 / 240 / 260 K | half transparent 220 / 240 / 260 K | 30 % opaque 220 / 240 / 260 K |
|---|---|---|---|
| 200 km² | 100 / 100 / 99.8 % | 99.9 / 99.8 / 81 % | 95 / 77 / 4 % |
| 500 km² | 100 / 100 / 100 % | 100 / 100 / 98 % | 99.9 / 99 / 10 % |
| 1,000 km² | 100 / 100 / 100 % | 100 / 100 / 99.4 % | 100 / 100 / 17 % |
| 3,000 km² | 100 / 100 / 100 % | 100 / 100 / 100 % | 100 / 100 / 42 % (60 places) |
| 6,500 km² | 100 / 100 / 100 % | 100 / 100 / 100 % | not run |

- An opaque 1,000 km² cloud would show as a hole 67, 46 or 27 K deep (tops of 220, 240, 260 K). The real maximum is 9 K. `picture_artificial_clouds.png` shows how obvious this is.
- **Certain from:** 500 km² if opaque (260 K or colder) or half transparent (240 K or colder); 3,000 km² if half transparent with a 260 K top.
- **Thinner:** averaged over 1,000 km² or more, a cloud would be colder than any place in the real area from about 10 % opacity along the line of sight for a 220 K top, 13 % for 240 K and 21 % for 260 K.
- **Low warm cloud (280 K top)** has to be found by brightness: always from 200 km² if it reflects 55 %, but only from 1,000 km² if it reflects 45 %.

**So yes, a cloud could be there without showing**, but only if it is very thin (under about 10 to 20 % opaque, depending on its temperature), small (below about 100 km²; single clouds of a few km can fall between the lines), or low, warm and patchy. A faint veil of about 5 % over the whole area cannot be excluded either: it would cool the area by about 2 K, and the area already differs from the clear regions around it by -2.6 to +0.8 K.

## 6. Nearest cold clouds

At least 30 K colder than their surroundings and at least 500 km². Distance and direction are from the outline to the nearest sample. All five lie in one cloud deck to the south-east.

| | distance, direction | centre | size | coldest |
|---|---|---|---|---|
| 1 | 225 km, south-east (134°) | 38.84°N 93.26°E | 1,000 km² | 235.9 K |
| 2 | 230 km, south-east (140°) | 38.43°N 93.36°E | 2,800 km², cut by the swath edge | 228.6 K |
| 3 | 247 km, south-east (127°) | 39.02°N 93.93°E | 1,300 km², cut by the swath edge | 230.3 K |
| 4 | 281 km, south-south-east (151°) | 37.82°N 92.57°E | 790 km² * | 239.3 K |
| 5 | 283 km, south-east (136°) | 38.14°N 93.17°E | 650 km² * | 232.7 K |

\* Numbers 4 and 5 depend on the definition. They reach 500 km² against clear ground fitted to the whole scene. Against cloud-free samples 20 to 100 km away they come out smaller (241 and 455 km²). With that stricter rule, 4 and 5 are at 673 km (286°, 43.29°N 79.43°E, 1,200 km², 223.3 K) and 709 km (281°, 42.46°N 78.76°E, 920 km², 222.8 K). Numbers 1 to 3 appear in every variant I tried; only their sizes vary.

**Closer but too small:** 151 km north-north-east (31°), at 43.12°N 91.60°E, 194 km², coldest 247.0 K, 37 K below its surroundings. Two more pieces lie next to it (470 km² together). At 25 K instead of 30 K it is one group of 980 km².

The positions are as seen. High clouds appear displaced away from the satellite; the real south-eastern clouds are probably about 20 km farther west-north-west, so somewhat closer to the area. On the eastern side the swath ends 291 km from the outline, so nothing beyond can be seen.

## 7. What I could not check, and what could be wrong

- **One moment only.** The file has a single view of 34 seconds. It says nothing about the time before or after, and I cannot test whether the weak cold spots stay in place, as ground would.
- **No second thermal channel.** NOAA-6 has no 12 µm channel, so the usual test for thin high cloud is not possible.
- **Salt or damp ground is an inference** from the height field and the brightness. The ground file has no map of salt pans.
- **Time or position:** a clock error of 1 s and a position error of 6 to 7 km along the track look the same. The scan time could be off by about a second.
- **The lake mask looks modern.** Some lakes, mainly in Tibet, have probably changed since 1980. This can move single lakes by a few km, not the whole result.
- **Absolute temperature** could not be checked, only judged plausible (lakes at 284 to 285 K). Question 4 uses differences, so an offset would not matter.
- **The footprint size** is the nominal design value, not something the file states.
- **The artificial clouds** have sharp edges and one temperature. Real clouds with ragged, thin edges are somewhat harder to find at the same size.
- **Small cold spots:** with one view and no usable shadow test, ground and a cloud of a few km cannot be told apart in a single sample.
- **Thresholds:** the 10 K rule comes from the question. The limits for thin cloud were set from this same scene.

## Files

All in `orbit_check/work/`:

- `picture_area.png`: the area with its outline, every original sample drawn as its own cell (10.8 µm, 0.63 µm, 3.7 minus 10.8 µm, height-corrected difference)
- `picture_artificial_clouds.png`: the real samples next to the same samples with seven artificial clouds
- `fig_surroundings.png` (300 km around), `fig_wide.png` (to 800 km), `fig_lake_*.png` (position check), other `fig_*.png` (close-ups)
- `result.json`: the main numbers
- `00_dump.py` to `33_verify_claims.py`: the scripts in the order I ran them; `common.py` holds the shared functions
