# Choices for part 2, written before any result of part 2 was looked at (part 1 was finished first)

## 2a
- Base case = part 1: grid points within 75 km (great circle, 6371 km), pressure levels whose own geopotential height lies in 8-11 km, highest value, nearest whole hour, cloud top 9.5 km, 20th percentile (numpy, linear) of the clouds.
- One change at a time, applied to clouds, clear rows and point of interest alike, except the top height (8, 10.5, 12 km), which is changed only for the point of interest (its true place, and the height where its path starts).
- Class of the point of interest: "dry" if all five values (there at the nearest hour; path at 04, 05, 06, 07 UTC) are below the limit, otherwise "not dry". Ratio = ratio of the class into which it falls; the dry ratio is listed as well.
- Hour before / after: same places, fields of the hour one earlier / later. Only rows whose hour exists in the input can be used. If that is only a small part of the clouds, no new limit is computed, and only the point of interest is shifted against the old limit.

## 2b
Satellite
- Own reader of the tape files. Temperature from the table in each file's header (index = count). Positions as in the file (block position, straight interpolation). View angle at the ground from the angle at the Earth's centre between sample and sub-satellite point (height 955 km), checked against view_angle in places.csv.
- 6.7 um sample j sits between 11.5 um samples 2j and 2j+1 (0-based) by the order inside the block; I test the offset by correlating the channels.
- A 6.7 um sample is "clear" if in its field (5 samples x 7 scans of 11.5 um) every 11.5 um value is at least T_air - 5 K, T_air = ERA5 air temperature at the height of the ground (terrain.npz), and the spread (max - min) of 11.5 um minus T_air is at most 10 K. Checks: limits 0 K and -10 K.
- Around the point of interest: 6.7 um samples 100 to 300 km from its position on the ground, view angle 65 to 74 degrees, clear.
- Reference: clear rows of places.csv in the other passes, one place each, clear samples within 40 km, view angle below 74 degrees. Aim: at least 300 places, every pass in turn.
Radiative transfer
- rt67.py needs a line list and model atmospheres that are not in the input folder. I do not download files. I build my own absorption model for the water vapour band at 6.3 um and use the spectral response of the channel from the supplied programs / the guide. Slant path: every ERA5 level is taken where the line of sight crosses it.
- ERA5 fields: nearest whole hour, as in the measure. For the point of interest also interpolated to 06:34.
Taking out the general error
- d = measured minus computed. For the reference: straight-line fit of d against 1/cos(view angle) and computed temperature (robust). Anomaly of a region = its mean d minus the fit at the same angle and temperature.
- Sensitivity from the same model: change of the computed temperature when q between 7 and 11 km is multiplied by a factor (also: q in the whole column). Factor = exp(anomaly / sensitivity).
- Uncertainty: spread of the same regional mean (clear samples 100 to 300 km around a place, 65-74 degrees) at other places and passes; not the scatter of single samples.
Same comparison at clouds and clear rows
- For each cloud and clear row: clear samples 100 to 300 km around it in its own pass, within 6 degrees of its view angle where there are enough (at least 5), else no factor (left at 1 and counted). M x factor, new limit, new class, new ratio.
- Decision: "cannot answer" if the class of the point of interest changes inside the 5-95 % range of its factor.

## 2c
- Share of clouds with M at or below M at the true place of the point of interest (like with like), and, more generous, at or below the highest of its five values. Interval from resampling whole passes.

## Added 06:42, after the technical tests and before any comparison of measured and computed temperatures
- Channel offset test (offs.py): 6.7 um sample j sees the place of 11.5 um sample 2j - 2.3 ... 2j - 1.6 (0-based, from the start to the end of the scan), not 2j + 0.5. I use the measured offset for place, view angle and clear test.
- To cut noise (one count = 0.6 K) I average the clear 6.7 um values of 6 successive scans at one sample number ("cell", about 48 km along the track; at least 4 of 6 clear) and compute one temperature per cell. All j above 55 degrees, every 2nd at 30-55, every 4th below 30.
- Surface below the path: black body at the measured 11.5 um temperature. Nearest ERA5 hour that is in the input.
- Orbit 9991 (104 min earlier) sees the same region at a steep angle. It is used as an extra check of the region, with ERA5 at 05 UTC.

## Changed after seeing results of 2b (06:52) - so not blind
- Reference places: cells within 75 km instead of 40 km of the clear rows, because cells are 50-80 km apart.
- The first version of my line strengths (rigid rotor) gave measured minus computed = -5.6 K. A comparison with published band parameters showed that the rotation-vibration effect was missing. With it (from theory, not tuned to the satellite) the general error is -2.0 K. The anomaly of the region is the same in both versions (-1.08 and -1.13 K).
- The two edges of the scan have different general errors (start of the scan, where the point lies, about 1.9 K colder than the end). The general error is therefore now a smooth function of the signed view angle (own nodes on both sides) and of the computed temperature, from all clear cells of the other passes with equal weight per pass. Results of the original rule (both edges together) are kept and reported.
- Not written down beforehand: ground above 3500 m is left out of 2b (the channel starts to see the ground there); the point's ring uses only the start of the scan.
- Orbit 9991 cannot serve as the extra check: its file covers the area only from 04:54:25 UTC, nearest sample 1400 km from the point.
- Extra looks that were not planned: least height of the listed clouds (tops.py), how well a ring stands for its middle (extra.py), clouds with a clear 6.7 um dip (extra.py).
- highclouds.py (measure with only the clouds that show a 6.7 um dip) was also not planned.
- The published band parameters used to test my line strengths (Rodgers and Walshaw 1966) are from memory; a web search did not confirm the numbers. The satellite result does not depend on them (part2b_final_v0.json uses the first line strengths).
