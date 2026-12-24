# Hostile review of commit be6ab07: NOAA-6 recording and new verdict

**No FATAL finding.** The image shows what the paper says, every odds figure I recomputed is right, and SUPPORTED follows from the rules as they stood when the file was opened. The faults are in the telling: the recording looks riskier and more decisive than it was. Four statements should change first.

Paths are below `clones/rev_a_be6ab07/`.

## Verified findings

**1. MAJOR. The abstract credits the recording with the jump from 32 to 99 %.** `paper/paper.typ:46`: "Until then a faulty rule … the probability by our rules was 32 %, and our verdict was undetermined."
With the faulty HIRS limit corrected, the value was already 98 % (84 %) without the file. The recording moved it to 99 % (88 %), a factor of 1.9 in the odds. From 32 to 99 % the odds grow 237-fold; the rest is the faulty rule dropping out. `README.md:22` and `paper/paper.typ:236` give the 98 %, the abstract does not.
*Fix:* add "With that rule corrected it was already 98 % (84 %)."

**2. MAJOR. "The recording could have gone the other way"** (`paper/paper.typ:236`). It could, but hardly. The public record had already shown 77 % of the paths clear at 02:57 (my count), and 98 % in at least one pass. From the project's own ratios (0.50 and 0.95) I get a 1.5 % chance (3.9 % least favourable) that the unseen part held a cloud like ours. Commit be6ab07 added this sentence and deleted the one saying that 98 % "were seen clear". `REVIEW.md:96` still says "The paper reports" it.
*Fix:* restore the 98 % and say that another outcome was unlikely.

**3. MAJOR. "That the original recording would replace all this was on GitHub before we opened the HIRS data"** (`paper/paper.typ:191`; also `DECISIONS.md:121`, `REVIEW.md:9`). Literally, this holds only for both recordings. `PREDICTIONS.md:178` says "The AVHRR orbit files, if they arrive, replace this result", and Addendum 2 names two. Only the 02:57 file came. That one is enough was first written in Addenda 5 and 6 (pushed 09:25 and 10:20 UTC), after the HIRS result (08:48).
The HIRS rule as written also fails in the 01:17 pass, whose original is missing: two "similar" views, contrasts 1.2 and 5.4 K, limit 0.57 K (`results/test2_hirs.json`, confirmed with my own program). The paper gives only the 02:57 figures. If that fail still counted, the result would be 32 % (6 %), undetermined.
Physically the fail means nothing: public AVHRR shows both places clear (273 K or more). I would keep the verdict.
*Fix:* say when one file was declared enough, and that the 01:17 pass fails too but is clear in AVHRR.

**4. MAJOR. "One source that could speak for or against the claim is still missing"** (`paper/paper.typ:286`, `README.md:52`). There are two. EUMETSAT also has the original of the 01:17 pass, of which only 24 % of the area is seen. By Addenda 2 and 6 it can still turn the PASS into UNCLEAR or FAIL (32 %, undetermined), and it cannot raise the odds. `README.md:54` mentions the file but not this; the paper mentions neither. Critics will say the work stopped after the favourable file. I expect no change: at 02:57 no contrast in that area exceeds 12 K.
*Fix:* the author fetches it before publishing (rules and program are ready), or the paper names it.

**5. MINOR. The paper does not say that two unfavourable choices at once undo the verdict** (`paper/paper.typ:238`: "The two worst together give 87 and 40 %"). Any two of chance 0.1, four looks, moist air and loose isolation give 87 to 88.5 %; SUPPORTED needs 90 %.
*Fix:* add "With two of them the verdict would be undetermined."

**6. MINOR. "Least favourable"** (abstract, `README.md:11`, Table 4) is not that. The paper's own choices reach 65 and 40 %. Loose isolation, moist air and four looks together give 21 % (65 % central).
*Fix:* explain that the name means a set chosen beforehand.

**7. MINOR. Cold clouds outside the area are undersold** (`paper/paper.typ:189`: "The nearest cold cloud lay 108 km outside the area"). It covers 8,200 km² (ours: 6,500), is 41 K deep, and misses the rule's "similar" by 4 K in depth and 2 K in temperature. A second, 205 km away, reads 229 K, as cold as ours. So cold natural clouds were about that morning.
*Fix:* add these figures from `results/orbit_details.json`.

**8. MINOR. "That area was clear"** (abstract, `README.md:3`). The image excludes cold, thick cloud, not thin cirrus: 9 K of contrast allows an emissivity near 0.2 at 220 K. Only the Test 2 section says "too faint to see".
*Fix:* "showed no cold cloud".

**9. MINOR. Promised reports are gone again:** the blurred second estimate (0.9 %; `PREDICTIONS.md:198`, restored once before, `DECISIONS.md:104`) and the values for a chance of 0.1 beside 32, 12 and 98 % (11, 3 and 94 %; `PREDICTIONS.md:256`). `REVIEW.md:263` calls the 11 and 3 % "Fixed".
*Fix:* restore them.

**10. MINOR. Small errors.**
- `DECISIONS.md:119`: "nobody has to take our word" is too strong, because the opening time is the author's own record (`paper/paper.typ:126`). PREDICTIONS.md was last changed at 12:06:50 UTC, not 12:04.
- Table 4 leaves the least favourable value for "Depth" blank. By the square-root rule it is 95 %, so the range ends there, not at 92 %.
- The sea-temperature file of the same orbit, opened earlier for positions (`PREDICTIONS.md:231`), is not in the manifests.

## Suspected, not shown

- The ratios for Test 2 and moisture are multiplied as if independent. They may not be; I cannot tell which way this goes.
- The natural rate (1.0 %) averages three Octobers, but cold natural clouds were in the region on 15 and 16 October 1980. Only a rate 12 times higher takes the central value below 90 %.

## Checked and right

- **Rules.** Every limit and condition is coded as written. The area is computed for the nearest quarter hour, which no rule says; the exact time changes nothing. A PASS with 24 % of the first pass seen follows from Addenda 2 and 6. Lifting the limit to SUPPORTED is right, without effect. By Addenda 5 to 7, pushed before the opening, HIRS has no say.
- **Order.** Program pushed 11:28, rules 12:06, checksum 17:39:28, result 17:46 UTC. Rules and program are unchanged since. No sign that the content was known.
- **Original file.** Read in the author's working folder, outside the clone. Its SHA-256 matches the one pushed before opening; the repository's extract matches it.
- **Image, own program.** 1,128 lines, no gap or seam. All 575 cells seen, 1,628 samples, coldest 276.9 K, greatest contrast 9.2 K, nothing hidden. My own back trajectories reproduce the area. With heights of 5 to 18 km, doubled wind error or a 34 km position error, at most 0.02 % of paths meet even 15 K contrast. The visible and 3.7 µm channels show no bright cloud.
- **Odds, own code.** Every filled cell of Table 4, and 87 and 40 %. No double counting found.
- **Test 2 ratio.** Fixed in the first commit. The guess of 0.50 is fair: natural October 1980 clouds followed back to the morning pass give 0.55 to 0.65. With 0.65 the result is 98.8 % (86.5 %).
- **Rebuild in my copy: exit code 0.** Last lines: "499 computed numbers compared, 0 mismatches; … 0 problems", "103321 values compared, all agree", "finished in 187 s, exit code 0".

## Not checked

GitHub's own clock (only the repository's CSV); whether the image was drawn before the program ran; Test 3 counts, moisture numbers, the height ratio and the Nimbus 7 geometry from raw data (taken from the results files); ERA5 extracts against the originals; the new references.

My programs: `review_new/science/own/`.
