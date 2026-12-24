> This is the report of a separate Claude session (Claude Opus 5.6). It was given the raw file, NASA's description of the format and a neutral task: decode the file, find isolated cold patches over land, check the geometry, and work out height and place of the strongest ones. It was not given our numbers, code, pictures or conclusions. The text is unchanged, except that section 7 was shortened. Our answers are in [REVIEW.md](../../REVIEW.md).

# Nimbus 7 THIR, orbit 9992, 16 October 1980: independent decode and description

Input file: `Nimbus7-THIRCLDT_1980m1016t053044_o09992_DR6306.TAP`, 4536452 bytes, SHA-256 `f9337a68cad759b888812e70bf2fe96f58551ebc5bf551824983e20dbb301d45`, not modified.

Numbering used everywhere: scans 1 to 4860 in file order, 11.5 µm samples 1 to 368, 6.7 µm samples 1 to 184. Sample 1 is on the east side on the daytime half of the orbit. Times are UTC. Errors are one standard deviation unless stated.

## In brief

- **Decode.** The file is complete apart from one gap of 141 scans: 4860 scans with 368 samples at 11.5 µm and 184 at 6.7 µm. The calibration agrees with the Users' Guide within 0.28 K.
- **Search.** Twelve isolated cold patches pass in 23.3 million km² of clear land. The strongest is at 06:34:15 UTC, scan 3049 / sample 23, 40.05° N, 91.50° E in the file: 229.5 K in a scene of 297.6 K. It passes only the second version of my rule, written after I had recognised the region (section 0).
- **Positions in the file** are wrong by 10 km in the median, measured in the second half of the orbit, where there is land to compare with. Near patch 1 they must move 27 km east and 10 km north.
- **Patch 1** is a high cloud with its top at about 10.5 km (8.5 to 11.8 km, depending on the atmosphere). For a top at 10 km its coldest point lies at 40.15° N, 91.52° E and its centre at 40.23° N, 91.29° E, good to about 10 km.
- **Patch 2** is a deep storm cloud over the central United States at night, **patch 3** one of many low or middle-level clouds over the mountains west of the Indus.
- The file alone does not say what made any of these clouds.

## 0. What I knew beforehand (please read first)

I was **not blind to the question**. Before I opened the data, text copied into my launch context named it: whether a cold cloud in the Nimbus 7 image of 16 October 1980 is the cloud from that morning's Chinese nuclear test. I also know from general knowledge that the Lop Nor test site is near 41.5° N, 88.5° E. I had not seen anyone else's numbers, code or images.

- I wrote and froze the first search rule (v1) before I had seen any image or list of patches.
- I recognised the region when v1's list of **rejected** candidates showed one at 40.2° N, 90.5° E (scan 3051, sample 26).
- I wrote the second rule (v2), which lets that candidate in, **after** that. It changes only how the edges of the swath are handled; no limit for contrast, isolation, uniformity or size moved. Under v1 the top patch would have been patch 2. Please treat the first place of patch 1 as "found by a rule that was extended after the region had been recognised".
- No number below uses the place or the time of the test. I did not search for the event, and I draw no conclusion about what made any cloud.

## 1. Structure and decode

**Container.** SIMH .TAP: 488 records of 9288 bytes. The length word before and after each record agrees in all of them, and one tape mark ends the file. Numbers are IBM big-endian. There is one header, 486 data records and one dummy trailer; the record numbers run from 1 to 488 without a break.

**Layout.** Each data record holds 10 scans. Each scan has 92 blocks of 10 bytes with latitude, longitude, then samples of 11.5, 6.7, 11.5, 11.5, 6.7 and 11.5 µm. That makes **4860 scans of 368 samples at 11.5 µm and 184 at 6.7 µm**. Latitude is raw/128 − 90, longitude raw/128. Blocks 1, 2 and 92 never carry a position.

**Timing.** One scan every 1.25 s. The time field counts quarter seconds from the start time in the header. The README's table says milliseconds, a comment in its FORTRAN listing says quarter seconds, and only that fits. First scan 05:30:45.0, last 07:14:55.0. There is one gap: 141 scans are missing between 06:58:52.5 and 07:01:50.0, after scan 4231.

**Calibration.** The header has a table of 256 temperatures for each channel, and the count is the index. One count is worth 0.50 K at 290 K and 1.00 K at 230 K (11.5 µm), and 0.75 K at 230 K (6.7 µm).

**Checks that the decode is right**

| Check | Result |
|---|---|
| Calibration tables against Table 9-3 of the Users' Guide | median difference −0.06 K, largest 0.28 K (11.5 µm); −0.07 K and 0.15 K (6.7 µm) |
| Same tables against the Planck function and the published filter curves | median 0.11 K, largest 0.16 K; 0.00 K and 0.01 K. A table shifted by one count would miss by 0.55 and 0.32 K |
| Equator crossing worked out from the positions, against the header | 06:22:56.59 at 82.05° E, against 06:22:57.37 at 82.0° E |
| Space beside the Earth | 1 count before the Earth in both channels (median). Just after the Earth the 11.5 µm channel still reads 12 counts: it settles slowly, see 3a |
| Width of the Earth between its two limbs | 121.0°, which means a height of about 950 km. The positions give 950 to 989 km, the guide says 955 km |
| Warmest open sea (99th percentile within 40° of nadir) | night: 296 K at 10–20° N, 274 K at 60–70° S; day: 276 K at 70–80° N. Sensible for October |
| Coastlines | they fit along the whole orbit by eye (figure 1), and 32 shoreline and 83 terrain windows match clearly (3b) |
| Housekeeping | housing 17.0 to 17.6 °C and detectors 18.2 °C, steady. Records 414 to 422 (scans 4121 to 4210) hold filler |

Inside the Earth's disc the values run from 187.5 to 323.3 K at 11.5 µm and from 193.8 to 260.3 K at 6.7 µm. Apart from the gap no line is missing.

![Figure 1: the whole orbit, and the timing pattern](fig1_decode_timing.png)

## 2. Isolated cold patches over land

**Rule** (full text in `algorithm_v1.md` and `algorithm_v2.md`). The surroundings are the land samples 25 to 150 km from the patch, and Tenv is their median. The patch is the connected group of samples more than 13 K colder than Tenv that contains the coldest one. It counts if
- its coldest sample is at least 30 K colder than Tenv,
- it has at least 3 different samples on at least 2 scans and is at most 150 km long,
- at most 10 % of the surroundings are that cold too, and their spread (half the range from 16 to 84 %) is at most 7.5 K,
- Tenv is at least 240 K, and patch and surroundings are mostly land. Patches are ranked by contrast.

**Runs.** v1 ran once and accepted 10 of 137 candidates. It stopped at a view of 70° from the vertical and asked for 300 surrounding samples. That silently cut off the edges of the swath, where one sample covers 4 to 7 times more ground: 11 candidates were lost for that reason alone. v2 goes to 75° and asks for the same ground area (13 500 km²) and at least 40 samples instead. Nothing else changed. v2 ran once and accepted 12 of 145. Without patches 1 and 10 it is the same list as v1's.

**Clear land searched: 23.3 million km²** (v1: 18.4), out of 51.8 million km² of land in view. Of this, 12.5 million km² had surroundings of 270 K or warmer and 6.5 million km² of 285 K or warmer.

**The fifteen highest ranked patches.** Positions are those stored in the file, without any correction. "Samples" counts those more than 13 K colder than the surroundings; the number in brackets leaves out copied samples (see 3a). "Long" is the largest distance between two samples of the patch, "diam." the diameter of a circle of the same area. "View" is the angle from the vertical at the ground. In the 6.7 µm column the number in brackets is the median at the same sample number 8 to 25 scans before and after, so at the same viewing angle.

| # | UTC | scan / sample | lat | lon | coldest K | surroundings K | contrast K | samples | long / diam. km | view ° | 6.7 µm K | ground m |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 06:34:15.02 | 3049 / 23 | 40.05 | 91.50 | 229.5 | 297.6 ± 4.8 | **68.1** | 23 (23) | 122 / 88 | 70.2 | 229.6 (233.2) | 863 |
| 2 | 07:04:07.51 | 4342 / 277 | 35.78 | -94.76 | 224.2 | 282.5 ± 5.5 | **58.3** | 27 (26) | 63 / 49 | 36.5 | 241.5 (249.1) | 311 |
| 3 | 06:32:12.52 | 2951 / 256 | 30.87 | 69.50 | 263.0 | 305.4 ± 5.7 | **42.4** | 8 (7) | 29 / 25 | 28.0 | 249.6 (251.4) | 1821 |
| 4 | 06:31:05.01 | 2897 / 235 | 27.35 | 72.13 | 280.3 | 317.7 ± 4.3 | **37.4** | 12 (12) | 37 / 28 | 19.6 | 246.5 (250.5) | 226 |
| 5 | 06:32:12.52 | 2951 / 250 | 30.96 | 69.93 | 271.1 | 306.3 ± 4.4 | **35.1** | 11 (10) | 27 / 27 | 25.5 | 249.6 (251.6) | 1340 |
| 6 | 07:05:01.26 | 4385 / 57 | 35.18 | -112.74 | 235.3 | 270.2 ± 7.0 | **35.0** | 18 (18) | 68 / 52 | 52.2 | 234.5 (238.5) | 1716 |
| 7 | 07:05:22.52 | 4402 / 35 | 34.22 | -117.32 | 240.6 | 275.2 ± 3.5 | **34.6** | 9 (9) | 61 / 44 | 63.1 | 240.5 (239.1) | 864 |
| 8 | 06:36:50.02 | 3173 / 130 | 47.94 | 72.68 | 259.7 | 293.2 ± 3.8 | **33.6** | 19 (18) | 49 / 35 | 21.6 | 244.6 (244.6) | 893 |
| 9 | 06:28:40.02 | 2781 / 177 | 19.65 | 77.73 | 275.8 | 309.1 ± 6.8 | **33.3** | 22 (21) | 65 / 36 | 3.1 | 244.6 (252.8) | 410 |
| 10 | 06:28:17.52 | 2763 / 18 | 20.24 | 95.75 | 248.8 | 280.9 ± 5.0 | **32.1** | 9 (9) | 141 / 66 | 73.7 | 243.1 (242.0) | 384 |
| 11 | 06:32:53.77 | 2984 / 322 | 31.51 | 61.59 | 272.9 | 304.0 ± 3.2 | **31.1** | 17 (16) | 57 / 56 | 56.4 | 245.0 (245.3) | 480 |
| 12 | 06:31:07.51 | 2899 / 323 | 25.72 | 63.86 | 278.7 | 309.3 ± 4.0 | **30.7** | 8 (8) | 54 / 38 | 56.9 | 248.7 (248.7) | 483 |
| 13* | 07:04:28.77 | 4359 / 85 | 36.75 | -108.90 | 225.2 | 263.0 ± 7.6 | **37.7** | 50 (48) | 129 / 69 | 39.9 | 231.1 (237.0) | 1630 |
| 14* | 06:32:26.27 | 2962 / 268 | 31.45 | 68.34 | 271.7 | 303.1 ± 6.7 | **31.4** | 5 (5) | 15 / 20 | 32.8 | 250.0 (250.0) | 2093 |
| 15* | 06:28:43.77 | 2784 / 18 | 21.70 | 95.53 | 248.8 | 282.5 ± 4.6 | **33.7** | 22 (21) | 159 / 102 | 73.7 | 240.5 (245.3) | 122 |

\* Near misses. Only 12 patches passed, so a rule written before v2 ran fills the list to fifteen with the candidates that miss a single limit by the least: 13 misses uniformity (7.6 K), 14 isolation (10.2 %), 15 size (159 km).

What to know about this ranking:

- **It depends on the size limit.** Two longer cloud groups over land have more contrast than patch 1 and miss only the limit of 150 km: scan 23 / sample 304 (2.9° S, 77.6° W; 72.9 K, 172 km) and scan 4599 / sample 309 (17.1° N, 97.8° W; 72.7 K, 166 km). With a limit of 175 km they would be first and second, and patch 1 third.
- Scan 2973 / sample 245, near patch 3, has 63.4 K contrast and misses only isolation (12 % instead of 10 %). Its scan is one of the displaced ones (3b).
- All fifteen are clouds. The height of the ground explains at most about 5 K of any contrast (at 6.5 K per km).
- One count is about 1 K for the coldest samples, so each contrast is good to about 1.5 K, apart from the spread of the surroundings.

## 3. Geometry

### (a) Scan-to-scan jitter

**Yes.** The start of the Earth moves in a sawtooth that repeats every 4 scans. Over any four scans in a row it covers 1.59 samples from lowest to highest (median; 10 to 90 %: 0.97 to 1.96), which is 0.54° or 9 km at nadir. The other limb (1.56) and the 6.7 µm channel (1.64) show the same.

Example, the scans of patch 1 (sample number at which the Earth starts, half height):

| scan | 3047 | 3048 | 3049 | 3050 | 3051 | 3052 | 3053 | 3054 |
|---|---|---|---|---|---|---|---|---|
| as stored | 8.13 | 6.44 | 7.46 | 7.76 | 8.19 | 6.52 | 7.56 | 7.83 |
| after the timing rule below | 6.32 | 6.29 | 6.31 | 6.28 | 6.38 | 6.37 | 6.42 | 6.35 |

The cause is timing. One turn of the mirror is 1062.5 places of the file, but a scan can only begin at every second place. So the start slips by half a sample per scan and jumps back after the fourth. Two more things add to it:

- Within each telemetry frame of 40 ms the 11.5 µm channel is sampled every 1.2 ms and the 6.7 µm channel every 2.4 ms, and the clock starts again with the next frame. Only 33 samples of 11.5 µm fit into a frame, but the file has 34 places. **Every 34th place holds a copy of its neighbour** (true on all 4860 scans).
- I measured the true places of the samples inside the frame by matching neighbouring scans, without assuming a pattern. They run ahead of the plain numbering by 0.66 (11.5 µm) and 0.64 samples (6.7 µm) across the frame. The clock rule predicts 0.64 for both.

With this rule the scatter of the Earth's start falls from 0.78 to **0.09 samples** (0.03°, 0.5 km at nadir). The limbs were not used to find the rule, and yet they are steadiest at a rise of 0.63 and 0.64.

The rule also holds over long stretches. At 13 places along the orbit the start moves by one whole sample for good (near patch 3 at scan 2953, near patch 1 at scan 3092). With the rule the limbs run on smoothly there (jumps of 0.08 and −0.03 samples); at the stored numbers they jump by 0.93 and 1.02. The positions in the file ignore these steps too.

A side effect: after the step from space onto the Earth the 11.5 µm channel reads up to 10 % too little radiance and needs about 15 samples to settle. At patch 1 the rest of this is at most 2 %, or 1 to 2 K. Small cold features inside the scene are not distorted (56 of them: overshoot 0.00 ± 0.01 of their depth).

### (b) Accuracy of the positions in the file

Method: pieces of the 11.5 µm image were shifted against a prediction made from shorelines, terrain height (following each line of sight down to the ground) and sunlit slopes. 83 terrain and 32 shoreline windows gave a clear match.

**Whole orbit.** I tried windows along the whole orbit except scans 1701 to 2500, which are open ocean. But 114 of the 115 matches lie in scans 2809 to 4576, and 50 of them in scans 2851 to 3250, the region of patches 1 and 3. The first half of the orbit is night, mostly over ocean and ice, with almost nothing to match.

For that second half the true place lies 5.4 km (scatter 3.6) further along the flight direction than the file says, and 0.26° (scatter 0.21°) towards smaller sample numbers. The error is 10 km in the median and below 19 km in 90 % of the windows. The part along the scan grows with the viewing angle: 0.26° is about 4 km at nadir but about 29 km at patch 1.

The causes:

- **Sample timing.** The file ignores the pattern of (a). With the timing rule the median error along the scan drops to 0.01° (scatter 0.17°), and the image fits the ground better in 81 of 83 terrain windows.
- **Pointing.** What is left after that is a roll error that changes slowly along the orbit: about −0.6° in scans 271 to 1620 (night, from the Earth's limbs), +0.13° in scans 2851 to 2960 and −0.46° in scans 4421 to 4540. Negative means that the true place lies towards smaller sample numbers. The pitch error is 0.14 to 0.39° and the yaw error about 0.19°. In 12 stretches where both can be measured, limbs and ground give the same roll within 0.06°.
- **First half of the orbit.** Only the limbs speak there. Timing and roll partly cancel, and the file ends up −0.3° off along the scan (most scans −0.5 to −0.1°), which is 5 km at nadir, much like the −0.2° the limbs give for the second half. The error along the track is not known for the first half.
- **Displaced scans.** 9 single scans, one every 640 s, have positions that are wrong by 15 to 83 km: 413, 925, 1437, 1949, 2461, 2973, 3485, 3997, 4368. In scans 4126 to 4214 the attitude used for the positions is frozen, and they are off as well.

**Within 1000 km of the three highest ranked patches** (many small windows, fitted together with one shared pointing error):

| Patch | windows | how far the position in the file must move, at the patch | how sure |
|---|---|---|---|
| 1 | 98 | **27 ± 5 km east, 10 ± 2 km north** on average; 30 km east and 10 km north for the coldest sample itself, whose stored angle is 1.0 samples off | clear match, see below |
| 2 | 338 | **not measurable** from the ground (night, flat land, much cloud). From the limb and from good stretches before and after: 13 km west, 3 km south | about 5 km, indirect |
| 3 | 393 | **5.7 ± 0.3 km east, 2.6 ± 0.5 km north** on average; 10 km east and 3 km north for the coldest sample itself, whose stored angle is 1.7 samples off | very clear match |

For patch 1 the result rests mostly on landmarks more than 500 km away: the 20 small windows inside that radius are not enough on their own, while the 42 windows inside 700 km already give the same answer (32 ± 6 km east, 10 ± 2 km north). Two independent checks close to the patch agree with it. Two larger windows centred 318 and 445 km away, the first of them on the patch's own scans, move the final position by only 3 km. And the limbs on the patch's own scans give a roll of 0.07 ± 0.06°, against 0.05° from the ground.

### (c) Sample numbers of the two channels

**K(11.5 µm) = 2 × J(6.7 µm) − 3.15 ± 0.02**, both counted from 1, from 567 blocks along the orbit. Single scans scatter by 0.16 sample, because the copies sit in different places. The packing of the file would suggest 2J − 0.5. So the 6.7 µm channel looks about 2.7 samples (0.9°, 15 km at nadir) further back along the scan than its place in the file says.

- **Along the orbit** it does not change: 0.04 ± 0.03 samples per 1000 scans.
- **Across the scan** the slope comes out as 2.0019 ± 0.0006 if left free, which adds up to 0.3 sample from edge to edge. I would not call that an instrument effect. The 6.7 µm channel gives more weight to cloud 1 to 2 km higher up, and seen from the side this alone shifts features outwards by about that much.
- **Independent check:** in true angles, matching the images gives an offset of −2.15 samples and the Earth's leading limb −2.16 ± 0.50.

## 4. Height and true position of the three highest ranked patches

**Method.** The coldest 11.5 µm sample is an upper limit for the temperature of the top, because a cloud that fills only part of a sample, or is partly transparent, looks too warm. The second channel helps: if both channels lose the same share of radiance to the cloud, the ratio of the two losses depends only on how cold the top is. I fitted that ratio over all 6.7 µm samples around each patch and compared it with a calculation that includes the water vapour above the cloud (public line list; amount of vapour scaled to match the clear 6.7 µm reading).

**Atmospheres.** AFGL tables (1986) for mid-latitude summer, mid-latitude winter and US Standard. "October" is the mean of summer and winter and serves as the central case. No weather data of the day were used.

| | Patch 1 | Patch 2 | Patch 3 |
|---|---|---|---|
| coldest 11.5 µm sample | 229.5 K | 224.2 K | 263.0 K |
| clear scene, 11.5 / 6.7 µm | 298.6 / 233.3 K | 281.6 / 252.0 K | 304.1 / 249.6 K |
| 6.7 µm change over the patch, fitted | −3.4 ± 0.3 K | −7.3 ± 0.5 K | 0.0 ± 0.4 K |
| lowest top the coldest sample allows: October (winter to summer) | 9.7 km (8.4 to 10.9) | 11.0 km (9.3 to 11.7) | 4.2 km (2.6 to 5.7) |
| top temperature from both channels | 226 K (October); 223 K if no vapour lay above | cold core on a warm skirt, see below | no signal, see below |
| **height of the top** | **10.5 km (9.9 to 11.2) for October; 8.5 to 11.8 km over all atmospheres** | **at least 11.0 km for October (9.3 to 11.7), at most the tropopause** | **about 4 to 6 km** |

- **Patch 1.** Both channels point to a high cloud that is nearly opaque where it is coldest. In the October case a top at 8, 10 or 12 km should change the 6.7 µm channel by −1.2, −3.1 or −4.5 K; −3.4 ± 0.3 K is seen. Its 11 samples below 262 K alone give 11.2 km (9.7 to 12.9), which agrees. If the particles are small (thin ice or dust), they dim 6.7 µm less than 11.5 µm, and the true top is higher than stated.
- **Patch 2.** A cold core (7 samples below 245 K) on a lower, warmer skirt. The ratio of the core alone is 0.083 ± 0.010; an opaque cloud can give 0.083 at most. So the core is about as cold as the 11.5 µm channel says, or colder. A single fit to the whole patch would give 7 km, which is only an average of core and skirt.
- **Patch 3.** A top at 8 km should change the 6.7 µm channel by −3.0 K (October) or −2.2 K (summer), and nothing is seen, so the top is near the 263 K of the coldest sample: 4.2 km for October, 5.7 km in the summer table, which suits 31° N better. One caution: the core and the rim of this small patch disagree at 6.7 µm. The core alone (−1.4 ± 0.6 K at its strongest sample) would allow up to 10 km.

**Where the cloud really is**, after the timing and pointing corrections, for each possible height of the top. "Centre" is the mean over the patch, weighted by the missing 11.5 µm radiance.

| Patch, point | in the file | 6 km | 8 km | 10 km | 12 km | 14 km | error east / north |
|---|---|---|---|---|---|---|---|
| 1, coldest sample | 40.05° N, 91.50° E | 40.15, 91.66° E | 40.15, 91.59° E | 40.15, 91.52° E | 40.15, 91.46° E | 40.15, 91.39° E | 12 / 5 km |
| 1, centre | 40.14° N, 91.22° E | 40.23, 91.42° E | 40.23, 91.36° E | 40.23, 91.29° E | 40.23, 91.23° E | 40.23, 91.16° E | 8 / 5 km |
| 2, coldest sample | 35.78° N, 94.76° W | 35.77, 94.95° W | 35.77, 94.96° W | 35.78, 94.98° W | 35.78, 94.99° W | 35.78, 95.01° W | 4 / 3 km |
| 2, centre | 35.71° N, 94.70° W | 35.70, 94.90° W | 35.70, 94.91° W | 35.70, 94.93° W | 35.71, 94.95° W | 35.71, 94.96° W | 3 / 3 km |
| 3, coldest sample | 30.87° N, 69.50° E | 30.91, 69.63° E | 30.91, 69.65° E | 30.91, 69.66° E | 30.91, 69.67° E | 30.92, 69.68° E | 2 / 2 km |
| 3, centre | 30.87° N, 69.46° E | 30.91, 69.62° E | 30.92, 69.63° E | 30.92, 69.64° E | 30.92, 69.66° E | 30.92, 69.67° E | 2 / 1 km |

Each km of height moves patch 1 by 2.8 km and patch 2 by 0.7 km to the west, and patch 3 by 0.5 km to the east. For patch 1 with a top at 10 km the best estimate is **40.15° N, 91.52° E for the coldest sample and 40.23° N, 91.29° E for the centre**. The ground there is about 792 m high.

**Shape.** With the blur of the field of view removed, and treated as a flat cloud, patch 1 is 150 ± 16 km long (towards bearing 103°) and 48 ± 5 km wide, with its coldest part at the eastern end. The missing radiance equals 3800 km² of opaque cloud at 224 K. A cloud with 10 km of vertical depth would look 28 km longer than it is. Patch 2 measures 57 × 47 km and patch 3 35 × 15 km.

![Figure 3: patch 1 and the heights of the three patches](fig3_patch1_heights.png)

## 5. Surroundings (500 km around each patch)

"Expected" is the clear 11.5 µm temperature that ground height, slope, water and viewing angle would give, fitted to the warm side of the scene.

| | Patch 1 | Patch 2 | Patch 3 |
|---|---|---|---|
| 11.5 µm, 5 / 50 / 95 % | 262 / 291 / 304 K | 212 / 265 / 290 K | 282 / 306 / 317 K |
| 6.7 µm, 5 / 50 / 95 % | 229 / 235 / 243 K | 215 / 236 / 253 K | 246 / 250 / 255 K |
| ground height, 5 / 50 / 95 % | 694 / 1528 / 4752 m | 64 / 293 / 619 m | 70 / 401 / 2924 m |
| area more than 13 K / 30 K colder than expected | 10 % / 3 % | 56 % / 46 % | 10 % / 2 % |
| nearest other cold group of 4 or more samples | 248 km | 78 km | 35 km |
| number of such groups | 7 | 16 | 35 |

**Patch 1** (just after local noon, seen 70° from the vertical, near the eastern edge of the swath). It lies by itself in a clear, even scene of 298 ± 5 K, on low ground between mountains, and is 72 K colder than expected there.

- **Other cloud.** The next group of 4 or more samples begins 248 km away: a large cloud to the south-east over high mountains, coldest (232 K) at 469 km. Closer in there are only 3 single samples 13 to 15 K colder than expected, all on ground above 3100 m. Farther out more cloud lies on the mountains to the south and south-west, and a small group of 5 samples 284 km to the north.
- **It is not a data fault.** It appears on 8 scans in a row at 11.5 µm and separately at 6.7 µm, where the deepest sample is −5.6 ± 0.7 K against its neighbours. No sample in it is a copy, and no displaced scan is near.
- **A faint cooler strip**, 6 to 12 K below expected, runs from its north-western end to about 205 km west and 101 km north of the coldest sample. At 6.7 µm nothing shows there (0.0 ± 0.2 K). It could be thin low cloud, dust or the ground itself; 11 % of the low ground nearby is just as cool. I attach no weight to it.
- **6.7 µm background.** It falls from 240 K in the west to 230 K in the east, the usual darkening towards the edge of the Earth's disc.
- **Resolution.** One 11.5 µm field of view covers about 41 × 14 km here, and one sample step is 35 km.

The raw 11.5 µm temperatures of patch 1 in K, for a sample-by-sample comparison. Bold: more than 13 K colder than the surroundings. `results.json` has them unrounded, with the 6.7 µm samples next to them.

| scan | s21 | s22 | s23 | s24 | s25 | s26 | s27 | s28 |
|---|---|---|---|---|---|---|---|---|
| 3046 | 299.5 | 297.6 | 293.2 | 298.1 | 300.8 | 299.5 | 298.1 | 298.1 |
| 3047 | 298.1 | 299.9 | 295.7 | **275.2** | **282.5** | 299.9 | 300.4 | 298.1 |
| 3048 | 294.2 | **256.9** | **242.3** | **280.3** | 301.3 | 300.4 | 298.1 | 299.9 |
| 3049 | 295.7 | **260.3** | **229.5** | **251.8** | 293.8 | 303.1 | 299.0 | 299.5 |
| 3050 | 297.6 | **274.7** | **253.3** | **248.8** | **269.9** | 299.9 | 300.4 | 300.4 |
| 3051 | 299.0 | 297.6 | **278.7** | **272.3** | **261.7** | **252.6** | 290.3 | 302.2 |
| 3052 | 292.3 | **282.0** | **275.8** | **238.9** | **263.0** | 299.9 | 299.9 | 299.5 |
| 3053 | 298.1 | 292.3 | 287.2 | **265.6** | **254.8** | 290.8 | 299.9 | 298.1 |
| 3054 | 299.9 | 296.6 | 293.8 | 290.8 | **283.0** | 287.2 | 294.7 | 294.7 |
| 3055 | 299.5 | 299.9 | 299.0 | 297.1 | 296.6 | 294.7 | 290.8 | 292.3 |

**Patch 2** (about 1 a.m. local time). It sits in a clear, dry gap inside a large storm: 46 % of the circle is more than 30 K colder than expected. The storm's cloud begins 129 km to the south (coldest 215 K) and 188 km to the west (coldest 203 K, 461 km away). The dry gap shows as a warm 6.7 µm background of 252 K. Smaller cold groups begin at 78 km, so "isolated" holds only for the immediate surroundings. In such a scene the expected clear temperature is less certain than for the other two. One of its samples is a copy.

**Patch 3** (late morning). It is one of many small clouds over a mountain range: 35 other groups of 4 or more samples lie within 500 km, the first 35 km away (that one is patch 5). The cloud on scan 2973, 188 km to the north, reads 241 K at 11.5 µm and 242 K at 6.7 µm against a background of 250 K, so that one is high while patch 3 is not. More cloud, down to 249 K, lies 278 km and more to the south. One of its samples is a copy.

**Data problems.** The 6.7 µm channel has stripes from line to line of 0.5 K and a sample noise of 0.4 K; at 11.5 µm it is 0.3 and 0.8 K. None of the three patches lies on a displaced scan or in the stretch with frozen attitude and filler housekeeping (scans 4121 to 4214).

![Figure 2: the scenes around the three patches](fig2_scenes.png)

## 6. What could make me wrong

1. **I knew the question, and patch 1 needed the second rule.** v1 rejected it because its limit of 70° cut through the patch and left too few surrounding samples. The change is general and moved no limit for contrast, isolation, uniformity or size, but I made it knowing the region. Its first place also hangs on the size limit of 150 km.
2. **Patch 1 is seen from the side, at 70° from the vertical.** One sample step is 35 km on the ground, and each km of height moves the cloud by 2.8 km. Its east–west position is good to about 12 km for the coldest sample and 8 km for the centre, and it changes with the height you assume. Length and depth cannot be told apart from one view. Good landmarks near it are few; the correction leans on landmarks more than 500 km away.
3. **Heights rest on standard atmospheres and on opaque, even cloud.** Changing the atmosphere moves patch 1 between 8.5 and 11.8 km. For October the vapour had to be multiplied by 2.7 to match the clear 6.7 µm reading, so the real air was moister, or colder aloft, than the table. A weather sounding of the day would settle this better than anything in the file. For patch 2 the position could not be checked against the ground nearby.

## 7. Files

- `results.json` holds every number quoted here (value, text as quoted, unit).
- `algorithm_v1.md` and `algorithm_v2.md` are the two search rules; `frozen_v1_hashes.txt` and `frozen_v2_hashes.txt` fix the rules and the code as they were before each run.
- `programs/` holds the scripts as they were used. They need public tables that are not in this repository (listed below).
- One change of method besides v2: my first timing rule (33 samples spread evenly over the frame) failed a test, because the offset between the channels drifted within the frame. The clock rule in 3a replaced it, and everything after it was recomputed. The correction at patch 1 hardly changed.
- Sources: README and format tables of the THIR CLDT collection (NASA GES DISC), Nimbus 7 Users' Guide (NTRS 19790011977), SIMH tape format, GSHHG shorelines, Natural Earth land mask, AWS terrain tiles, AFGL atmospheres, HITRAN water vapour lines.
