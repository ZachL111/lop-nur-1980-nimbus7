# Predictions and rules, fixed before the data were opened

Question: is the cold cloud in the Nimbus 7 THIR image of 16 October 1980, 06:34 UTC, the cloud of the Chinese nuclear test fired that morning at 04:30:29.67 UTC at 40.719 N, 89.651 E?

This file was committed before the data of any of the five tests were opened. The Git history and the time stamps on GitHub show the order. After a test's data have been opened its rules do not change. If a rule turns out to be bad, the paper says so and gives the result under the old rule and the new one.

Two steps are filled in later, each in its own commit, because they need the result of an earlier test: the NOAA-6 search areas (after Test 1 winds, before any NOAA-6 image) and the size and place of the ozone signal (after Test 1 winds, before any TOMS file). The formulas for both are fixed here.

## What was already known when this was written

None of this counts as a prediction.

- The observation itself, re-derived from the raw file by `code/observe.py` (values in `results/observation.json`): coldest sample 229.45 K, cloud centre after corrections at 40.17 N 91.29 E as seen from the satellite, 23 samples below 285 K, temperature 225 K (223 to 227 K) from both channels, 72.9 K colder than its surroundings, area 5,800 km2 on our grid.
- Six other passes from 14, 15 and 17 October 1980 had been examined in earlier work. Trying the patch finder on them showed how strongly the look-alike count depends on the definition: 13 in the earlier work, 12 with our strict definition of isolation, 79 with our loose one.
- Balloon winds from three stations had been used in earlier work and carry air at 9.3 km from ground zero to about 146 km on bearing 121 degrees. ERA5 contains the same balloons, so a good fit in Test 1a is expected and earns nothing.
- A UPI story of 18 October 1980 was reported to put the main debris at 30,000 to 40,000 feet. It had not been opened.
- How the cloud was found: Claude looked at images from four Chinese tests (1968, 1973, 1974 and this one) and studied two more on paper. The other images were empty, unclear or too close to the edge of the view. So this is one hit in about four looks, not one in one.
- Public explosion-effects literature suggests that a burst of 200 kt to 1 Mt should lift its cloud top to roughly 13 to 20 km. This cloud is near 9 to 10 km. That is a point against the claim, and part of the reason for the low value of 0.1 used in the least favourable case.
- A faint strip, 4 K cooler than its sides, runs from the cloud over ground zero and on for 20 to 40 km on the far, upwind side. It is not there on 14 and 17 October.
- The programs were tried on ERA5 fields of 10 November 1980 and on a synthetic cloud. One ERA5 field of 10 October 1980 was opened to learn its layout; no value was looked at.
- The earlier work had opened TOMS grids for one purpose, to see whether they cover the pass that is missing in the THIR data (they do not). It noted nothing about ozone downwind on 17 October.
- The earlier work ended with a probability of 75 to 99 percent. That estimate is not used here.
- For the present analysis, file names, sizes and access rules of the archives were looked up. No NOAA-6 image, no wind or humidity of October 1980, no TOMS file, no further THIR pass and no report from the time was opened.

## The patch finder

One program (`code/patches.py`) is used for every pass, including the one with the candidate. Each pass is registered to terrain, put on a 10 km equal-area grid, corrected for elevation (6.5 K per km) and compared with the 80th percentile within 150 km. A patch is a connected group of cells at least 15 K colder than that, with

- a coldest cell at least 30 K colder than its surroundings, and at least 30 K colder than the usual clear temperature of the same place that month,
- an area of 500 to 30,000 km2, on at least 3 scan lines,
- strict isolation: at least 95 % of the ring 20 to 60 km outside it is clear (less than 10 K below the surroundings). The loose version asks for 80 %.

The strict version is the main one because clear isolation is what makes the candidate stand out (its ring is 100 % clear), and a lone explosion cloud in a clear sky is isolated by nature. The loose version is always reported next to it.

## Test 1. Was the air right for natural cirrus, and does the wind fit?

Data: ERA5 hourly fields, 16 October 1980, 00 to 07 UTC.

**1a. Wind.** Air is released at ground zero at every half kilometre from 3 to 18 km and followed to 06:34:15 UTC, with vertical motion. The end point is compared with the cloud's true position for a top at that height (centre moved toward the satellite by the parallax). One sigma is 22.6 km east-west and 21.7 km north-south: 10 km for the start, 2.5 m/s for the wind, 8 and 5 km for the image. The distance in sigma is the root of (east miss / 22.6)^2 + (north miss / 21.7)^2. Drift starts 5 minutes after the detonation.

- Fits: some height from 8 to 11 km is within 2 sigma. Does not fit: no height from 5 to 18 km is within 3 sigma.
- If this is the test cloud: it fits. If it is natural: it fits only by luck, and that luck is what Test 3 measures. So 1a does not enter the odds again.

**1b. Moisture.** The measure M is the highest relative humidity over ice in ERA5 between 8 and 11 km within 75 km of a point, at the whole hour nearest the image.

- Calibration comes first. M is read at every natural patch (loose isolation) found in the Test 3 passes between 36 and 47 N, 76 and 112 E, over ground below 3,000 m, moved for the parallax of a 9.5 km top. It is also read at the point that air at 9.5 km reaches in every Test 3 trial that counts and has no patch, strict or loose, in its area (the ordinary clear days).
- "Too dry for cirrus" means M below the 20th percentile of the natural patches. "Moist enough" means anything else. The threshold is committed before M is read at the cloud.
- Ratio for the odds = share of ordinary clear days in that class divided by the share of natural patches in that class, each as (k + 0.5) / (n + 1). If there are fewer than 40 natural patches, the starting values apply instead: 0.70 / 0.15 for dry and 0.30 / 0.85 for moist.
- M is also read along the path of air at 9.5 km through the cloud at 04, 05, 06 and 07 UTC. If any of them is in the moist class, the result is "moist enough".
- ERA5's own cloud fraction and cloud ice near the cloud are reported, but do not decide.
- If this is the test cloud, M looks like an ordinary clear day. If it is natural, M looks like the other natural patches.

**1c. The strip upwind of ground zero.** Added by us, because it could count against the claim. 20,000 parcels are released at ground zero at heights from the ground to 5 km above sea level with the errors of 1a. Count the share that appears in the image at least 20 km from ground zero on the upwind side (bearing 294 degrees) and within 25 km of the line.

- 10 % or more: debris could explain the strip. No credit is given. Ratio 1.
- Below 2.5 %: debris cannot explain it. The odds are multiplied by 0.25. Reason: a natural band of cirrus lying along the wind would reach upwind perhaps 1 time in 5, while an unrelated cool streak lining up with a test cloud by chance would do so perhaps 1 time in 20.
- In between: ratio 0.6.

**Result.** PASS: 1a fits and the air was too dry for cirrus. FAIL: 1a does not fit. UNCLEAR: anything else.

## Test 2. Was a cloud already there before the test?

Data: NOAA-6 AVHRR, 10.8 um, passes between 00:00 and 04:30 UTC on 16 October 1980 (later passes only help with the track).

- Search area: the cloud's true position is followed backwards with ERA5 to the time of the pass, for heights spread evenly from 7 to 12 km, with 25 km for the cloud's own size, 8 and 5 km for its position, and 2.5 m/s for the wind. The area holds 95 % of the parcels, plus parallax for the NOAA-6 view. It is committed before any NOAA-6 image is opened.
- The same patch finder is run on the image, on the same 10 km grid. Isolation is not asked for here, because a natural cloud may have been part of something larger two hours earlier. The comparison with the usual temperature of the month is left out, because there is no month of images.
- PASS: at least 80 % of the area is seen and not hidden by other cloud, and it holds no patch 30 K or more colder than its surroundings. Ratio 0.95 / 0.50.
- FAIL: it holds a similar patch, at least 45 K colder than its surroundings and between 2,900 and 11,600 km2. Ratio 0.01 / 0.50. If the patch is also within 10 K of the candidate's 73 K, within a factor 1.5 of its area and within 1 sigma of the path at one height from 9 to 11 km: 0.003 / 0.50.
- UNCLEAR: only a weaker patch, or less than 80 % visible. Ratio 1.
- NO DATA: no archive holds the pass. Ratio 1, and the best verdict possible is SUPPORTED. An infrared image from another instrument or satellite taken between 00:00 and 04:30 UTC may be used with the same rules, but the limit to SUPPORTED then stays.
- If Test 2 finds a patch, the moisture ratio of Test 1 is left out.

## Test 3. How often would nature fool us?

Data: every Nimbus 7 THIR orbit file that starts between 03:00 and 06:00 UTC in October 1979, 1980 and 1981 (155 files, list in `data/manifest/thir_files.tsv`), and ERA5 winds for those days. All three Octobers are used from the start, so that there is no choice about when to stop. China fired nothing in the atmosphere in October 1979 or October 1981. 16 October 1980 is left out.

- Sites: ground zero on the other days, and 20 other points over desert or dry steppe (`data/manifest/sites.csv`), chosen from the map before any of these passes was opened.
- For every pass that saw a site at up to 72 degrees from vertical, a test is imagined there exactly 7,425 s before the image, as in the real case. This replaces the fixed 04:30 UTC, so that every trial has the real drift time.
- Predicted area: winds from the two whole hours around the middle of the drift; cloud heights spread evenly from 5 to 18 km; errors as in 1a; start of drift 0 to 10 minutes after the shot; parallax for that view. The area is the smallest one that holds 90 % of the parcels. The real case is run with the same program.
- A trial counts if at least 90 % of its area was observed and at least 80 % of what was observed, outside any isolated patch, was clear. The real scene was clear, so cloudy days must not water down the rate.
- A hit is a strictly isolated patch with its centre inside the area.
- Rate: hits divided by trials. If there is no hit at all, 0.5 / (trials + 1) is used in the odds.
- Upper limit, 95 %, one-sided: the larger of the 95th percentile when whole days are resampled 10,000 times and the exact binomial limit with half the number of trials.
- PASS: at most 3 % hit, and no hit is as deep as 60 K. FAIL: 10 % or more. UNCLEAR: in between.
- Also reported: loose isolation, any sky, each year by itself.
- Our expectation: 1 to 6 %. The earlier figure of 1.6 % is probably too low.

## Test 4. Is there a chemical fingerprint downwind?

Data: TOMS on Nimbus 7, daily grids of ozone, reflectivity and aerosol index, October 1980.

- First, with ERA5: where air from the cloud (8 to 12 km) is when TOMS passes on 17 October, and the area it covers, spread by the wind errors. Then the expected signal: nitrogen oxide made by the heat of the fireball (about 10^32 molecules per megaton in the literature, to be checked against the source; 0.2 to 1 Mt), the share present as nitrogen dioxide in sunlight at that height, spread over that area, turned into the change in ozone that the TOMS wavelengths would report. Both are committed before any TOMS file is opened.
- Noise: standard deviation, over the other days of October 1980, of the ozone in the predicted area minus the ozone around it.
- Reflectivity and aerosol index are used only to recognise cloud and desert dust. They do not decide.
- Found: the area differs from its surroundings by more than 3 times the noise, and the feature is not there on 15 or 16 October at the same place.
- PASS: found, and run backwards it comes within 150 km of the cloud at 06:34 UTC on the 16th. Ratio: the chance of a signal above the threshold (from the expected size) divided by the chance of a false alarm (share of other days above the threshold, at least 1 in 30), never more than 10. NEUTRAL: nothing found. Ratio 1. UNCLEAR: found, but it traces back elsewhere. Ratio 1.
- Our expectation: neutral.

## Test 5. What did people record at the time?

Data: Livermore report UCRL-52802-83; UPI, 17 and 18 October 1980; reports of the US EPA and Department of Energy; fallout papers; Chinese and Japanese accounts. For each: detonation time, place, burst height, cloud base and top, and how the source knew.

- PASS: a record made at the time, or a measurement, puts debris somewhere between 8 and 12 km, the recorded time is within 5 minutes and the place within 50 km of the values used here, and nothing rules the match out.
- FAIL: the records rule it out: direct sampling or radar with the lowest debris above 12 km, or a detonation time or place that breaks the match.
- UNCLEAR: no heights found, or sources that contradict each other on them.
- Test 5 does not enter the odds. A FAIL blocks SUPPORTED and CONFIRMED.
- If anyone has already identified this cloud in satellite data, the paper says so and credits them.

## The odds

1. Start: odds = (visible x 0.9) / ((1 - visible) x hit rate). Visible is the chance that such a cloud still shows as a cold patch after two hours: 0.3 central, 0.1 least favourable. The hit rate is that of Test 3 (strict): the measured value for the central case, the upper limit for the least favourable one.
   If the real cloud does not fall inside its own 90 % area: 0.09 instead of 0.9 and the hit rate of the 99 % area. If it is outside the 99 % area as well: 0.01 and the hit rate of the 99 % area.
2. Multiply by the moisture ratio of 1b and the strip ratio of 1c.
3. Multiply by the ratio of Test 2.
4. Multiply by the ratio of Test 4 if it is not neutral.

In the least favourable case every ratio above 1 is replaced by its square root, and every ratio below 1 stays as it is.

| Verdict | Rule |
|---|---|
| CONFIRMED | at least 99 % central and 90 % least favourable, with Tests 1, 2 and 3 passed |
| SUPPORTED | at least 90 % central, and no test failed |
| UNDETERMINED | anything else |
| REFUTED | 10 % or less, central |

Reported next to the verdict, but not able to change it:

- the same odds with the loose definition of isolation;
- the same odds with the depth of the cloud counted: multiply by 0.4 (our guess for the share of visible test clouds at least 60 K colder than their surroundings) and divide by the share of natural patches that deep, as (k + 1) / (n + 1);
- the central odds divided by four, for the four tests whose images were looked at before this one was picked;
- the change in the probability when each input moves from its central to its least favourable value, to show which assumption matters most.

The formula is in `code/verdict.py`.

## What would prove the claim wrong

- A similar cloud upwind before 04:30 UTC (Test 2).
- Winds that cannot carry anything from ground zero to the cloud at any height (Test 1a).
- Nature putting such patches in such places in 10 % or more of the trials (Test 3). That would not show the cloud is natural, but the image would then prove very little.
- Records that put all the debris well above the cloud (Test 5).

## Addendum 1, 24 December 2026: details of Test 2, fixed before any NOAA-6 image was opened

What was known: Test 1 winds and the search areas in `results/test2_search_areas.json`. NOAA's public PATMOS-x climate record (version 5.3) lists NOAA-6 files for 16 October 1980, one for the morning passes and one for the evening passes. The file names and the header of a July file had been read, no image.

- Source: PATMOS-x holds the NOAA-6 AVHRR data themselves, one measured 4 km sample for every 0.1 degree cell, with temperature at 11 um, time and view angle. It counts as NOAA-6 data. If the original orbit files arrive, the test is repeated with them.
- The time of the pass is the scan time in the file at the centre of the search area. The area is computed for that time with `test1_wind.upwind_cloud` and `test1_wind.area`, after each parcel has been moved for the parallax of that view.
- The satellite's track is where the view angle is smallest on each line of latitude. The scan runs at right angles to it.
- "Hidden by other cloud" means that a cell is 15 K or more colder than its surroundings, or 15 K or more colder than the clear-sky temperature given in the file.
- A cold group "holds" in the area if at least 500 km2 of it lies inside. Isolation is not asked for. Its size is the size of the whole group.
- One change that makes the test harder on the claim. At 07:30 local time the desert is perhaps 25 K colder than at noon, so the same cloud would stand out less. Therefore a group also counts as similar, and Test 2 fails, if its coldest cell is at 245 K or below and its area is within the factor of two, even when the contrast is only 30 to 45 K. For a close match the same temperature rule is used: coldest cell within 10 K of the candidate's 229 K.
- The evening passes are looked at afterwards, in the area where ERA5 carries the cloud. They do not enter the result.

## Addendum 2, 24 December 2026: the original NOAA-6 orbit files, fixed before either is opened

What was known: the PATMOS-x file of 16 October 1980 had been opened. It joins two passes, 01:17 and 02:57 UTC, and the seam runs through the search area. The 02:57 pass shows 50 % of its area and the 01:17 pass 23 %, all clear. Taken together, 67 % of the possible paths of a natural cloud were seen, all clear. By the rule (80 %) that is UNCLEAR.

An orbit file holds the full width of its pass, so it can show the rest of the area. If the files can be had (`NSS.GHRR.NA.D80290.S0225.E0411.B0677374.GC` and `NSS.GHRR.NA.D80290.S0035.E0229.B0677173.GC`):

- The rules and thresholds of Test 2 and of Addendum 1 stay as they are. Each pass is judged with the area for its own time and only with its own samples.
- PASS: the 02:57 pass shows at least 80 % of its area, not hidden, and neither pass has a patch 30 K or more colder than its surroundings in its area.
- FAIL: a similar patch in either pass.
- UNCLEAR: anything else.
- The result from the orbit files then replaces the one from PATMOS-x. Both are reported.

## Addendum 3, 24 December 2026: the second instrument of NOAA-6, fixed before its files of 16 October are opened

What was known: everything in Addendum 2. NOAA-6 also carried HIRS/2, an infrared sounder with a window channel at 11.1 um. The British archive CEDA offers its orbit files without an account, among them the two orbits of the morning of 16 October 1980. An orbit file holds the full width of the pass, so the 02:57 pass can show the part of the search area that the PATMOS-x file leaves out. The reader (`code/hirs.py`) and the test (`code/test2_hirs.py`) were tried on the file of 10 November 1980, 02:03 UTC, only. There HIRS follows AVHRR with a correlation of 0.97 and a median difference of 0.6 K. No temperature of 16 October 1980 has been looked at.

HIRS sees in ellipses of about 30 by 55 km here, with gaps between them. A small cloud looks weaker to it than to AVHRR. So the limits of the AVHRR rule (30 and 45 K, for a cloud of 73 K) are carried over as shares of what the candidate itself would show:

- The candidate, as THIR saw it, is laid on 3,000 possible places in the search area, over clear ground, and averaged over the HIRS views. The median of its largest contrast is called U. With the November pass, at the same view angles, U is 27 to 29 K.
- A view is a cold patch if it is at least 0.41 U (30/73) colder than the 80th percentile of the views within 150 km, after the correction for elevation. It is similar to the candidate if it reaches 0.62 U (45/73). The size cannot be measured and is not asked for, which makes a FAIL easier.
- A place counts as seen if the candidate would have shown at least 1.5 times the patch limit there. Views that are 15 K or more colder than the clear-sky temperature in the PATMOS-x file are hidden and cannot make a place count as seen.
- HIRS is used only if it agrees with AVHRR where both show the same pass: correlation at least 0.9, median difference at most 3 K.
- PASS: at least 80 % of the places in the area of the 02:57 pass are seen, and neither pass has a cold patch in its area. FAIL: a similar view in either pass. UNCLEAR: anything else.
- As fixed at the start, a result from another instrument may be used with the ratios of Test 2, but the best verdict then stays SUPPORTED. If HIRS and AVHRR disagree, the worse result for the claim counts.
- The AVHRR orbit files, if they arrive, replace this result, and lift the limit.

## Note after the data, 24 December 2026: the rule for HIRS in Addendum 3 was bad

This note was written after the HIRS files of 16 October 1980 had been opened. It changes no rule. It says what went wrong.

- HIRS stops looking at the Earth for 3 of every 40 lines to calibrate itself. On the 02:57 pass those three lines fell across the middle of the search area, between about 41.1 and 42.2 N. Only 6 views lie in the area, and 5 in the area of the 01:17 pass.
- Addendum 3 defines the limits as shares of U, the median contrast the candidate would show over all places. With most places unseen, U fell to 1.3 K and the limit for a cold patch to 0.5 K. Views of bare warm ground (280 to 287 K, at most 4.9 K below their surroundings) then count as cold patches.
- The rule as written therefore gives FAIL. We think this is meaningless, because no view in the area is cold.
- With U = 27 K, the lower of the two values written in Addendum 3 before the data were opened, the limits are 11.1 and 16.6 K. No view reaches them, and HIRS alone would have shown the candidate at 27 % of the places. That gives UNCLEAR.
- Both results are reported, and the verdict is computed for both.

## Addendum 4, 24 December 2026: a second estimate of the look-alike rate, fixed before its files are opened

What was known: everything above. No AVHRR image of October 1979 or October 1981 has been opened, and of October 1980 only those of the 16th. The program (`code/extra_avhrr.py`) was tried on 10 November 1980 only. The THIR files of Test 3 still wait for a NASA login.

- Why: the rate of look-alikes is the number that moves the verdict most. A second instrument shows whether it depends on the peculiarities of THIR.
- Data: NOAA's PATMOS-x record, version 5.3. TIROS-N in October 1979 (the archive starts on the 8th), NOAA-7 in October 1981, NOAA-6 in October 1980. These are the satellites that the archive has for those months.
- Main number: the ascending passes of TIROS-N and NOAA-7. They come in the afternoon, when the ground is about as warm as at the noon of Nimbus 7, so the limits in kelvin mean the same. NOAA-6 comes in the morning and evening over cooler ground, where the same cloud stands out less. Its rate is reported by itself.
- Everything else as in Test 3: sites, drift time, winds, area, patch finder, isolation, the 90 % and 80 % conditions, the upper limit, and the categories. Each pass inside a daily file is one image. 16 October 1980 is left out.
- Reported as well: the same images averaged over 14 by 42 km, which is how coarse THIR was at the place of the candidate.
- Use: it is reported beside Test 3. It does not enter the verdict and cannot replace Test 3. As long as Test 3 has no data, the scorecard also shows the odds with this rate, marked as provisional.
- Our expectation: 1 to 8 %, a little more than in Test 3, because AVHRR shows smaller clouds.

## Note, 24 December 2026: the position of the cloud was corrected

This changes no rule. It changes a number that the rules use, after the wind test had been read, so it is written down here.

The blind re-analysis placed the cloud 27 km farther east and 7 km farther north than we had. The mistake was ours. Our program lacked three things: the clock that restarts inside every scan line, the slanted view of high ground (near the edge of the view, mountains appear shifted too), and the warmth of sunlit slopes. With them our own program, which shares no code with the re-analysis, agrees with it to 6 km. The timing rule can be checked on the edge of the Earth's disc, which was not used to find it: the scatter there falls from 0.73 to 0.05 samples. The centre in the image moves from 40.17 N 91.29 E to 40.22 N 91.55 E.

- Tests 1, 2 and 4 were run again. Both versions are kept: `results/` holds the corrected one, `results/first/` the first one, made with `LOPNUR_FIRST=1`. No test changes its result.
- The wind fit gets worse. The best height is still 11 km, now 1.2 sigma from the cloud instead of 0.7. At 9.5 km, the height that the temperature of the cloud suggests, it is 2.5 sigma instead of 1.6. This is a point against the claim and will be reported as one.
- While this was done, a second mistake was found and corrected. The PATMOS-x file stores its coordinates rounded, and our program took the grid step from the first two of them. At Lop Nur this put the NOAA-6 image about 20 km too far west and 15 km too far south. With the right step, version 5.3 shows 49 % of the search area at 02:57 UTC (corrected position; 43 % before the repair) and still no cold patch.
- Test 3 uses the corrected geometry for every pass, the real one included. Apart from the passes known from the start, none of its images has been opened.

## Addendum 5, 24 December 2026: version 7 of the NOAA record, fixed before its file of 16 October is opened

What was known: everything above. Test 2 is unclear because the daily file of PATMOS-x version 5.3 shows the 02:57 pass only up to a seam near 89.4 E, about half of the search area. Version 7 of the same record is public as well. For 1 October 1980, a day that plays no part here, the scan times and view angles of the two versions were compared. Where two passes overlap, version 7 changes from one to the other where both see the ground at the same angle, which is farther east. If it does the same on 16 October, it shows about 88 % of the search area at 02:57 UTC. The file (`patmosx_v07r00_NOAA-06_des_d19801016_c20260902.nc`, 236,235,303 bytes) has been downloaded and not opened. The program (`code/test2_version7.py`) was tried on 10 November 1980 only. There more than a third of the cells hold the very same sample in both versions, means over 3 by 3 cells follow each other with a correlation of 0.99, and the test ends in FAIL, because that day was cloudy.

- It is the same measurement by the same instrument, NOAA-6 AVHRR at 11 um. It counts as NOAA-6 data, and the limit to SUPPORTED does not apply.
- Both versions are used together. A cell counts as seen in a pass if either version holds a sample of it with the scan time of that pass. Where both do, version 7 is taken.
- Version 7 is used only if it agrees with version 5.3 where both show the same pass (33 to 49 N, 74 to 104 E, means over 3 by 3 cells): correlation at least 0.9, median difference at most 3 K.
- The rules and limits of Test 2 and Addendum 1 stay as they are: patch finder, 30 K, 45 K, 245 K, 2,900 to 11,600 km2, 500 km2, hidden cells.
- The search area follows from the corrected position. The area for the first position is reported as well, and a cold patch in either area counts.
- PASS: the 02:57 pass shows at least 80 % of its area, not hidden, and neither pass has a patch 30 K or more colder than its surroundings in its area.
- FAIL: a similar patch in either pass. UNCLEAR: anything else.
- The result then replaces the one from version 5.3. Both are reported.
- HIRS was brought in only to fill the gap in AVHRR. If AVHRR itself shows 80 % of the area, HIRS no longer decides, as Addendum 3 already says for the original orbit files. If not, the rule of Addendum 3 stays. The HIRS results are reported in both cases.
- The original orbit files would replace this result, if they arrive.
- Before the result is written down, the scan times and the image are drawn and looked at, because a seam was overlooked once.

## Addendum 6, 24 December 2026: how an original NOAA-6 orbit file will be read, fixed before either is opened

What was known: everything above, and the result with version 7: 78 % of the search area seen at 02:57 UTC, no cold patch, UNCLEAR. The two orbit files have not been obtained. EUMETSAT gives them out to registered users (`W_XX-EUMETSAT-Darmstadt,GAC+RADIOMETER,NOAA06+PYGAC+AVHR_C_EUMP_19801016T022519Z_19801016T041110Z_eps_r_l1c_0100` for the pass of 02:57 and `..._19801016T003535Z_19801016T022632Z_eps_r_l1c_0100` for the pass of 01:17). The program (`code/test2_orbits.py`) was tried only on three invented images (`tools/try_orbits.py`). They were drawn on the true pixel positions of the 02:57 pass, taken from an open sea-temperature file of which only positions and times were read. These positions cover the whole search area.

- The rules and limits of Test 2 and of Addenda 1, 2 and 5 stay as they are. This addendum only says how the file is read.
- The file of the 02:57 pass decides. If only that one arrives, the 01:17 pass stays as version 7 shows it.
- The temperature is that of channel 4 (10.8 um). Scan lines that the file marks as faulty, or as lacking calibration or position, are left out. A cell takes the nearest sample within 26 km, at view angles up to 75 degrees, as for Nimbus 7.
- The file gives no clear-sky temperature. For "hidden by other cloud" the one of PATMOS-x is used, cell by cell.
- The file is used only if it agrees with version 7 where both show the same pass, with the limits of Addendum 5 (correlation at least 0.9, median difference at most 3 K).
- For a close match, 1 sigma of the path is made of the wind error (2.5 m/s over the time of the path), the cloud's own size (25 km) and its position (8 and 5 km).
- Before the result is written down, the image and its scan times are drawn and looked at.

## Note, 24 December 2026: what the hostile reviews changed in numbers that the rules use

This changes no rule. Two reviewers who had not seen the work read the whole repository and looked for mistakes. Three of the mistakes they found touch numbers used by the rules.

- The position, a second time. The orbit file holds 92 positions per scan line, but only 32 of them were computed. The others lie on straight lines between them, and near the edge of the view such a line is off by up to one sample. We had taken all of them as true. The computed ones, in turn, already hold a part of the timing that we had put in once more. Now every sample is placed by its own scan angle between computed positions. A calculation from the satellite's track and the scan angle alone, without these positions, gives the same places to better than 1 km. The centre of the cloud in the image moves from 40.22 N 91.55 E to 40.21 N 91.69 E.
- Tests 1, 2 and 4 were run again. All three versions are kept (`results/`, `results/second/`, `results/first/`). No test changes its result today. But the wind fit gets worse again (11 km: 1.5 sigma, 9.5 km: 3.1 sigma), and version 7 of the NOAA record now shows 74 % of the search area instead of 78 %. With the first position it would have been 85 % and a PASS.
- The temperature of the cloud. Our first value, 225 K (223 to 227 K), was wrong. The 6.7 um channel sees a wide spot, and we had compared it with three samples of one line only. Measured over the spot that the channel really sees, and tried on artificial clouds of known temperature, the top is at 219 K, with 204 to 224 K holding two thirds of the cases. The air had 224 K at 9.6 km, 219 K at 10.5 km and stayed between 219 and 210 K from there to 20 km. So the temperature gives a lowest height and no highest one. It enters no rule.
- The rule of Test 3 leaves "any isolated patch" out when it asks how clear a scene was. For the loose count our program left out only the strictly isolated ones. Corrected, the loose rate of the second estimate is 34 of 685 (5.0 %) instead of 27 of 678 (4.0 %). The strict rate, which the odds use, is unchanged.

## Addendum 7, 24 December 2026: what is fixed after the reviews, before the remaining files are opened

What was known: everything above, and both reviews. Not opened: the THIR files of Test 3 apart from the seven passes known from the start, the two NOAA-6 orbit files, the humidity of 16 October 1980, and every image of the Japanese satellite GMS-1. Each point below either adds a report or makes a good verdict harder to reach.

- Test 3 stays as it was fixed. It uses the third version of the geometry for every pass.
- The rule for HIRS. Read as it was written, Addendum 3 gives FAIL. With its mistake corrected it gives UNCLEAR. From now on a verdict of SUPPORTED or CONFIRMED is given only if it holds under both readings. That needs an AVHRR image that shows at least 80 % of the search area, because HIRS then no longer decides.
- The chance that such a cloud is still visible after two hours (0.3, least favourable 0.1) is a guess. No one has measured it. It stays as it is, because it was fixed before the data. But wherever the central probability is given, the value with 0.1 is given next to it, together with the whole range of the other choices that can be defended.
- Whether the place of the cloud fits its temperature is not counted in the odds, whichever way it goes. It is reported next to them.
- The two natural clouds near ground zero on 15 October 1980 (`results/other_days.json`) are reported whatever Test 3 gives, and so is the result of the rule of Test 3 for that pass.
- The seven known passes hold about twice as many strictly isolated natural patches per area as the second estimate. If Test 3 is never done, the odds with a rate scaled up by that factor are reported as well.

GMS-1 stood over 140 E and took an infrared picture of the whole disc every three hours. Its digital data of 1980 are lost, but the Japan Meteorological Agency has scanned the photographic films from April 1978 to March 1981 (Meteorological Satellite Center Technical Note 53, 2009, which gives an error of 4.4 K) and hands them out on request. The satellite saw Lop Nur about 69 degrees from the vertical, from the other side than Nimbus 7. We have seen none of these pictures. If they arrive:

- The picture of 03 UTC on 16 October 1980 shows Lop Nur at about 02:38 UTC, nearly two hours before the test. It counts for Test 2 as an image from another satellite, as fixed at the start: same search area for its own time and view, same patch finder, same limits, and the best verdict stays SUPPORTED. If it and NOAA-6 disagree, the result that is worse for the claim counts.
- It is used only if its coastlines, lakes and mountains can be fitted to within 20 km around Lop Nur, and if it agrees with version 7 of the NOAA-6 record of 02:57 UTC where both show clear ground: correlation at least 0.9, median difference at most 5 K.
- The picture of 06 UTC shows Lop Nur at about 05:38 UTC, 68 minutes after the test. A test cloud and a natural cloud would by then lie at nearly the same place, because the same wind carries both. So it decides nothing. We will report whether a cold patch is there, how large and how cold it is.
- The two satellites look from opposite sides, so together they can give the height of the cloud. That is reported too, and it does not enter the odds.

## Note, 24 December 2026: "best height" in the notes above

This changes no rule. The first note on the position calls 11 km "the best height". That is the best of the heights where the rule of Test 1a looks, 8 to 11 km, and it is the edge of that window. Over all heights from 5 to 18 km, air from 17.5 km comes closest to the cloud (0.3 sigma), and air from 11 to 12.5 km and from 14.5 to 18 km ends within 2 sigma of it. The paper says this now. A reviewer pointed it out.

## Addendum 8, 24 December 2026: a check of the one half in Test 2, fixed before it is worked out

What was known: everything above, and the results of all five tests. The original NOAA-6 file of 02:57 UTC has been read, Test 2 is PASS, and the verdict is SUPPORTED. This addendum changes no rule, no ratio and no verdict. The ratio of Test 2 (0.95 / 0.50) rests on a guess: that nature would pass the test in one case of two, because a natural cloud would by then not have been there or not have been in the area. The images of Test 3 can check it. On many days two passes of Nimbus 7 show the region, about 104 minutes apart. Nobody has looked at this yet, except for the natural cloud of 28 October 1979, which both passes show.

- Clouds: the 484 natural clouds of the moisture test (loosely isolated, 36 to 47 N, 76 to 112 E, ground below 3,000 m), without 16 October 1980.
- A cloud counts if a pass of the same satellite 90 to 120 minutes earlier shows at least 80 % of the area where the cloud would have been by then. The area is worked out as in Test 2: back along the ERA5 winds from 7 to 12 km, with the same errors of size, position and wind, the smallest area that holds 95 %, moved to where the earlier pass would show it. Only the horizontal wind is used.
- The earlier image is judged by the rule of Test 2. Nature passes if the area holds no cold patch (15 K colder than the surroundings, 30 K at its coldest cell, 500 km2 inside the area) and at least 80 % of it is seen and not hidden (15 K colder than the surroundings or than usual).
- Main number: the share of all these clouds that pass, with a 95 % range from whole days drawn again. The strictly isolated clouds are reported by themselves. They fit our cloud better, but there will be few of them.
- In Test 2 the gap was 3.6 hours. If clouds come and go at a steady rate, the share of clouds that were already there falls as the power 3.6 / 1.7. This step is an assumption, and the result is given before and after it.
- Reported next to the verdict: the probability with this share in place of 0.50, whichever way it goes.
- Our expectation: nature passes in 30 to 60 % of the cases after 1.7 hours, and in 50 to 80 % after 3.6 hours. That would make the ratio of Test 2 smaller than 1.9 and the probability a little lower.
