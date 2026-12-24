# Third review: what is still wrong

Checked: a fresh clone, newest commit 55c39f4. Nothing tracked was changed. "P" is `paper/paper.typ`, "L" a line. Findings 1 to 15 are verified. Suspicions stand apart.

**In short: 0 FATAL, 8 MAJOR, 7 MINOR.** The computing is sound: the rebuild works, my own odds agree, and the sources I opened say what the paper says. What is wrong are mostly sentences in which the work describes itself: what was fixed beforehand, what was checked, who did it. Hostile readers look there first. Better words, two table rows and one run of an existing program would put all MAJOR points right.

## 1. Verified findings

### MAJOR

**1. The 95 % is not "by the fixed rules".**
- Place: P L44, L225, L232 (Table 4, row 1); README L13; REVIEW L5, L63; DECISIONS L78.
- Wrong: By the rules as they were fixed, Test 2 is a FAIL. NOAA-6 shows 74 % of the area, less than 80 %, so HIRS counts and the worse result decides (PREDICTIONS L177, L225). By its written rule HIRS fails. That gives 28 and 4 %. The 95 and 69 % need a HIRS limit that was corrected after its data had been opened. P L188 and DECISIONS L68 ("We corrected that rule after seeing its data") say so. REVIEW L5 says the opposite: "No rule was changed after its data had been opened." The abstract does give the 28 %, but the label is on the wrong row.
- How I know: my own arithmetic from PREDICTIONS.md gives 95.1 and 69.1 % with UNCLEAR, 28.2 and 4.3 % with FAIL.
- Fix: Call 28/4 % "our rules exactly as fixed" and 95/69 % "with the HIRS limit corrected after we had seen its data", everywhere, and correct REVIEW L5.

**2. README: "We have not seen any of them" is not true.**
- Place: README L46, L52; REVIEW L68 (S3e, "Fixed").
- Wrong: The README says this about the NASA images, and "Our rules for all three were fixed before we saw any of these data". But 8 of the 155 files were known before the rules, 2 as a whole and 6 in part (P L196). Natural patches had been counted in seven of these passes before strict isolation became the main rule (P L126). README L28 itself says that 147 were never opened.
- How I know: I compared the lines.
- Fix: Write "147 of the 155 files have never been opened; the other 8 were known before we wrote the rules".

**3. The list of checked references is old, and three places say that it is new.**
- Place: `paper/references_checked.csv`; REVIEW L111 (H15, "Fixed"); DECISIONS L75; README L58.
- Wrong: The file was last changed in commit 28b0c41, before the hostile reviews. It has 34 rows, the paper has 43 references. Eleven are missing, among them Wright, Reed, Wang, Panda and the Japanese note. Two listed ones are no longer cited. The column that says "whether the page itself was opened" does not exist. Thirteen links that refused the program (403 or 503) still say "good", with nothing on whether anybody opened the page. Only the program `tools/check_refs.py` was rewritten.
- How I know: I compared the file with `refs.typ` and the Git log.
- Fix: Run `tools/check_refs.py` and commit its output, or take the three statements back.

**4. The reader learns late that an AI did the work, and gets a wrong reason.**
- Place: page 1; P L107, L275; DECISIONS L19; REVIEW L118 (H22, "Fixed").
- Wrong: (a) The paper says that the commits carry the author's name "because the work was done on the author's computer and account". The log gives another reason: "The author wants no credit lines for tools in commits". The history reviewer had asked for that reason in the paper (report_history L131). (b) Page 1 names one author and says "we". Page 3 speaks of "a separate Claude session", separate from what is not said. Only page 9 says that Claude did almost all of the work. (c) "Less than a day" is true but soft: the history runs from 08:04:26 to 12:06:50 UTC, four hours.
- How I know: Git log, page images.
- Fix: Put one sentence on page 1 ("The AI system Claude did the analysis and wrote the text"), give the real reason, and write "about four hours".

**5. "Anything from 44 to 99 %" holds only for one change at a time.**
- Place: P L44, L225; README L19; REVIEW L60 (S2b, "Fixed").
- Wrong: Most readers will take it as the whole range. Two rows of the same table together go far lower: in the least favourable column, loose isolation with moist air gives 22 %, the scaled rate with moist air 26 %. S2b says that the reviewer's lower values are left out because they need a chance to be seen of 0.05. The lowest one does not: it is 30 %, for 0.1, loose isolation and moist air (report_science L42).
- How I know: my own arithmetic. The program itself says "one input at a time" (`range_of` in `code/scorecard.py`).
- Fix: Write "one change at a time", give the value for two changes together, and correct S2b.

**6. Nimbus 7 and the stand-in are compared at unequal sharpness, which helps the claim.**
- Place: P L204, L236 (Table 4, scaled rate); REVIEW L65 (S3b, "Fixed").
- Wrong: The paper scales the hit rate by 2.2, because Nimbus 7 shows 0.39 strict patches per million km² and the sharp stand-in 0.18. Then it offers the rate of the blurred images, 0.9 %, "on the other hand", like good news. But blurred to the sharpness of Nimbus 7, the stand-in shows only 0.085 patches. So Nimbus 7 shows 4.6 times as many, and the rate at equal sharpness is 4.1 %, not 2.6 %. That gives 85 and 36 %, and 36 is below the "44". The 0.085 stands in `results/other_days.json` and in report_science L58, but not in the paper or REVIEW.md.
- How I know: computed from the results files.
- Fix: Give the blurred density next to the blurred rate, and add the row with 4.1 %.

**7. The number checker does less than the paper and the README say.**
- Place: P L279 ("every number from a source or a rule"); README L42 ("every other number in the text"); REVIEW L106 (H10, "Fixed"); `tools/check_numbers.py`.
- Wrong: It checks numbers written in digits and marked. It does not see number words, a month with its year, test numbers or units.
- How I know: I changed a copy, one place at a time. All of these passed with exit code 0: "five tests" to "nine tests" (one of the earlier reviewer's own examples); the years in which China fired nothing, 1979 and 1981, to 1977 and 1983; "Tests 1, 2 and 3 passed" to "Tests 1 and 2 passed"; "one half" to "one tenth" in the rule of Test 2; 34 km to 34 m; 8 hits to 7 (a true result, but of another row); in the README "two hours later" to "six hours later". It did notice wrong coordinates, UPI heights, yields, distances and README limits. H10 says that eight planted errors were all noticed, but the repository holds no record of that trial.
- Fix: Write "every number that is written in digits and marked", mark the words and years that carry a rule, and correct H10.

**8. The paper does not say plainly why its most important test is missing.**
- Place: P L196; REVIEW L100 (H4: "The reason is now stated plainly").
- Wrong: The paper speaks of files that NASA gives out "after a personal login that no program may do for the author". This reads like a rule of NASA. It is the author's own rule, as REVIEW.md says, and the author has already used this login for the two orbit files (data/README L27). The program for the other files is ready, and the history reviewer put them at about 633 MB. Every expert will ask why the paper comes before this download.
- How I know: I compared these places.
- Fix: Best, download the files and run Test 3 before publishing; if not, write "The author can download these files with a free account and has not done so yet."

### MINOR

**9. The day before is not "described in full".** P L101, L251; REVIEW L67 (S3d). `results/other_days.json` (`most_isolated`) holds another natural cloud of 15 October, 06:16 UTC: 44 K deep, 7,700 km² (the candidate: 6,500), strictly isolated by the paper's own rule (96 % of the ring clear), 200 km north-north-east of ground zero. It lies outside the predicted area, so it is no hit. But the paper describes two weaker clouds of that day and leaves this one out. Fix: add one sentence about it.

**10. One point of the reviewers is left out, though REVIEW L5 says "Every point".** Report_science L202: only 3 trials of the stand-in lie above 65 degrees, and the candidate is seen at 70. I checked: the highest is 65.6 degrees, only 8 lie above 60, none of them a hit. So the 1.2 % says nothing about a view as slanted as this one. Fix: add it to REVIEW.md and to the "reasons for care" (P L200).

**11. Ozone.** P L213 and Table 3. A difference of 9.7 with a noise of 6.5 is 1.5 times the noise, not 1.4. The program first takes off a usual difference of 0.7, which is not said. And "at most 0.9 units" holds only for debris at 8 to 12 km and up to 1 megaton. The same results file gives 1.1 for 12 to 18 km. The conclusion stays. Fix: half a sentence for each.

**12. "The same calculation gives 98 %" is another calculation.** REVIEW L59 (S2a), DECISIONS L64. The formula in `code/scorecard.py` was replaced in commit b8ea976. The old one with today's inputs gives 96 and 72 %, not 98 and 78 %. Fix: say that the formula was changed too.

**13. Cloud temperature.** P L97; REVIEW L69 (S4, "Fixed"). (a) "196 to 229 K holds 95 %" has no real lower end. 196 K is only the coldest artificial cloud that was tried. I let the program try colder ones, and the lower end moved to 160 K, again the end of the list. (b) Water vapour is still left out, about 2 K (`code/cloud_temperature.py` L14), though the reviewer asked for it (report_science L79). (c) With the spot size of NASA's guide the result is 225 K, not 219 K (`results/observation.json`). Neither the paper nor REVIEW.md says any of this. The odds hardly change. Fix: give only the upper end, 229 K, and add a sentence on (b) and (c).

**14. Rows of REVIEW.md that promise more than was done.**
- B5: the paper (P L109) does not say that the second search rule was written after the region had been recognised.
- B9: the limitations (P L267) say that the shape is blurred, not that length and depth cannot be told apart.
- S2d agrees that the three empty looks speak for a lower chance to be seen. The paper (P L269) does not say so.
- S14: the hint of moist air is in the paper. README L26, the line that the reviewer had named, still says only "has not been looked at yet".
- H21: the ten places are fixed, but "that morning" is still in P L63 and "the morning" in data/README L7. At Lop Nur it was afternoon in Beijing time.
- REVIEW L26: 226 K stands under "What it confirms" next to "204 to 224 K", which does not hold it.
- Fix: bring each row and its text together.

**15. Small points.** P L59 "one of them also finds the cloud": the page calls this its own reading of a faint brown patch. Table 4, moisture rows: they use starting ratios that hold only below 40 natural patches (PREDICTIONS L48), which is not said. Fix: one clause each.

## 2. Suspected, not verified

- The air was probably moist enough for cirrus. The image (P L170) and the reviewer's rough reading both point that way. Then the paper's own table gives 87 and 44 %, not 95 and 69 %, and the abstract does not prepare the reader for it.
- Experts will ask about two sources that the paper does not name: the Coastal Zone Color Scanner on Nimbus 7 itself (same moment, finer pixels, but switched on only part of the time) and the films of the US military weather satellites (DMSP). I do not know whether either shows Lop Nur on that day.
- The factor 4.6 in finding 6 rests on 11 patches in seven passes. It is as uncertain as the paper's 2.2.

## 3. What I did, step by step

- **Rebuild:** `./rebuild.sh`, once, exit code 0. Last lines: "248 computed numbers compared, 0 mismatches; 141 numbers from sources and rules compared with 137 rows of the table; 0 unmarked; 0 problems", "75510 values compared, all agree", "finished in 223 s, exit code 0". The clone was clean afterwards.
- **Rules:** limits, ratios and verdict scale in the paper agree with PREDICTIONS.md. "Undetermined" follows from the rules under both readings of the HIRS rule. All rows of Table 4 agree with my arithmetic (for the row on the place I took the ratio from the program).
- **Look-alikes:** my own program finds 8 hits in 676 trials (paper: 8 in 678) and, with loose isolation, 33 in 683 (34 in 685). So the loose count, changed after the reviews, is right.
- **Sources:** more than 20 rows from 15 sources agree: UPI (two stories), Wright, Carmichael, Wang, Gupta, Lipikhina, Gilmore, the Japanese technical note, the EUMETSAT guide, Deese, Panda; Reed through Wright; Miller and Christie by their abstracts.
- **"As far as we could find":** fair. In five web searches I found no earlier report of this cloud and no satellite picture of this test.
- **Pages and figures:** all ten pages are legible, and figures and tables agree with the results.
- **Privacy:** no private paths or e-mail addresses.

## 4. Rows of REVIEW.md

- **Checked and true:** B1 to B4, B6 to B8, B10 to B14; S1, S2c, S3a, S3c, S5 to S13, S15 to S21; H1 to H3, H5 to H9, H11 to H14, H16 to H21, H23 to H27.
- **Not true, partly true or misleading:** introduction (L5), B5, B9, S2, S2a, S2b, S2d, S3b, S3d, S3e, S4, S14, H4, H10, H15, H22.

## 5. Not checked

- UNSCEAR (the site refused, 403), Bauer, and the tables of Telegadas, Kownacka, Leifer, Roberts, ISC and the THIR and TOMS guides.
- How the extracts in `data/derived` were cut from the originals.
- When the data were opened. Nobody outside can check that. The GitHub times I saw only in the repository's own copy.
- Other computers and operating systems.

## 6. Would I let it be published?

Yes, as a preprint with the verdict "undetermined", which the rules do give, once findings 1 to 8 are corrected; it would be a much stronger paper if the author ran Test 3 first.
