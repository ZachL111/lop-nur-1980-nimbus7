# Review one: satellite, weather, statistics and code

(Report of a separate Claude session, as it was handed in on 24 December 2026. Only the paths of folders on the author's computer were taken out. Our answers are in [REVIEW.md](../../REVIEW.md).)

## Result

No FATAL point. I could not break the verdict: "undetermined" is right. None of my corrections to the data moves a test into another category. (By the letter of the rules Test 2 is a separate matter, see point 9.)

The numbers around it are not right. 95 % and 69 % should not stand in the abstract and the README, and the repository holds evidence against the claim that the paper does not report. My own value is about 75 %, and anything from about 30 to 97 % can be defended.

There are 10 MAJOR and 6 MINOR points. I recomputed or read everything myself unless a point says "my inference" or "not verified". Line numbers (L) refer to `paper/paper.typ` unless another file is named.

## MAJOR

### 1. A natural cloud took almost the same path at the same hour on the day before, and the paper does not say so

- **Where:** L91 ("that place shows nothing of the kind, though on the 15th there was scattered cloud") and Fig. 2.
- **What is wrong:** On 15 October a natural cloud lay 63 km from ground zero at 04:32 UTC. At 06:15 UTC a natural cloud lay 41 km from where the candidate appeared on the 16th, on the same bearing from ground zero (111 degrees). With parallax removed the distance is about 45 to 55 km.
- **How I know:** I ran the repository's own `patches.find()` on its own cut-outs (`data/derived/site_views.npz`).
  - 04:32: 40.24 N 90.05 E, 5,000 km², 30.5 K deep, ring 86 % clear.
  - 06:15: 40.01 N 91.94 E, 5,000 km², 35.6 K deep, ring 92 % clear.
  - Both count as loosely isolated. With parallax removed, the step between them (136 km east, 28 km south in 103 minutes) matches that day's ERA5 wind at 8 km to within 7 km. So it is very probably one cloud drifting with the wind. That it is one cloud is my inference.
  - With the winds of the 15th, the 06:15 patch lies inside the 90 % area of a test imagined at ground zero.
- **In fairness:** it is half as deep as the candidate and not strictly isolated. By my estimate only 64 to 73 % of the area was clear, so it would not count as a trial.
- **Fix:** give these numbers at L91, in the caption of Fig. 2 and under "Other explanations".

### 2. The 95 % and 69 % are not supported

- **Where:** L41, L210, L226, L252, Table 4, README L13 to L15, `code/verdict.py`.
- **a) A known conflict is left out.** L148 says the mismatch of wind and temperature "counts against the claim", but it is not in the odds. I put position and temperature into one likelihood with the paper's 225 ± 1 K. The ratio is then 23 instead of 76, so 95 becomes 86 % and 69 becomes 40 %. At the corrected positions of point 5 it is 57 to 75 % and 13 to 26 %. The penalty disappears only if the temperature range is widened as in point 4.
- **b) "Least favourable" is not the least favourable.** `results/verdict.json` itself holds 49 % for loose isolation with the least favourable values. L226 reports only the 85 %. The same formula with other defensible inputs:

| Chance still visible | Natural rate | Probability |
|---|---|---|
| 0.3 | 1.2 %, strict (paper, central) | 95 % |
| 0.1 | 2.7 %, strict, upper limit (paper, least) | 69 % |
| 0.3 | 5.0 %, loose (see point 11) | 82 % |
| 0.1 | 5.0 %, loose | 55 % |
| 0.1 | 6.2 %, loose, upper limit | 49 % |
| 0.05 | 1.2 %, strict | 71 % |
| 0.05 | 5.0 %, loose | 36 % |
| 0.1 | 5.0 %, loose, and the air was moist | 30 % |

- **c) An unmeasured number decides.** At the stand-in rate, with moisture left out, the central value reaches 90 %, the mark for SUPPORTED, for any "visible" of 16 % or more. The paper assumes 30 % and says that nobody has measured it (L251).
- **d) Dividing by four (L252) has no basis.** The three other looks are evidence about "visible" and should lower that number instead.
- **Fix:** put no single number in the abstract and README. Give the range and say what it hangs on. Before the THIR files are opened, write an addendum that puts the wind and temperature agreement into the odds and says what SUPPORTED needs while "visible" is unmeasured.

### 3. The stand-in for Test 3 is presented too kindly

- **Where:** L186 to L192, Fig. 5a, README L21.
- **a) It would not pass.** One natural hit is 63.5 K deep, and PASS needs none of 60 K or more (PREDICTIONS L84). So it is UNCLEAR by the paper's own rule. DECISIONS L41 says so, the paper does not. Fig. 5a puts the result in a zone labelled "pass" (`code/figures.py` L207).
- **b) THIR shows more natural patches than the stand-in, not fewer.** L190 says that at THIR's resolution the rate is 0.9 %. The authors' own THIR count says otherwise: 12 strict and 79 loose natural patches in seven passes (PREDICTIONS L14, DECISIONS L15). The paper never mentions it. Patches per million km²:

| | Strict | Loose |
|---|---|---|
| THIR, seven passes, if each had covered the whole grid (a lower limit) | 0.29 | 1.94 |
| Stand-in, sharp | 0.18 | 1.62 |
| Stand-in, blurred to THIR | 0.085 | 0.66 |

  - None of 64 four-day windows of the blurred stand-in is as dense as THIR.
  - I could recount one THIR pass, orbit 9992. It has 10 loose natural patches in 2.88 million km², or 3.5 per million. The highest of 168 blurred stand-in passes is 2.5.
  - So I expect the real Test 3 to give about 2 to 4 %, not 0.9 %.
  - Caveats: the blur of 14 by 42 km fits only the edge of a THIR scan. My recount leaves out the finder's comparison with the usual temperature of the month, and theirs may too. The 12 and 79 are quoted, not verified, because those raw files are not in the repository. The blind session's 12 patches in 23.3 million km² would give about 1.1 %.
- **c) The two years disagree.** 7 of 335 in 1979 against 1 of 343 in 1981 (Fisher p = 0.036); strict patches 39 against 13 (p = 0.00001). The 2.7 % limit ignores this. 1979 alone has a limit of 5.0 %.
- **d) The weather of the week matters (exploratory, small numbers).** After a cloudy day, as here, look-alikes are commoner: 4 of 214 against 3 of 826 in all four sets (p = 0.04).
- **e) "We hold only the two" THIR files (L186)** contradicts Fig. 2 and `data/manifest/thir_other_days.csv`, which lists five more.
- **Fix:** say UNCLEAR in the text and in Fig. 5a, report the THIR counts, widen the limit for the scatter between years, correct L186.

### 4. The error bar on the cloud temperature, and so on the height, is too small

- **Where:** L41, L91, L148, L249, L250, `code/observe.py` L40 to L76.
- **What is wrong:** 223 to 227 K, or 9.2 to 9.9 km, is given as the range. The method has errors of several kelvin that it does not include. It averages the 11.5 µm channel over 3 samples of one scan line, while the 6.7 µm view is 20 mrad wide and covers neighbouring lines. It also ignores water vapour.
- **How I know:**
  - I sent synthetic clouds of known temperature through their function. With a sharp 20 mrad view, 225 K comes out as 226.4 and 219 K as 221.3. With a bell-shaped view, 225 K gives 228.7 and 219 K gives 225.0. The "95 % range" misses the truth in all 12 cases I ran.
  - The blind session averaged correctly. It gets 223.4 K without vapour and 225.6 K with it. So the agreement at 225 K is two opposite errors cancelling. The docstring at L43 ("the true cloud can only be colder") has the vapour effect the wrong way round.
  - The blind session's one-sigma height range (9.9 to 11.2 km in its October atmosphere) is 223.3 to 227.8 K. That is as wide as the paper's 95 % range.
  - A refit with view sizes that I fitted to the orbit's other cold clouds gives mostly 215 to 222 K before vapour. The view size is moderately certain only.
- **Consequence:** about 221 ± 4 K, or roughly 9.5 to 12 km in ERA5. Most of the "height puzzle" then disappears. Here the paper is unfair to its own claim.
- **Fix:** average over the full view, include vapour, vary the view size, and carry the wider range into L91, L148, L249 and L250.

### 5. The cloud is still placed too far west, by about 5 to 13 km

- **Where:** `code/scene.py` L87 to L118 (`positions`), used by `register`; L88, L91, README L3.
- **What is wrong:** The file holds computed positions only for blocks 3 to 7, 11, 15, 19, 23 and so on (counted from 0). Those between are straight-line interpolations. The program treats all as true. They are off by up to 20 km, one full sample, at blocks 8 to 10, and by up to 9.5 km at blocks 12 to 14. The cloud itself lies in correct blocks, but the fit to the terrain uses the wrong ones. DECISIONS L9 repairs this effect inside a block, not between blocks.
- **How I know:** the second differences of the stored longitudes are zero at exactly those blocks. Centre of the cloud in the image, and distance from ground zero for a 9.5 km top:

| Estimate | East of ground zero, in the image | True distance |
|---|---|---|
| Paper | 161 km | 145 km |
| Blind session (fits an orbit to computed blocks only, `fit_file_orbit.py` L11) | 167 km | 150 km |
| The paper's own fit with repaired blocks | 171 km | 155 km |
| My own scan geometry | 172 to 177 km | about 157 km |

  - With repaired blocks, all five choices of ground that I tried (four of them the paper's) move the cloud east, by 2 to 14 km.
  - Against this: a fit to terrain at the cloud's own scan angles only gives 164 to 165 km east and 7 to 9 km farther south.
- **Effect:** at 11 km the wind misses by 1.4 to 1.6 sigma instead of 1.2, at 9.5 km by 2.8 to 3.1 instead of 2.5. Test 2 sees about 74 % of its area instead of 78 % (at my place). The strip share stays at 9.3 %. No category changes.
- **Fix:** repair the blocks, rerun everything, and give the uncertainty as about 10 km instead of "up to 7 km more".

### 6. "We see nothing where the wind at 12 to 16 km would have carried debris" is wrong

- **Where:** L249.
- **How I know:** with parallax, their own end points for 12, 15, 16 and 17 km appear in the image at 192, 206, 192 and 178 km east and 65 to 74 km south of ground zero. The coldest sample (229.5 K) is at 179 km east, 63 km south. For 13 and 14 km there are samples of 257 K within one sigma. The cloud spans 93 to 232 km east. L241 says the opposite of L249 ("They can, at 10.5 to 12 km").
- **What follows:** "we probably see its lower part, or the ice that formed there, and not its top" does not follow either. Debris spread evenly from 9 to 14 km would have its centre 1.0 sigma from the cloud, in air of 219 K on average. A single height is the wrong model for a cloud in sheared wind.
- **Fix:** delete the sentence. The correct argument is that a thick cloud at 12 to 16 km should look like 211 to 217 K, and this one does not clearly do so. Compare the image with a sheared column.

### 7. A public source that could probably settle the question is not mentioned: the Japanese weather satellite GMS-1

- **Where:** missing from the paper, README and data list. `data/records/searches.csv` shows searches for reports and pictures only.
- **What it is:** GMS-1 stood at 140 E and saw ground zero at 69 degrees from vertical. Japan's Meteorological Satellite Center scanned the original films: infrared every 3 hours from 1 April 1978 to 1 March 1981, and visible light in daytime.
- **Why it matters:** for 16 October 1980 there should be images at about 02:38 UTC (112 minutes before the test), 05:38 (68 minutes after, also in visible light) and 08:38. The first can fill the gap in Test 2, and PREDICTIONS L70 allows it. The second would show the cloud, or its absence, one hour after the shot. The view is from the opposite side, so the parallax also gives a height without using temperature.
- **How I know:** Technical Note 53 (2009), https://www.data.jma.go.jp/mscweb/technotes/msctechrep53-3.pdf. The note gives a temperature error of 4.4 K for the scanned infrared films, and frames of 1 and 15 October 1980 are among those it tested. I computed the view angle, the pixel size there (about 5.5 by 15 km) and the times. The centre's online archive starts only in March 1981 (https://www.data.jma.go.jp/mscweb/en/product/library_data.html), so the scans must be requested. That the frames of this day survive is not verified.
- **Fix:** request 15 to 17 October, write the rules first, and name the source in the paper now.

### 8. The paper does not say what was known before the rules were written

- **Where:** L41, L101, L116, L146, README L42. I searched the text for it.
- **What is missing:**
  - Balloon winds had already carried 9.3 km air to 146 km at bearing 121 degrees. PREDICTIONS L15 says a good wind fit "is expected and earns nothing". The abstract presents the fit as a result of a test fixed in advance.
  - Strict isolation was made the main definition after counting 12 strict against 79 loose patches, and because the candidate has it (PREDICTIONS L14 and L33).
  - The rules for HIRS and version 7 were written when about half of the area had already been seen clear (PREDICTIONS L156).
- **Fix:** three sentences in "Rules first, data second", and "as expected from balloon winds" in the abstract.

### 9. By the letter of the rules Test 2 is a FAIL, and the abstract and README do not say so

- **Where:** L41, README L20.
- **How I know:** Addendum 5 (PREDICTIONS L225) keeps the HIRS rule if AVHRR shows less than 80 %. It shows 78.3 %. Addendum 3 (L177) says the worse result counts. HIRS as written gives FAIL, and then 28 % and 4 % (Table 4).
- **My view:** the FAIL is physically meaningless, because those views are 284 to 287 K, and L176 explains it honestly. But a reader of the README or abstract never learns of it. It also matters later: a failed test blocks SUPPORTED and CONFIRMED.
- **Fix:** one sentence in both places. Settle which HIRS rule governs before the THIR files are opened.

### 10. "It fits best at a height of 11 km" is the edge of the window, not the best fit

- **Where:** L41, L146, L250.
- **How I know:** in `results/test1_wind.json`, 11.5 km gives 1.00 sigma against 1.19 at 11 km, and over 5 to 18 km the best is 18 km with 0.18. The rule looked only from 8 to 11 km. `code/summary.py` L55 also cuts "10.5 to 12 km" (L241) to a window of 8 to 14 km.
- **Fix:** say "of the heights the rule allows, the highest fits best; 11.5 km fits better". The gap to the temperature height is then 2 km, not 1.5.

## MINOR

**11. The loose rate is 5.0 %, not 4.0 %** (L188, L226, Fig. 5). PREDICTIONS L80 leaves "any isolated patch" out of the clearness test, but `code/placebo.py` L175 leaves out only strict ones. Done as written it is 34 of 685, and 85 % becomes 82 %. Also unsaid: 6 of these 34 hits are 60 K or deeper, and the deepest, 77.7 K, is deeper than the candidate. Fix the line and the numbers.

**12. "No result changed its category" (L97) is not true for version 7.** The first position gives PASS (84.8 %), the corrected one UNCLEAR (78.3 %). L172 and DECISIONS L38 say so. Correct L97.

**13. Test 2 is worded too strongly** (L164, L170). "A natural cloud should have been there before": the rule itself gives this a chance of 0.50 (PREDICTIONS L67). The spot where the cloud sits at 06:34 was clear at 01:17 (276 to 278 K) and not seen at all at 02:57, so a cloud that formed there later is not excluded. The "greatest contrast" of 8 K is for 02:57 only; at 01:17 it is 13.2 K. Say all three.

**14. The image already says something about moisture, and the paper does not report it.** README L19 says moisture "has not been looked at yet". The blind session had to multiply the vapour of a standard October atmosphere by 2.7 (`review/blind/report.md` L236), which is in neither the paper nor REVIEW.md. My rough reading of the 6.7 µm channel (Soden and Bretherton's relation, coefficients from memory) gives a humidity index of 37 % around the cloud. The median is 34 % at the same view angle and 26 % over all clear ground from 30 to 50 N, 70 to 110 E. That does not look "too dry for cirrus", the case that would lift the paper's number to 99 %. The "moist" case gives 87 % and 44 %. Report it.

**15. The PASS of Test 5 bends its own rule** (L202, README L23). The rule wants the place within 50 km (PREDICTIONS L103), and the ISC place is 72 km away. DECISIONS L39 admits this, the results section does not. The heights rest on one news story without a named source. Add one sentence.

**16. "Alone in a clear sky"** (L41, README L3). The same image holds natural cloud of 237 K about 330 km away and of 229.5 K, as cold as the candidate, about 445 km to the south-east. Say so.

## My probability: about 75 % (3 to 1)

"Undetermined" is right.

I drew the uncertain inputs at random instead of fixing them:

- chance still visible: 3 to 50 %
- natural rate: 1.2 %, times 1 to 3 for THIR, times 1 to 7.5 for the choice of definition and the weather of that week
- cloud temperature: 216 to 226 K, each ± 3 to 4 K
- place: between the paper's and mine
- strip: factor 0.3 to 1
- clear image before the test: factor 1 to 2
- depth and clean surroundings: factor 1 to 3

| Version | Mean |
|---|---|
| As above (5 to 95 % of draws: 32 to 98 %) | 76 % |
| No credit for depth and clean surroundings | 67 % |
| Sceptic: visible 1 to 20 %, no such credit | 48 % |
| Friend: visible 10 to 60 %, stand-in rate as it is | 98 % |
| The paper's 225 ± 1 K taken literally, no such credit, no extra factor for the weather | 35 % |

## The strongest argument against the claim

**Nature did almost the same thing the day before.** A natural cloud of similar size crossed the same ground in the same hours, carried by the wind (point 1). The paper does not make this argument.

**Nothing excludes a second one.** No image in the paper shows the place where the candidate appears between 01:17 and 06:34. The paper does not say this either.

**The paper's own two heights disagree.** Air from the height that the temperature gives misses the cloud by 2.5 sigma, or 2.8 to 3.1 at the corrected place. The paper says this in one paragraph and leaves it out of the odds. If its temperature range were right, its own method would give 86 % and 40 %, not 95 and 69.

## Where the paper is unfair to its own claim

- Points 4 and 6.
- The odds give no credit for the clear image before the test, although 99 % of the possible paths were seen clear. My own back trajectories give 99 % as well, with nothing colder than 272 K.
- None of the 8 natural hits has a fully clear ring, and only 1 of 678 trials gives a patch like the candidate in size, depth and isolation.

## Checked and found correct

- **Rebuild:** exit code 0 in 132 s, 55,750 values and 145 numbers in the text agree, 10 pages.
- **Decoding, with my own reader:** coldest sample 229.45 K, scan 3048, sample 22, 06:34:15 UTC, 7,425 s after the shot, 23 samples below 285 K, data gap 04:08 to 04:54.
- **Geometry:** the clock rule, the sample size of 14 by 43 km, the view angle of 70 degrees and the parallax of 2.8 km per km.
- **Wind:** my own trajectory program reproduces the sigma of every height from 8 to 18 km to within 0.02.
- **Stand-in:** my own trial loop gives 8 of 678 and 27 of 678.
- **Odds:** the arithmetic gives 95.1 % and 69.1 %.
- **Area:** the cloud lies inside its own 90 % area at both positions.
- **Test 4:** 8.8 against a noise of 6.3 Dobson units, neutral.
- **PREDICTIONS.md:** only ever added to, no line deleted.

## Suspected, but fine

- Instrument fault: no, eight scan lines and both channels.
- One natural cloud counted twice among the hits: no, 8 separate clouds.
- Look-alike rate depends on view angle: no sign of it, but only 3 trials lie above 65 degrees and the candidate is at 70.
- Stand-in program changed after its data were opened: true, but a genuine repair. The shared grid lookup was corrected at 09:25:44 UTC (commit 6870cd2), after the files were opened at 09:00:17 and before the result at 09:47. No rule changed. One sentence should say that DECISIONS L35 also concerns the stand-in.
- Blind session shares the position error of point 5: no, it avoided it.
- Strip computed with the parallax of the cloud instead of ground zero: true, but harmless (8.6 to 9.1 % in my run, same category).
- Cloud formed by wind over the nearby mountains: unlikely. At ridge height ERA5 has only 1 to 7 m/s.

## Limits of this review

- I did not open ERA5's humidity at the cloud for 16 October, so the authors' moisture test stays blind.
- I could check the other THIR days only through the cut-outs in the repository.
- History, references and packaging were left to the second reviewer.
- Nothing in the clone was changed. My programs are in a working folder (not part of this repository).
