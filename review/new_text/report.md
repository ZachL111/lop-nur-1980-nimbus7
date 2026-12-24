# Fourth check: are the new statements true?

(Report of a separate Claude session, as it was handed in on 24 December 2026. It looked at commit 2dcc28f. Our answers are in section 4 of [REVIEW.md](../../REVIEW.md).)

Commit 2dcc28f; the clone is unchanged. P = paper/paper.typ, R = REVIEW.md, D = DECISIONS.md, L = line.

**0 FATAL, 4 MAJOR, 9 MINOR.** The main result is stated correctly: 28/4 %, 95/69 % and "undetermined" follow from the raw counts.

## Verified findings

### MAJOR

**1. One point of the last report was dropped, and its wrong number still stands.**
- Place: R L149 (F13: "Fixed. Both are in the paper"); P L99 "196 to 229 K holds 95 %"; R L27, L70.
- Why: Finding 13 had three parts, F13 answers two. The missing one: 196 K is only the coldest artificial cloud that was tried. I let `code/cloud_temperature.py` start its list at 196, 184, 172 and 160 K. The lower end followed each time; 219 and 229 K stayed. So "Every point they raised" (R L5), "All points" (P L278) and "every point" (README L61) are not true. No odds depend on it.
- Fix: Give only the upper end, 229 K, and say that the method finds no lower one. Name the point in F13.

**2. "Nothing moves the result as much" contradicts Table 4.**
- Place: README L20; P L226 "no assumption matters more".
- Why: The chance of 0.1 gives 83.6 %. Loose isolation gives 82.3 % and the division by four 83.1 %. The program compares only the four inputs of the odds (`one_at_a_time` in `results/verdict.json`).
- Fix: "Of the four inputs of the odds, none moves it more."

**3. Colour scanner: the reason misleads.**
- Place: P L273 "was switched off at 06:30 UTC, four minutes before it came by the cloud"; R L153 (F17); D L87.
- Why: Even switched on, CZCS could not have seen the cloud. It recorded 40 degrees to each side, and the outline of its file in the catalogue ends about 1,040 km from the ground track. By your own THIR file the cloud lay 1,690 km from it, 55 degrees to the side. For TOMS the paper gives the right kind of reason (P L210).
- "Switched off" is a fair inference (files of those days last 2 to 10 minutes), but not the only one: the catalogue gives only the start and end of one file, 06:26:06 and 06:30:06, and lost data would look the same. "NASA's catalogue has CZCS switched off" (D L87) says too much.
- Fix: "The colour scanner on Nimbus 7 did not look that far to the side, and its recording ends at 06:30 UTC."

**4. The checker is still described too widely.**
- Place: P L282 and README L42 "every other number, date and number word"; `tools/check_numbers.py` L23 "Any other digit or number word"; R L107; R L143 "One limit stays"; D L86.
- Why: 26 of my 31 planted errors passed. The stated limits do not cover twelve of them (below).
- Fix: Add "in the running text; not the title, the reference list or names such as NOAA-6". In F7 add that a changed sentence without a number nearby passes too.

### MINOR

5. **DMSP** (P L273, reference 44, F17, D L87). True, but not on the cited page, which says about access only that the films went to a store in Denver in 1996. The words stand in NOAA's metadata record: https://data.noaa.gov/waf/NOAA/NESDIS/NGDC/STP/DMSP/iso/xml/G01351.xml. Fix: cite that.
6. **README L13, L22.** The stand-in for Test 3 is named only for the second row. The 28 % uses it too. Fix: "Both rows use a stand-in for Test 3."
7. **P L46, README L21.** "Made one at a time … 36 to 99 %", "two … 12 %": 36 and 12 % start from the least favourable case. From the 95 %, one change gives 82 to 99 %, two at lowest 54 %. The slip goes against the claim. Fix: "starting from the 95 or the 69 %".
8. **R L151 (F15).** Point 15 of the report has two parts, not three. "12 patches in one place and 11 in another" is not in it.
9. **R L152 (F16)** leaves out the reviewer's remark that the abstract does not mention moist air. It still does not.
10. **R L101, L144 (H4, F8)** leave out that the author already used this NASA login for the two orbit files (data/README L27).
11. **R L156** "agree with every row of Table 4": for the row on the place the reviewer took the ratio from the program.
12. **`paper/stated_numbers.csv` L54** names the old, faulty method in `code/observe.py` as source of the "95 %". It is `code/cloud_temperature.py` L204.
13. **Layout.** Table 3 is never mentioned in the text. In Figure 4b stray image cells behind "views of HIRS" and "file for this pass" look like a strike-through. The rest is in order.

## Suspected only

NOAA's record also describes scanning the DMSP films box by box. Some strips of October 1980 may exist as files.

## Planted errors (31, in a copy)

- **Passed, not covered by the stated limits (12):** year in the title; year of a reference; DOI of another paper; Nimbus 4 to 5; NOAA-6 to 7; Opus 5.6 to 4.6; CC BY 4.0 to 3.0; README: Python 3.12 to 3.8, Addendum 6 to 5, a program's name; wrong picture as Figure 5; Table 4 cited as Table 3.
- **Passed, covered by the limits in the paper or the docstring (14):** "undetermined" to "supported" (paper, README); README Test 1 to PASS; column heads exchanged (Table 4, README); "no cold patch" to "a cold patch"; "could" to "could not"; rules fixed "before" to "after"; direction reversed; wrong citation; a source's number changed together with its row; a sentence of the limitations deleted; two counts in REVIEW.md.
- **Noticed (5):** README Test 3 to PASS; passes exchanged; colder to warmer; half to twice; 28 to 95 %.

`tools/test_checker.py` does what F7 says: 31 of 31 noticed, clean before and after.

## Checked and right

- **Odds,** my own code from raw counts, upper limits by PREDICTIONS L83: 28.2/4.3, 95.2/69.1, 83.6, 36 to 99, 12.5 % and all other rows of Table 4 (ratio for the place from the program). Densities 0.39, 0.18, 0.08; factor 4.64; 0.88 to 4.10 %; 85.0/36.3 %.
- **View:** 9 of 678 beyond 60 degrees, farthest 64, no hit.
- **Ozone** from the daily values: 9.7, 0.7, 6.5, 1.4; 0.9 and 1.1.
- **Temperature:** 2 K (vapour), 7.6 K (spot).
- **Day before:** the third cloud as described; the wind blew toward 94 to 109 degrees at all heights.
- The Apollo 8 sentence, by the cited page; the hours of work; "supported only if two things arrive".
- **REVIEW.md:** the other changed rows, F1 to F6, F9 to F12 (old formula: 96.4/72.3 %), F14, F18, the counts 8, 7 and 15.
- **DECISIONS.md:** L81 to L85, L88.
- **Rebuild** in a copy: exit code 0, 75,530 values agree. The PDF is what the source gives. README commands and links exist.

## Not checked

- Other outside sources. The scan width of CZCS is from Wikipedia; NASA's page refused (403).
- The areas behind the patch densities; how the extracts were cut; when data were opened; other systems.
