# Hostile review of the texts at commit 424636d

**No FATAL finding.** Nothing I found changes the verdict. Its change from "undetermined" is told mostly honestly. Settle findings 1 to 5 before publication.

## Verified findings

**1. MAJOR. The README lacks the main point of the last review, and REVIEW.md says it is there.** REVIEW.md:333 (Y3): "The paper and the README say it now, with the order of events and with the odds." True for the paper (line 195). README.md:25 gives the order, but never says that HIRS fails in the first pass too, nor that the verdict would then be undetermined with 32 %. The abstract (paper.typ:46) has only the good half: "We had fixed before we opened it that it would replace the faulty result ..."
*Fix:* README: "By the faulty rule the earlier pass fails too. If that counted, the verdict would be undetermined, with 32 % (11 %). The public record shows it clear." Abstract: add "but after we knew the faulty result".

**2. MAJOR. REVIEW.md:319 (X4) says "In the paper now".** The point has three parts: thin cloud, single clouds below about 100 km², and low, warm, patchy cloud. The paper (line 189) names only the first. Its limits of 500 km² and 260 K hint at the others.
*Fix:* name all three there.

**3. MAJOR. "Every point they raised is listed below" (REVIEW.md:9) and "All points and our answers are in REVIEW.md" (paper.typ:296) are not true.** Missing from review/orbit:
- a possible faint veil of about 5 % over the whole area;
- real, ragged clouds are harder to find than artificial ones;
- the limits for thin cloud were set from the same scene.

Missing from review/verdict:
- the file of the first pass "cannot raise the odds", and one of two remedies was to fetch it before publishing;
- 3.9 % (least favourable) beside the 1.5 % of Y2;
- the nearest cold cloud misses "similar" by only 4 K in depth and 2 K in temperature.

*Fix:* add them.

**4. MAJOR. A wrong argument** (paper.typ:271). Natural cirrus must have formed within 3.6 hours, "in air that ERA5 calls dry. Two clouds are the best arguments that this can happen." Neither shows it. Both stood in moist air: 104 to 113 % (results/lookalikes.json) and 115 % (data/derived/moisture_samples.csv, orbit 9978). The paper says so only for the first. The error works against the claim. Until be6ab07 the sentence read "the best arguments for it".
*Fix:* restore that. Test 1 has the argument for dry air: 10 of 81 deep natural clouds.

**5. MINOR, for the author to decide. Private notes in published reports.** No name, address or key, but review/orbit/report.md:16-18 quotes a line of the author's private notes, a folder name and two chat messages. The notes also appear in review/humidity/report.md:3, review/recount/report.md:81 (with a request from another private note), its programs/report.py:51, review/final/report_text.md:64 and report_science.md:61.
*Fix:* if unwanted, shorten them and mark the cuts, since they show how blind the sessions were. The Git history keeps the old text.

**6. MINOR. Addendum 8 was carried out as promised but not fully reported** (paper.typ:181). The promised 95 % ranges, and the 31 % below, stand only in results/earlier_pass.json. All clouds, for 1.7 and then 3.6 hours: 24 % (16 to 32), then 44 % (31 to 55). Strictly isolated: 5 of 16, 31 %, then 54 % (14 to 80). The reviewer's own count, 55 to 65 % (65 % gives 98.8 and 86.5 %), is only in REVIEW.md.
*Fix:* add both.

**7. MINOR. "Two sources that could speak for or against the claim"** (paper.typ:291, similar in README.md:55). By the rules neither can raise the probability: Test 2 is already passed, for GMS-1 the worse result counts, and its later picture "decides nothing" (Addenda 2 and 7).
*Fix:* say so.

**8. MINOR. A changed quotation** (REVIEW.md:327). The report says "the recording looks riskier and more decisive than it was". REVIEW.md quotes "the text makes the recording look riskier".
*Fix:* quote exactly.

**9. MINOR. Values for a chance of 0.1** (Y9, "Fixed"). Addendum 7 promises them "wherever the central probability is given". Missing beside 32 and 98 % in the abstract, 32, 98 and 12 % in paper.typ:240, and 32 % in README.md:25.
*Fix:* add 11, 94 and 3 %.

**10. MINOR. "In 6 of the 35 pairs"** (paper.typ:242). The 6 is right. The 35 include a choice that the paper never names (the strip left out) and omit the row on Addendum 8. Table 4 gives 34.
*Fix:* name the choices.

**11. MINOR. "moved the odds only from 98 to 99 %"** (paper.typ:240; "more than the odds" in the abstract and README.md:23). These are probabilities. The odds rose from 58 to 110.
*Fix:* write "probability".

**12. MINOR. Figure 4.** The ring "place of the cloud" is drawn where Nimbus 7 saw it. The true place, which the text tests, is 29 km farther west.
*Fix:* move it, or write "as seen by Nimbus 7".

**13. MINOR. "Original recording".** By its DOI record it is a product of 2023, calibrated and positioned again. By X6 the instrument looked at only about half of the ground. The paper says neither.
*Fix:* say both once.

**14. MINOR. README.md:66:** "all fixed before the data of that test were opened". Not for Test 2. Addenda 2, 3, 5, 6 and 7 came after its first data were opened (08:31 UTC).
*Fix:* "before each new file was opened".

**15. MINOR. Records.**
- github_pushes.csv stops at 17:46, so nothing in the repository backs "on GitHub at 18:14 UTC" (DECISIONS.md:128) or "before we read this report" (REVIEW.md:346). `tools/timeline.py --github` would settle the first.
- DECISIONS.md:122: the README does not keep the 6 and 84 %.
- paper.typ:65, data/README.md:3: the EUMETSAT file was downloaded by hand.
- REVIEW.md:118: 46 references, not 45.

**16. MINOR. README.md:31:** in the rule's window only 11 km fits. 8 to 10.5 km miss, by 4.4 to 2.1 sigma. "comes closest" hides that.

**17. MINOR. "without our programs and results"** (paper.typ:189). That session got our outline of the area and knew the old verdict (REVIEW.md:302).
*Fix:* add "though not fully blind".

## Words and layout

- The abstract's brackets, such as "(65 and 95 %)", are hard to follow.
- Table 4, "Place of the cloud weighed by the heights ...", is explained nowhere.
- Not explained: cirrus, hPa, Dobson units, correlation, "Central assumptions" (README).
- README.md:59, "this side of the Earth": say Asia.
- "The low rate is solid" (paper.typ:207) is too sure. Nothing else sounds like advertising. No dashes, italics or arrows.
- The title's first line is stretched. Table 1 (page 2) splits a sentence.
- Update "eleven sessions" and "No other session has read the text".

## Suspected

Addendum 8 counts clouds under any sky, Test 3 only in clear scenes. There nature may pass Test 2 more often, lowering the odds.

## Checked and right

- Number check: 589 computed numbers, 0 mismatches. The PDF rebuilds byte for byte. Reruns of verdict, earlier_pass, orbit_details, scorecard and blind match.
- Addendum 8 recounted from earlier_pass.csv. Its rule never changed.
- The order of events, "seven hours" and "last been changed at 11:28" (test1_wind.py changed later, but not the search area).
- The other answers in section 7.
- Licence: CC BY 4.0 at DataCite, credit and changes stated. Every data file is described.
- No email, key, private path or uncited name in any Git object, commit message, data file or PDF property.
- Figures 1, 2, 3 and 5 match their captions.

## Not checked

The full rebuild (stopped, computer overloaded), Addendum 8 from the original images, GitHub's own clock, EUMETSAT's page and guide (unreadable), sources of unchanged passages, sections 1 to 6 of REVIEW.md against their reports, and, as asked, the odds.
