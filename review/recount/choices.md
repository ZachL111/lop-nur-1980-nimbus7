# Choices that rule.md leaves open

Written on 24 December 2026, before any patch or trial was counted. (First version 14:36 UTC. Later changes, if any, are listed at the end with the old and the new count.)

## Reading and positions
1. A pass = the northbound (daylight) part of one orbit file with samples between 30.5 and 51.5 N, 69 and 117 E.
2. Counts 0 to 2 and 255 are missing. The brightness temperature comes from the 11.5 micron table in each file.
3. Positions are computed again from an orbit model fitted to the file's own really computed positions (every fourth of the 92), with the true sample times (start slip of each scan line from the place of the copied sample, 33 real samples per 40 ms frame). The slow drift of the mirror is taken out with the Earth's limb.
4. Fit to the ground: one roll, pitch and yaw per pass plus a slow linear change of roll and pitch. They are found by least squares between the 11.5 micron image and the terrain height (and lakes) in windows of 40 lines by 28 samples, clouds removed step by step. Each line of sight is traced to the terrain height, so high ground is not displaced. If the fit of a pass fails (error above 0.1 degree or offset far from the other passes) the limb roll and the mean offsets of the other passes are used.
5. "Angle from the vertical" = zenith angle at the ground, not the angle at the satellite.

## Grid and surroundings
6. Lambert azimuthal equal-area grid, centre 41 N 93 E, cells 10 x 10 km. The core box is 33 to 49 N, 72 to 114 E (cell centres). A margin of at least 150 km is carried only so that surroundings, rings and predicted areas are not cut. A patch must have its centre inside the core box.
7. Main resampling: nearest sample (nearest scan line and nearest sample in scan angle, not nearest in km). No sample within 0.95 s and 1.2 sample steps = not observed. Other choice to try: average of all samples in the cell.
8. Height of a cell = mean of the terrain cells in it. T corrected = T + 6.5 K per km x height.
9. Surroundings = 80th percentile (linear between ranks) of the corrected temperatures of all observed cells whose centres lie within 150 km, the cell itself and its patch included. At least 30 % of that disc must be observed, otherwise the cell counts as not observed.

## Usual clear temperature
10. Per October and cell: 85th percentile over all passes of that month (both orbits of 16 October 1980 included), after each pass was shifted by its overall warmth. The shift of a pass is the median of (T minus usual) over its cells that are less than 10 K below their surroundings; percentile and shift are repeated four times. The value for a pass is the percentile plus its shift. At least 6 passes per cell. Other choices to try: 75th and 95th percentile.

## Patches
11. Connected = the 8 neighbours. (Try: 4 neighbours.)
12. The coldest cell = the cell of the patch with the largest deficit against its surroundings. This one cell must be at least 30 K below the surroundings and at least 30 K below the usual clear temperature. Depth = its deficit against the surroundings.
13. Area 500 to 30,000 km2 including both ends (5 to 300 cells). Scan lines = number of different scan lines that supplied the cells; at least 3.
14. Ring = cells whose distance (centre to centre) to the nearest patch cell is 20 to 60 km. A ring cell that was not observed counts as not clear. Strict: at least 95 % clear, loose: at least 80 % clear; loose includes strict.
15. Centre = plain mean position of the cells of the patch, rounded to a cell. (Try: coldest cell.)
16. No special treatment of lakes, snow or mountains: only the rule's own conditions.

## Trials
17. A trial is one pass and one site with zenith angle at the site of at most 72 degrees and a valid sample there (scan line present). Image time = time of the scan line and sample that saw the site.
18. Winds: the two whole hours on both sides of the middle of the time from release to image (image time minus 3712.5 s), the same for all heights. If a wind or height file of one of these hours is missing: straight line between the nearest hours before and after within 3 hours, else the nearest one within 3 hours; for the height field also the nearest day. If no wind is found the trial is not evaluated and is reported.
19. Heights 5.05 to 17.95 km in steps of 0.1 km, equal weights; drift starts 1, 3, 5, 7 or 9 minutes after release, equal weights; 24 steps, midpoint method, bilinear in the horizontal, linear in height. Height = geopotential / 9.80665.
20. The normal errors are added exactly (no random numbers): 10 km, 18.6 km and 8 / 5 km (east-west / north-south) in quadrature round each end point. The full 18.6 km is used for every start delay.
21. Shift by height: my image is already corrected for the height of the ground, so a puff at height h over ground at height g is shifted by (h - g) x tan(zenith angle). (Try: the plain h x tan.)
22. Area = the cells with the highest probability that together hold 90 %. Cells outside the grid count as not observed.
23. "Observed" = cell with a valid sample at up to 75 degrees and with surroundings defined. "Clear" for the scene = not more than 12 K below the usual clear temperature of that pass. The cells of every loosely (hence also every strictly) isolated patch are set aside before the clear share is taken, for all counts alike.
24. Hit = trial with at least one strictly (or loosely) isolated patch whose centre cell is in the area. Two patches in one area are one hit.
25. "Any sky" = the same without the condition of 80 % clear; the 90 % observed stays.
26. Days for the resampling = UTC dates with at least one counted trial; 10,000 resamples, seed 1. Binomial limit = Clopper-Pearson, 95 % one-sided, with half the hits and half the trials (non-integer numbers allowed).
27. Both orbits of 16 October 1980 (9991 and 9992) are not in any count. In the list of patches they are marked as such.

## Alternatives to be tried afterwards, one at a time
75th and 95th percentile for the usual clear temperature; average instead of nearest sample; image fitted without the terrain (limb roll and mean offsets); 4 neighbours; centre = coldest cell; ring cells not observed left out of the share; plain h x tan shift; no weight on missing wind files (only trials with all wind files present).

## Changes to this file before the count (nothing had been counted yet)
- 14:40 UTC, point 4: the angle between samples is taken 0.17 % smaller than nominal, because the left-over position error after the terrain fit of all passes grew in a straight line with the scan angle (found from terrain only).
- 14:47 UTC, point 10: one pass (orbit 9923, 11 October 1980) got a shift of -26 K while all others lie between -8 and +10 K. I first took it for an overcast pass and added a condition to the shift. 14:49 UTC: the real reason is a wrong calibration of the whole file: its counts are squeezed to about 0.6 of those of the pass 104 minutes earlier over the same ground (155 becomes 86, 100 becomes 63, 30 stays 30; largest count of the orbit about 134 instead of 185 to 205). No other pass shows this. The extra condition was taken out again.
28. Orbit 9923 is therefore left out of the count and of the usual clear temperature as a damaged file. (Try: with it, as it is.)

## After the count
- 14:49 UTC: main count made once with the choices above. Nothing was changed afterwards; the main count is the first count.
- The alternatives listed above were tried between 14:50 and 15:01 UTC. Two more were added after the count: only strictly isolated patches set aside before the clear share is taken, and the whole chain on a grid shifted by half a cell (5 km east and north).
