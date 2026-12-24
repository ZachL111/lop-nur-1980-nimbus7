# Science review of commit 7d2c6da

**Short answer.** No FATAL finding. "Undetermined" follows from the rules as fixed, and the abstract does not mislead about it. 2 MAJOR and 10 MINOR points. None changes a mark or the verdict. Correcting M1 moves the numbers by about one point, in favour of the claim.

## Verified findings

**M1. MAJOR. Test 3 does not apply its own rule for a clear scene.** `code/placebo.py` 176–180; paper lines 46, 200–210; README 27.
The rule (PREDICTIONS.md 80) asks that 80 % of what was observed, "outside any isolated patch, was clear". The program takes off the whole area of the patch, also the part outside the predicted area.
- Computed from your excerpt of orbit 5099 (site S01, 28 Oct 1979, 04:41): 132 cells, 34 clear, 98 cloudy, only 63 of these belong to the patch. By the words 49 % is clear. The program says 100 % and counts a trial and a hit. Your own recount has 40 % and does not count it (`review/recount/trials.csv` 657).
- The other 15 hits stay (estimated from the kept grids). So: 15 hits in about 1,603, 0.9 %, limit 1.7 %, odds 98/85 and 33/7 %. Both hits above 60 K stay, so still UNCLEAR. Beyond 60 degrees 4 hits, not 5. Loose: 56 to 59, not 60.
- The real scene has 121 clear cells of 152 = 79.6 %, not 80.1 % (without smoothing 81 %, not 85 %). So "only just counts as clear" (210) is wrong by the words of the rule.

Smallest change: take off only patch cells inside the area, run again, correct the numbers, log it. This also removes a double count: orbits 5099 and 5100 show the same cloud, so the 16 hits are 15 clouds.

**M2. MAJOR. "If it shows a cloud like ours there, the probability is 32 % and 6 %."** Paper 234; README 51; `verdict.json`, `a_cold_cloud`.
For a patch that closely matches ours, PREDICTIONS.md 68 fixes the ratio 0.003/0.50, not 0.01/0.50. Computed: **12 % and 2 %**. 32 and 6 % hold only for a merely "similar" patch. `test2_orbits.py` and `scorecard.py` know the close match, this forecast does not. Correct it before anyone opens the file: "32 and 6 %, or 12 and 2 % if it matches ours closely".

**m1. MINOR. The satellite's own water vapour leans against the claim; the paper only says it "cannot tell"** (174). `review/humidity/report.md` 40: with the same correction the limit drops to 68 % and the highest value on the path rises to 78 %, so nominally moist, with a chance of 71 or 58 %. A reader who multiplies 60 % by 1.2 will think "still dry". With the 246 surely high clouds alone the chance is 46 or 18 % (`results/humidity_check.json`). The paper gives neither. Add one sentence with both.

**m2. MINOR. "The same is true for 19 % of the natural ones"** (174) should be 23 % (110 of 484). `code/summary.py` 162 compares cloud cover rounded to 0.008 with our unrounded 0.0078, so 18 clouds with exactly our value drop out.

**m3. MINOR. The look-alike** (204). "Stood alone": at 06:24 ten other cold groups (15 K, 300 km² or more) lie within 150 km of its edge, the nearest at 71 km and 44 K deep. Our cloud has none within 200 km. And 70 K with 10,200 km² is the view from above. Under "the same slanted view as our cloud" it was 52 K (only Figure 5d says so) and 13,700 km². Both slips work against the claim. Write "stood apart from the large cloud fields" and add the 52 K.

**m4. MINOR. The NOAA-6 file "could settle most of it"** (46; README 49). By your own ratios a cloud there leaves 12 to 32 %, and a clear image only moves 98 to 99 % (factor 1.9). The assumed 0.3, the moisture and the hours after 02:57 stay open. Write "could change the verdict".

**m5. MINOR. The balloons' "at most 69 %"** (174) carries no warning. All 39 readings were taken at −41 to −56 °C (computed). ECMWF's forecast system uses no humidity from non-Vaisala balloons beyond −40 °C or 300 hPa ([report of 2018, PDF pages 6 and 8](https://www.ecmwf.int/sites/default/files/elibrary/2018/18501-radiosonde-assimilation-experiments-vaisala.pdf)). Say so.

**m6. MINOR.** PREDICTIONS.md never defines "clear" for a scene. The program uses at most 12 K below the month's 85th percentile, shifted by the warmth of the pass. Neither the paper nor DECISIONS.md says it. Add one sentence.

**m7. MINOR.** PREDICTIONS.md 256 promises the value for visibility 0.1 "wherever the central probability is given". It is missing beside 32 % (11 %) and 99 % (97 %).

**m8. MINOR.** "Depth" (208): three loosely isolated natural patches are deeper than ours (96, 76, 75 K; orbits 9853, 14828, 9784). Only Figure 5b shows them. Say it.

**m9. MINOR.** Paper 164: from 10.5 km, the height of the best cloud temperature, the wind misses by 48 km or 2.1 sigma, just outside the limit (`results/summary.json`). Say it.

**m10. MINOR.** README 16: "the second row is closer to what we think" steers the reader to 98 % under the heading "undetermined". Delete it.

## Suspicions, not verified

- Both hits above 60 K lie 22 km apart (38.7 N, 79.4 E), in different years, at one of 21 sites, downwind of the Pamir. Mountains may often make such clouds there. But your recount has deep hits at two other sites. At ground zero itself I count 0 hits in 103 (loose 4), which the paper could add.
- ERA5's humidity at 8 to 11 km in 1980 probably rests on the model and coarse sounders. Limitations do not mention it.

## Checked and right

- **Test 3**, own program and random draws, from the kept grids and patch list, with your clear-scene formula: 1,603 trials, 16 hits, 1.0 %, limit 1.8 %, two hits above 60 K; loose 60 of 1,625, limit 5.0 %; years 8/558, 5/565, 3/480; beyond 60 degrees 5 of 395; without smoothing 15 of 1,607. All other conditions are coded as written. Smoothing and orbit 9923 are disclosed.
- A cloudy day before does not raise the rate: 3 hits in 372 trials, against 8 in 1,054 after a clear day.
- **Moisture**: limit 73.8 %, ratio 2.50, 59.5 % at the cloud, at most 68.2 % on the path. "Drier than at most natural ice clouds" is fair. With strict patches alone the ratio is 2.1 (98/83 %).
- **Odds**: 32/6, 98/84, all rows of Table 4, 78/32, 99/88 (for the place row I took over your ratio 2.42). No double counting. 98 % is not oversold: the warning follows at once. Three choices together (loose, moist, divided by four) would give 49/16 %.
- **HIRS**: the 27 K behind the corrected limit stood in Addendum 3 before the data.
- **Order**: PREDICTIONS.md only grew. Addendum 7 pushed 11:28:34, files opened 14:18:05, limit pushed 14:25:41, humidity opened 14:26:03. The programs of Test 3 did not change after Addendum 7. Opening times are your own record, as the paper says.
- **Day before**: described fairly.

## Rebuild

`./rebuild.sh` in my copy: exit code 0. Last lines: "411 computed numbers compared, 0 mismatches; … 0 problems", "99449 values compared, all agree", "finished in 190 s, exit code 0".

## Not checked

Whole THIR files (login needed), ERA5 originals, position fit, cloud temperature, HIRS and TOMS programs in depth, the second estimate for Test 3, sources of Test 5, references.

Start-up text that told me about the project, not used: the name of my working folder (lop-nur-1980-nimbus7) and a line from the author's notes [quotation left out before publication. It says that this project exists, that its verdict was undetermined and that it waited for a file.].
