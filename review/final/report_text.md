# Review of the text, the records and the sources

Commit 7d2c6da. Nothing FATAL: "undetermined" follows from the rules and the results. In most MAJOR points something that speaks against the claim got softer or vanished.

## Verified, MAJOR

1. **The NOAA-6 file can wrongly give "supported" (code/scorecard.py; README.md 51 says `./rebuild.sh` "works out the result").** The program drops HIRS as soon as results/test2_orbits.json exists. Tried with made-up results in a copy: if the file shows only 75 % of the area, or is rejected as "NOT USED", the verdict becomes SUPPORTED with 98 and 84 %. But Addendum 7 asks for an image that shows at least 80 %, and Addendum 6 does not use a rejected file. (Addendum 3 alone would allow the first.) If the file shows a weaker cold patch, the rules leave the moisture ratio out (96 and 77 %), the program does not. The text never says that this case, too, would be "supported". Fix the program before the file arrives, and name these cases.

2. **paper.typ 234 and README 51, "If it shows a cloud like ours", 32 and 6 %.** PREDICTIONS.md 68 and `CLOSE` in code/scorecard.py set a harder ratio for a patch that closely matches ours: 12 and 2 %. Fix: "a similar cloud: 32 and 6 %, a close match: 12 and 2 %".

3. **paper 174, "That cannot tell on which side of the limit the air was"; abstract (46) and README 25, "could not confirm".** Softer than review/humidity/report.md. After the same correction at the natural clouds our air is "nominally not dry" (77.8 against a limit of 68.4), and it reaches the limit with a chance of 71 or 58 %. The factor 1.2 comes from a method changed after results were seen. The original gives 1.30 (0.99 to 1.71). Of this the paper has only the 1.2, REVIEW U3 also the 71 and 58 %. Fix: "By this check the air is more likely above the limit than below it (58 to 71 %)", with the 1.3. Abstract: "the satellite itself points to somewhat moister air".

4. **README, introduction.** The natural cloud of the day before is gone from the whole file. At cce6d40 it was there. REVIEW 62 says it "now stands in" the README, REVIEW 13 calls it one of the two best arguments against the claim. Fix: put the sentence back.

5. **One of the 16 hits breaks the rule.** PREDICTIONS.md 80 asks for 80 % clear "outside any isolated patch". `_trials_of_pass` in code/placebo.py takes off the whole patch, also its part outside the predicted area. For orbit 5099, site S01 (28 October 1979, 04:41) it takes off 137 cells, only 63 lie inside. It gets 100 % clear, by the rule 49 % (recount: 40 %), so it does not count: 15 hits in 1,603, 0.9 %. The error works against the claim, and Test 3 stays unclear. The real scene is right (80.1 %). I could test only the three passes with raw data. Fix the program, or say it next to the smoothing (202).

6. **REVIEW 7, "Every point they raised is listed below", and paper 284, "All points and our answers are in REVIEW.md".** Not true for section 5. Missing from the recount: the years differ (8, 4 and 1 hits, by chance 8 times in 100); calibration errors below about 15 % would go unseen; 7 loosely isolated hits of 60 K or more (ours: 6). Missing from the humidity: "nominally not dry"; the 1.30; an ERA5 error of 8 % crosses the limit; seen as opaque, only 15 of the 484 clouds reach 8 km; the line list was built from theory. REVIEW 190 omits that the recount's input named ground zero and patches in orbit 9992, our orbit, and that it could reuse the first session's decoder.

7. **REVIEW, sections 1 to 4, name passages that the paper no longer has.** Line 5 covers only the odds. Gone are: the hint of moist air, with the vapour factor 2.7 (B13, S14, F16, G9); the years listed apart (S3c); how few hours the work took (F4, H22); the low values of the least favourable case in the abstract, today 57 and 32 % (S2b, and DECISIONS "the full range again"); smaller things in S3b, S11, F6, F10, F15. Fix: say so in line 5. Put back the hours and the low values.

8. **paper 202, "11 of our 16 hits are in its list"**, directly after "It finds 13 hits". Only 9 are among those 13 (REVIEW 206), and only one deep hit is in both counts. Fix: say this.

9. **Table 3, Test 3 (results/scorecard.csv).** Line 147 promises "the number that decided it". The cell shows 1.0 % and a limit of 1.8 %, which would be a pass. Fix: add "2 hits of 60 K or more, none allowed".

10. **"Nine sessions"** (REVIEW 3, paper 284, README 63 "Their full reports are in review/"). There are seven. Add the last two with answers before publishing.

## Verified, MINOR

- PREDICTIONS.md 256 promises the value with 0.1 wherever the central probability is given. The 32 % lacks it (11 %).
- PREDICTIONS.md 196 promises the rate of NOAA-6 by itself. No text gives it (2 hits in 722).
- paper 208 is silent on a loosely isolated natural cloud deeper than ours: 1 October 1980, orbit 9784, 75 K, 4,900 km², ring 92 % clear.
- paper 204: 70 K is the view from above. Under our slant it was 52 K (only in Fig. 5d).
- Abstract, README 27, "almost as cold as ours": they read 236 and 237 K, ours 229.5 K. Only the contrast is close.
- Abstract, "older balloon data": an earlier look at balloons that ERA5 also contains.
- paper 115, README 61, "carry the time": only the date.
- paper 141, "All ratios were fixed beforehand": the 2.5 was measured later.
- paper 109, REVIEW 11, "every test again": only Tests 1, 2 and 4.
- paper 174, balloons "at most 69 %": from a station 757 km away. The nearest three have at most 62 %.
- "Natural ice clouds" (abstract, README 25): the height of the 484 is unknown.
- paper 61: both checkers of the Apollo 8 pictures used AI.
- Fig. 4, caption: say "the thick black ring". The many thin ones are HIRS views.
- data/README.md does not describe `passes.json`, `sites.csv`, `thir_files.tsv`.
- Both reports of section 5 quote a private note. The recount's says it asks for a named person to be listed. The author should decide.
- Hard for a non-specialist: "K", "half as deep", "humidity over ice", "hPa", "sigma", "toward 103 degrees".

## Only suspected

- Orbit 4781, site S17 may break the rule as in point 5 (recount: 73 % clear).

## Checked and right

- Full rebuild in a copy: 99,449 values agree, exit code 0.
- Table 2 against Git and the push list. The programs of Test 3 did not change before the run.
- The odds of that time, section 5 as far as it goes, the last 15 rows of DECISIONS.md apart from point 7.
- UNSCEAR, The Space Review, the Japanese film note, CEDA's terms.
- All 10 pages: nothing cut off.
- 1,008 stored file versions, 42 commits, PDF properties: no email, key or private path.
- No dashes, arrows, italics or advertising.

## Not checked

Both UPI stories (the site refused, 403), most other sources, GitHub's push times, other systems, Test 3 and the odds beyond these points.

My start-up text held a line from the author's notes [quotation left out before publication. It says that this project exists, that its verdict was undetermined and that it waited for a file.] and a folder named after the project. Neither was used.
