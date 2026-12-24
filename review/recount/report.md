# Isolated cold patches in predicted areas: independent count

THIR on Nimbus 7, 11.5 micron, October 1979 to 1981. I fixed all choices in `choices.md` before the first count (frozen copy: `choices_before_count.md`). The main count was made once and not changed.

## Main table

|count|trials|hits|rate|95% limit|deepest, K|hits of 60 K or more|
|---|---|---|---|---|---|---|
|**strict, clear scene (main)**|**1549**|**13**|**0.84%**|**1.61%**|**69.4**|**3**|
|1979|544|8|1.47%|3.33%|69.4|3|
|1980|555|4|0.72%|2.25%|42.9|0|
|1981|450|1|0.22%|1.72%|44.0|0|
|**loose, clear scene**|**1549**|**43**|**2.78%**|**3.96%**|**69.4**|**7**|
|1979|544|16|2.94%|5.24%|69.4|5|
|1980|555|13|2.34%|4.46%|62.2|1|
|1981|450|14|3.11%|5.76%|66.9|1|
|**strict, any sky**|**2250**|**15**|**0.67%**|**1.22%**|**69.4**|**3**|
|1979|730|10|1.37%|2.86%|69.4|3|
|1980|784|4|0.51%|1.60%|42.9|0|
|1981|736|1|0.14%|1.06%|44.0|0|

The binomial limit with half the numbers was the larger one in every row. The 13 hits are 13 different patches in 13 passes. The years differ (8, 4 and 1 hits); with one common rate, chance alone gives a difference this large about 8 times in 100.

## Files and passes

Of 155 files, six hold no daylight scans over the region (4740, 4961, 5031, 5086, 9991, 15050). The rule leaves out 9991 and 9992; 9992 served only for the usual clear temperature and the patch list. I left out 9923 (11 October 1980): its calibration is wrong, counts are squeezed to about 0.6 of those one orbit earlier. That leaves 147 passes. Of 2332 pairs of pass and site, 1549 counted, 701 were too cloudy, 65 were observed below 90%, 10 fell under the rule and 7 on the damaged file.

## Other choices, one at a time (strict, clear scene)

|choice|trials|hits|rate|95% limit|deepest, K|60 K|loose hits|
|---|---|---|---|---|---|---|---|
|usual clear: 75th percentile (main: 85th)|1598|13|0.81%|1.56%|69.4|3|44|
|usual clear: 95th percentile|1367|12|0.88%|1.73%|69.4|3|38|
|average of samples in a cell (main: nearest sample)|1548|14|0.90%|1.69%|56.6|0|45|
|no terrain fit of single passes|1543|14|0.91%|1.70%|69.4|2|45|
|grid shifted by half a cell|1549|16|1.03%|1.86%|67.9|3|47|
|4 neighbours join a patch (main: 8)|1552|9|0.58%|1.26%|49.6|0|45|
|centre = coldest cell (main: mean position)|1549|16|1.03%|1.86%|69.4|3|45|
|height shift without ground height|1546|14|0.91%|1.69%|69.4|3|44|
|only complete wind files|1119|9|0.80%|1.75%|69.4|3|27|
|only strict patches set aside|1517|12|0.79%|1.56%|69.4|3|27|
|damaged orbit included|1548|13|0.84%|1.61%|69.4|3|43|
|unobserved ring cells left out|1549|13|0.84%|1.61%|69.4|3|43|

## What the hits look like (`hits_sheet1.png` to `hits_sheet4.png`)

All look like clouds. I see no snow, lake or data fault, and within about two days before or after, the same ground was back within 10 K of its usual temperature.

1. 1 Oct 1979, S12: lone thin cloud
2. 3 Oct 1979, S02: lone cloud with a tail, cloud field 100 km away
3. 5 Oct 1979, S17: (any sky only) cloud group south of a large band
4. 5 Oct 1979, S19: cloud on a mountain ridge, one of a row
5. 12 Oct 1979, S11: small cloud beyond the tip of a large band
6. 14 Oct 1979, S09: bar beside a very large field
7. 17 Oct 1979, S18: fragment beside a large cloud
8. 21 Oct 1979, S01: broken pieces among scattered clouds
9. 28 Oct 1979, S01: (any sky only) probably the cloud of 10, one orbit earlier
10. 28 Oct 1979, S01: lone compact cloud with a tail, the deepest
11. 1 Oct 1980, S17: streak between larger fields
12. 12 Oct 1980, S16: small lone cloud
13. 22 Oct 1980, S05: streak at the end of a band
14. 24 Oct 1980, S02: piece of a broken cloud line
15. 10 Oct 1981, S03: streak beyond the tip of a large band

Only 1, 10 and 12 have no other cold area above 3000 km2 within 150 km.

`patches.csv` lists 119 strictly isolated patches (1979: 46, 1980: 44, 1981: 29) and 926 loose ones. One strict patch lies in orbit 9992 and is marked as not counted.

## Checks

Single passes agree with the monthly map to about 1 km (worst 3 km). Surroundings by brute force: within 0.1 K. Random puffs inside my 90% areas: 90 to 91%.

## Weakest points

1. Single hits are fragile. Six of the 13 stay in all 11 runs I compared; ten other trials become hits in at least one. The total (9 to 16) is steadier than the list. The number of hits of 60 K or more (0 to 3) hangs on single 10 km cells.
2. At 70 degrees from the vertical, neighbouring samples lie about 35 km apart along the scan line, so small patches are smeared: 3 hits in 566 trials beyond 50 degrees, 7 in 561 below 30.
3. Calibration was tested only roughly; an error below about 15% in a pass would go unseen. For 430 counted trials the height field of one hour was missing and was interpolated.

## What I was told

The tool that started me passed on more than the task. A folder name and a one-line memory note name Lop Nur 1980 and Nimbus 7. The note says: private repository, all tests run, verdict undetermined, waiting for a EUMETSAT file and for the author's yes to publish. A background note, its author not established, asks that a named person be listed in the research. None of it gave a count, and I opened none of those places. In the input itself, `sites.csv` calls S00 "Lop Nur (ground zero)" and comments in the decoder programs mention three patches in orbit 9992. None of this changed the method.
