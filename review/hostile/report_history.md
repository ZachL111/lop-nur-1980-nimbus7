# Hostile review, reviewer two: sources, history, priority, build, honesty, privacy, wording

(Report of a separate Claude session, as it was handed in on 24 December 2026. Only the paths of folders on the author's computer were taken out. Our answers are in [REVIEW.md](../../REVIEW.md).)

Reviewed: commit 28b0c41, in a clone of the repository. I changed nothing in the clone. Line numbers are those of this commit; "L" without a file name means `paper/paper.typ`. Every point was checked in the way stated. What I only suspect stands in its own section near the end.

**Result: not ready to publish.** 1 FATAL, 10 MAJOR, 11 MINOR. The fatal point is a few wrong sentences and quick to repair. I could not refute the priority claim, and the build works.

## FATAL

**1. The paper is wrong about which heights fit the wind, first of all in the abstract.**
- Where: abstract L41; L241; L249; REVIEW.md L27; PREDICTIONS.md L209.
- What is wrong:
  - L41 "It fits best at a height of 11 km". Of all heights computed, 18 km fits best (0.18 sigma). 11.5 km (1.00) also beats 11 km (1.19). 11 km is best only inside the window of 8 to 11 km where the rule looks. L146 says so, the abstract does not.
  - L249 "We see nothing where the wind at 12 to 16 km would have carried debris" is false. That air ends 34 to 65 km from the centre of a streak that is 150 km long. I read the image at those places, with the slant for each height. For 12, 12.5, 14.5, 15, 15.5 and 16 km the nearest sample is 23 to 41 K colder than the background. Only for 13 to 14 km is it warm.
  - L241 "They can, at 10.5 to 12 km" leaves out 15.5 to 18 km. `code/summary.py` L55 stops at 14 km, and the text does not say so.
- How I know: `results/test1_wind.json` has `best_height_5_18: 18.0` and `within_2_sigma: 10.5 to 12 and 15.5 to 18`. Figures 3a and 3b show the same, and L148 says that air from above 15 km fits. The sentence of L249 stood already in draft 26a5072 (08:58 UTC), when the position was still wrong and air from 12 to 16 km missed by 52 to 83 km. The position was corrected at 09:14 (fd41737), the sentence was not. My script: `what_is_seen_aloft.py` (not part of this repository).
- Why fatal: the height is the weakest side of the claim, and the abstract and the limitations misinform the reader about exactly that. The paper's own figure shows it.
- Fix:
  - Abstract: "Between 8 and 11 km, where our rule looks, 11 km fits best; air from 15.5 to 18 km would fit as well."
  - L241: add "and at 15.5 to 18 km", and remove the hidden limit in the code.
  - L249: "Air from 12 to 16 km would have ended 34 to 65 km from the centre of the cloud, partly on its eastern half, but nothing in the image is as cold as the air at those heights."
  - PREDICTIONS.md: add a dated note, do not edit the old text.

## MAJOR

**2. By the rules as registered, Test 2 is a FAIL. The abstract, the scorecard and the README say "unclear" and do not mention it.**
- Where: L41, Table 3, L224, README L11 to L20, `code/scorecard.py` (comment "HIRS with the corrected limit").
- What is wrong: PREDICTIONS L177 says that if HIRS and AVHRR disagree, the worse result counts. Addendum 5 says that the HIRS rule stays if AVHRR shows less than 80 % of the area; it shows 78 %. `results/test2_hirs.json` has `result_as_written: FAIL`. So the registered odds are 28 % and 4 %, and "supported" cannot be reached whatever Test 3 brings. PREDICTIONS L5 promises both results. The paper gives them only in L176 and in the last row of Table 4. The reason for changing the limit is good (0.4 K is meaningless). Not saying it at the top is the problem.
- Fix: in Table 3 and the README write "UNCLEAR (FAIL by the HIRS rule as first written)"; put 28 % / 4 % next to 95 % / 69 %; add half a sentence to the abstract.

**3. The stand-in for Test 3 would not pass Test 3, but Figure 5a shows it in the zone "pass".**
- Where: Fig. 5a, L188, L242, README L21.
- What is wrong: a PASS needs at most 3 % hits and no hit as deep as 60 K (PREDICTIONS L84). One of the 8 hits is 64 K deep, so the category is UNCLEAR. Addendum 4 applies the categories to the second estimate too. Only DECISIONS L41 says this.
- Fix: say it in L188, in the caption and in the README.

**4. The test that matters most could have been run, and the reason given for not running it is not right.**
- Where: L186, README L21, `results/scorecard.csv`; against `data/README.md` L27 and L29 and `data/manifest/thir_other_days.csv`.
- What is wrong: L186 says "We hold only the two of 16 October 1980". Five more of the 155 files were on hand (orbits 9963, 9964, 9977, 9978, 10005), and Figure 2 is made from them. So 148 files are missing, not 153: about 633 MB by the sizes in the list. The author already has the free NASA login that is given as the obstacle, and `code/fetch_thir.py` is ready. Everybody will ask why 95 % was published instead of making this download.
- The gap of Test 2 is also one registration away. EUMETSAT's AVHRR record has NOAA-6 from 1 January 1980 for registered users ([user guide](https://user.eumetsat.int/s3/eup-strapi-media/Py_GAC_AVHRR_FDR_Release_1_Product_Users_Guide_89d400fc49.pdf), PDF pages 8 and 23).
- Fix: fetch the files and run Test 3 and the moisture test before publication. If not, correct L186 and the 153, and say plainly why it was not done.

**5. A second satellite photographed the region every three hours that day, and the paper does not mention it.**
- Where: limitations L247, section 1.
- What is wrong: Japan's GMS-1 (Himawari) stood at 140 E and took full-disk infrared and visible pictures every three hours from 6 April 1978 ([JMA chronology](https://www.data.jma.go.jp/sat_info/data/web/parts/ayumi20170310.pdf), [position](https://www.data.jma.go.jp/sat_info/himawari/gms_info.html)). By my calculation it saw Lop Nur at 69 degrees from the vertical, as slanted as the THIR view, but from the other side. Pictures at 03, 06 and 09 UTC would show the place before the test, 1.5 hours after it and 4.5 hours after it. Together with THIR they would also give the height by geometry.
- The digital data of 1980 are lost ([Remote Sensing 11, 1189](https://www.mdpi.com/2072-4292/11/10/1189); [the public archive starts on 1 March 1981](https://www.jmbsc.or.jp/jp/offline/dvd0040.html)). Microfilm is said to survive, and in 2010 JMA was said to be digitising it (Digital Typhoon, [2007](http://agora.ex.nii.ac.jp/digital-typhoon/feedback/ja/0008.html.ja), [2010](http://agora.ex.nii.ac.jp/digital-typhoon/feedback/ja/0049.html.ja)). The authors knew the question: their searches 11, 22, 108 and 218 looked for published GMS pictures. I could not find out whether the film of 16 October 1980 exists.
- Fix: say this in the limitations, and ask the Japan Meteorological Business Support Center for the film.

**6. "Rules first, data second" is told too simply. For Tests 1 and 5 the outline of the answer was known before the rules were written.**
- Where: L41 ("before we opened the data for them"), L101, L202, L238 ("We listed these before we looked"); against PREDICTIONS L15, L16, L22.
- What is wrong: PREDICTIONS.md says openly that balloon winds of that day had already been used, so that a fit in Test 1a "is expected and earns nothing"; that the UPI heights had been reported; and that an earlier analysis had ended at 75 to 99 %. The paper says none of this. The window of Test 5 (8 to 12 km) was written with 30,000 to 40,000 feet already known, and Test 5 is the only PASS.
- That PASS is also softer than told. Its place condition is met only by the list of 2026, which gives no origin for its places. The ISC place alone would give UNCLEAR (DECISIONS L39, not in the paper).
- Fix: a short paragraph "What we knew before" in that section; a remark at L238; the ISC point in Test 5.

**7. The paper leaves out the eyewitness in its own records and says that nothing is recorded about the first hours.**
- Where: L50, L202, L204; last row of `data/records/test5_records.csv`; `code/test5_records.py`.
- What is wrong: the [memoir](https://m.163.com/dy/article/FIQ709JA053720YN.html) of a soldier who watched from 80 km gives 12:00 sharp in Beijing and a burst about 2 km above the ground. The program drops rows of the kind "memoir" from the time check, and the paper then says "the times agree within a minute". One of its twelve records is 30 minutes off. I ran the program with it counted: the PASS becomes a FAIL. A memory after 40 years should not decide, but the reader must be told.
- The memoir also says that about two hours after the explosion the cloud had slowly drifted away and the group was sent to the centre. Two hours is the time of the image, so "Nothing is recorded about the first hours" is wrong.
- Burst height: the paper names only 0.8 and 8 km. The memoir says 2 km. [Wikipedia](https://en.wikipedia.org/wiki/Operation_21-716), which the authors opened (search 93), gives 1 to 2 km after H. Zhang's book of 2025, p. 11. [Sadasivan and Mishra 1982](https://doi.org/10.1029/JC087iC09p07343) call the explosion low.
- Fix: add these with their caveats, and correct the three sentences.

**8. Yield: the paper gives one later figure where the literature has several, and hides the main result of a report it cites.**
- Where: L46, L50.
- What is wrong: only UNSCEAR's 0.6 Mt stands beside the US range of 1980. Missing are 0.7 Mt ([Reed 2008](https://physicstoday.aip.org/features/the-chinese-nuclear-tests-1964-1996); Wright and De Geer 2017), and 0.73 Mt and the new estimate of 1.15 Mt (0.58 to 2.31) in the [Los Alamos report](https://www.osti.gov/servlets/purl/3366847), Tables 1 and 2. The paper cites that report only for a place and a burst height, although its title begins "Yield Estimates".
- Why it matters: on the curve that the paper uses (HASL-328, Fig. 3, p. I-58, my reading), 1.15 Mt has its cloud base near 10 km and its top near 18 km. The base passes 9.5 km at about 0.9 Mt. The whole average cloud would then lie above the observed one.
- Fix: one sentence with the range and what it does to the expected base and top.

**9. The passage on satellites leaves out Vela and does not credit the finder of the Apollo 8 pictures.**
- Where: L54. The word "Vela" stands nowhere in the paper or the README.
- What is wrong:
  - [Wright and De Geer 2017](https://scienceandglobalsecurity.org/archive/sgs25wright.pdf), p. 103, discuss exactly this test and say that it has not been made public whether the satellite Vela 6911 detected it. The authors found this paper twice (searches 19 and 104). The words "no satellite detection of this test" need that sentence beside them. Note 21 of the same paper says that a single confirmed explosion which this satellite detected after March 1978 must have been the Chinese test of 14 December 1978. So a satellite did detect a Chinese test, by its flash.
  - Apollo 8: the [cited page](https://rh.deese.org/posts/apollo-8-flash/) says itself that others were first. It credits an X post of 22 December 2026 (@nitarshan), made with Claude Opus 5.6, the model that made this paper. [Ankit Panda](https://panda.substack.com/p/verifying-if-apollo-8s-crew-saw-chinas) checked the pictures separately on 23 December and is persuaded. The paper mentions neither.
- Fix: two sentences and two references.

**10. The number checker does not do what the paper and the README say.**
- Where: L261 ("compares every number in the text with the computed results"), README L35, DECISIONS L46 ("proves where numbers without a computed value stand ... in a cited source").
- What is wrong: of the 234 marked numbers in the paper, 101 are not compared with any result. For the 38 from outside sources the checker only tests that the source is in the reference list. For the 63 from rules, log and code the digits need only stand anywhere in those files. `results/blind_reanalysis.json` is typed in by hand and never compared with `review/blind/results.json`.
- How I know: planted errors.
  - Full build in a ZIP copy with UNSCEAR's 0.6 changed to 0.9 Mt, and the other session's height changed from 10.5 to 9.5 km in result file and text: exit code 0, "0 problems", "all agree", and both wrong numbers are in the PDF.
  - Number check alone, not noticed: latitude of the explosion 40.719 to 41.719; UPI heights to 50,000 and 60,000 feet; README 80 % to 60 %; "five tests" to "nine tests".
  - Noticed: a changed computed number, result file or data file, and an unmarked number.
- The values themselves are right today. I compared `blind_reanalysis.json` with the other session's file.
- Fix: write "every computed number", or keep the 38 facts in a small table (value, source, page) and compare them; compare the hand-typed file too.

**11. REVIEW.md is not finished and skips two points, while the paper speaks of it as done.**
- Where: REVIEW.md L3 and L38 to L40 ("To follow"), L257, README L44.
- What is wrong: the paper says that another session looked for mistakes and that "their points and our answers are in REVIEW.md". This was committed before that review existed. "Two sessions" is also wrong once two reviewers have read the repository. "Every point they raised is listed" is not true. Missing from `review/blind/report.md`:
  - L236: the October vapour had to be multiplied by 2.7 to match the clear 6.7 micrometre reading, so the air was moister, or colder aloft, than the standard table. This bears on the open moisture test. If the air was moister, it speaks for a natural cloud.
  - L243: its first timing rule failed a test and was replaced.
- Fix: fill section 2, correct the count, add both points.

## MINOR

**12. Flight levels are given as if they were the heights of the debris.** L204 "found their debris from 11.3 km up, and mostly in the stratosphere", L243 "the measured debris was mostly higher". 11.28 km was the lowest level flown, and all four samples were taken above the local tropopause ([EML-390](https://www.osti.gov/servlets/purl/6451623), pp. I-237 and I-238). No source cited for this test reports a sample from 8 to 11 km. Fix: "aircraft sampled only from 11.3 km up".

**13. Wrong name.** `refs.typ`, key lezberg: "L. Roberts" is William K. Roberts (same page).

**14. Four statements about sources are not quite right.**
- L48, reason for Gupta's place: the British AWE study also located these tests together and gets clearly different places (Gupta, Appendix C, pp. 235 to 237). Gupta's real advantage is the test of 27 June 1973, found on Landsat images and used as fixed point (p. 211). The ISC record also lists the same time and place as an IASPEI reference event. Say that. DECISIONS L39 calls the ISC Bulletin's solution "quick"; it is not.
- L50 "do not say how they know": not true for Lipikhina. According to PubMed, a note under Table 1 names the source of the heights ([doi 10.1093/jrr/rrae101](https://doi.org/10.1093/jrr/rrae101)).
- L54 "a third one we could not open", but the reference list says "We could read only the abstract". That [abstract](https://trid.trb.org/View/23788) bears on L196: no real conflict between prediction and observation, and no statistically significant proof. The [Nimbus 4 abstract](https://ntrs.nasa.gov/citations/19750039894) also warns that the loss cannot be pinned on the explosion. Both belong in the text.
- L178 has no source. It is right: see the EUMETSAT guide in point 4 and [NOAA's table](https://www.aev.class.noaa.gov/release/data_available/avhrr/index.htm).

**15. "All 34 references opened" (commit 28b0c41), "the date on which each link was opened" (README L41), "Every link and DOI is opened" (DECISIONS L50).** For 13 of the 34 the server refused or did not answer (403 or 503 in `references_checked.csv`), and only registry titles were compared. The column still says "good". Fix: a column "page opened: yes or no", and the wording.

**16. "No result changed its category"** (L97, DECISIONS L33, REVIEW B1) stands against L172 and DECISIONS L38: with the first position Test 2 would have passed (85 %). Fix: "none of the results we had at that time".

**17. The logs contain statements that are not so.** DECISIONS L38 says that the paper gives the odds for the first position; it does not. `data/README.md` L3 says that every original is listed; the version 7 file of 1 October 1980 (Addendum 5) is not. Addendum 5, pushed at 09:25:46, says that the version 7 file of 16 October "has been downloaded"; `downloads.tsv` says it was saved at 09:25:53.

**18. "220 searches in five languages."** At least 12 are not searches or gave no answer: 15, 16, 17, 92 (refused or down), 97 (no answer), 24, 109 (own files), 61, 87, 88, 91, 93 (single pages). 183 were in English. Fix: "about 200 searches, most of them in English".

**19. Papers on this very test are missing.** A. S. Mason in [EML-405](https://www.osti.gov/servlets/purl/5180737), pp. I-45 to I-48 (in the authors' own records); Sadasivan and Mishra 1982; [Momoshima and Takashima 1983](https://doi.org/10.1007/BF02519650). None describes the cloud of the first day. One sentence is enough.

**20. Two displays mislead.** Fig. 3: in panel a the 18 km point lies 22 km from the dot, in panel b its misfit is 4 km (0.18 sigma). The caption must say that the place of the cloud depends on its height. Table 2 says "waiting" under "Rules on GitHub" for moisture, although rule 1b was pushed at 08:04:40.

**21. Wording that contradicts itself or loses a non-specialist.**
- "On the morning" (abstract) against "half past noon in Beijing" (L46).
- "small cloud" (abstract, README) against a streak of 150 by 48 km (L150).
- Strip 2 K cooler (L160) against 4 K (PREDICTIONS L19), without explanation.
- README L20 "78 % of the area": write "of the area where a natural cloud would have been".
- README L21 "it happened in 1.2 % of imagined tests": needs a sentence on what an imagined test is.
- README L22: say that this test could not have found anything.
- README L15 "0.1 instead of 0.3": write "10 % instead of 30 %".
- README L3: "the last nuclear test in the atmosphere by any country".
- L46: "counts it as", not "counts it with".
- L97 "a text that it was started with": write "the prompt that started it".

**22. Three things a reader should hear from the paper and not from a critic.**
- The "opened" times are the authors' own statement, 2 to 9 seconds after the push for HIRS, ozone and version 7. Only the push times come from outside, and the list of them is the authors' copy. Say so under Table 2.
- The whole Git history, from the first rule to the final text, spans 2 hours and 4 minutes.
- All 24 commits name only the author, although Claude did almost all the work. The reason stands only in DECISIONS L19, in internal words ("standing preference", "the brief"). Say it in the AI section, and reword DECISIONS L3, L8, L19 and `review/blind/task.md` L13.

## References

| Key | Opened by me | Says what the paper says | What differs |
|---|---|---|---|
| upi17, upi18 | yes | yes | |
| aecjp | yes | yes | |
| unscear | yes | yes | |
| gupta | yes | yes | rival AWE places left out (14) |
| carmichael | yes | partly | main result left out (8) |
| isc | yes | yes | also lists Gupta's origin as reference event (14) |
| lipikhina | yes | partly | names its source for the heights (14) |
| kownacka | yes | yes | the real title is missing in the list |
| lezberg | yes | partly | wrong name; lowest level flown (12, 13) |
| eml405 | yes | yes | 19.2 km is the highest level flown |
| telegadas | yes | yes | |
| miller | abstract | partly | caution left out (14) |
| christie | abstract | yes | |
| bauer | abstract | no | "could not open"; conclusion left out (14) |
| apollo | yes | partly | finder and outside check left out (9) |
| thirguide | yes | yes | |
| hirsdata, tiles | yes | yes | |
| gilmore | abstract | yes | gives a range of 0.4 to 1.5 |
| johnston | preprint | yes | |
| tomsguide | yes | yes | |
| dickerson | yes | yes | |
| patmosxdata, patmosx7 | no, server did not answer | not checked | |
| thirdata, era5, era5data, era5ncar, igra, patmosx, tomsdata, murphy, atlas | no | not checked | data and method references |

## Checked and found correct

- Build: exit code 0 and all 55,750 values equal on the first run, a second run, a path with spaces and an accent, a copy without Git history, and with the network blocked. Steps left out are named openly. The PDF comes out byte for byte the same. The pinned packages exist for Python 3.12 to 3.15 on macOS, Linux and Windows.
- A changed value in a data file stopped the build in my trials, with and without a new checksum.
- History: date and time, US range, Chinese announcement, UNSCEAR figures, UPI cloud heights, Polish and American flights, "last test in the atmosphere".
- Gupta's time, place and six other air bursts; the ISC's 7 readings and 72 km.
- Priority: my searches in English, French, German, Russian, Chinese and Japanese found no earlier report of this cloud, and no published satellite picture of a test cloud except Apollo 8.
- Git log: the order agrees with Table 2. The false PASS (6c8e396) and the position error are disclosed. REVIEW B1 to B12 are fair apart from points 11 and 16.
- Privacy: all file versions, 24 commits, PDF and image metadata. No e-mail except GitHub's noreply address, no private paths, tokens or session ids. Harmless leftovers: a machine-specific Python path in `rebuild.sh` (`$HOME/.local/opt/python-3.12*`) and the author's time zone in the commit times.
- Licences and credits for NASA, NOAA, Copernicus and ECMWF, CEDA, Terrain Tiles and Natural Earth are right, and the data may be passed on.
- All ten PDF pages and all figures are legible and have units, apart from point 20.

## Suspected or not tested

- The 0.8 km in the Los Alamos list may be the height of the ground (about 800 m), not of the burst.
- H. Zhang, *The Untold Story of China's Nuclear Weapon Development and Testing* (MIT Press, 2025), is the source to check for burst height and yield. I know it only through Wikipedia.
- I built only on one Mac (Apple chip, Python 3.12.16). The comparison to one part in a million may fail on other systems. The README should name the system that was tested.
