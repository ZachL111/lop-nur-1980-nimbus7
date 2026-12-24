# Review

Three sessions of Claude that had not seen the work checked it: one analysed the raw file again, two reviewed the finished repository. All ran the same model as the work itself (Claude Opus 5.6), so they may share its blind spots. No outside expert has reviewed anything here.

Every point they raised is listed below with our answer. "Fixed" means that we changed the text or a program. "Answered" means that we did not, and says why. No rule was changed after its data had been opened. New rules for data that nobody has opened yet are in Addendum 7 of [PREDICTIONS.md](PREDICTIONS.md).

What the reviews changed most:

- The place of the cloud was wrong twice. The first session found the first error, a reviewer the second. Every test was run again each time.
- The temperature of the cloud was wrong, and its error bar far too small.
- The paper had passed over a natural cloud that went the same way on the day before. This is the best argument against the claim, and it now stands in the abstract.
- The paper named the wrong heights for the wind, and called some things clearer than they are.
- The verdict stayed what it was: undetermined.

## 1. Independent re-analysis of the raw file

One session received the raw file of orbit 9992, NASA's description of the format and a neutral task: decode the file, look for isolated cold patches over land, check the geometry, and find the height and the true place of the strongest ones. It did not receive our numbers, code, pictures or conclusions. We meant it to be blind. It was blind to our results but not to the question (see B7), so we call it independent. The task is in [review/blind/task.md](review/blind/task.md), its report in [review/blind/report.md](review/blind/report.md), its programs next to it.

### What it confirms

| Item | Independent session | This work now |
|---|---|---|
| Time of the coldest sample | 06:34:15 UTC, scan 3049, sample 23 (counted from 1) | the same (scan 3048, sample 22, counted from 0) |
| Coldest reading | 229.5 K | 229.5<!--v observation/as_filed/t_min digits=1--> K |
| Samples more than 13 K colder than the surroundings | 23 | 23<!--v observation/as_filed/samples_below_285--> |
| Cloud temperature from both channels | 226 K | 219<!--v observation/two_channel/kelvin--> K, with a range from 204<!--v observation/two_channel/low--> to 224<!--v observation/two_channel/high--> K (see S4) |
| Middle of the cloud, for a top at 10 km | 40.23 N, 91.29 E | 6.3<!--v summary/blind_centre_off_km digits=1--> km from there |
| Nearest other cloud | 248 km away (four samples or more) | 317<!--v other_days/same_image/at_or_below_270/km--> km away (three samples or more at 270 K or below) |
| A fault of the instrument? | No: eight scans in a row, both channels, no copied samples | No, for the same reasons |

### Points raised, and our answers

| # | Point | Answer |
|---|---|---|
| B1 | The positions in the file must be moved east and north at this cloud, on average by 27 km and 10 km | **Fixed. We were wrong.** Our first version moved the cloud by only 9 km east and 3 km north. The comparison showed three effects that we had missed: the clock that restarts inside every scan line, the slanted view of high ground, and the warmth of sunlit slopes. Later a reviewer found a fourth (S5). Our present place is 34<!--v summary/first_version_off_km--> km from the first one and 6.3<!--v summary/blind_centre_off_km digits=1--> km from this session's. The wind fits less well than at first: 1.5<!--v test1_wind/best/sigma digits=1--> sigma instead of 0.7. The results of all versions are in `results/`, `results/second/` and `results/first/` |
| B2 | Every 34th place in a scan line holds a copy of its neighbour, and the samples run ahead inside each frame of the telemetry | Fixed. Now part of `code/scene.py`. Checked on the edge of the Earth's disc, which is not used to set the rule: the scatter falls from 0.73<!--v observation/jitter/edge_scatter_as_stored digits=2--> to 0.05<!--v observation/jitter/edge_scatter_with_rule digits=2--> samples. The independent session finds 0.78 and 0.09 with its own method |
| B3 | The top of the cloud is at 10.5 km, and between 8.5 and 11.8 km for other standard atmospheres | Answered. It used standard atmospheres on purpose. In the air of that day its cloud temperature lies at 9.4<!--v summary/blind_top_in_air_of_the_day_km digits=1--> km. Ours, corrected after the hostile review, lies at 10.5<!--v summary/height_km digits=1--> km. The range is so wide that the temperature only gives a lowest height, about 9 km |
| B4 | If the particles in the cloud are very small, the true top is higher than both of us say | Agreed. The paper gives no highest height for the top |
| B5 | The cloud passes only the second version of its search rule. The first version cut off the edge of the view, and the change was made after the region had been recognised | Fixed: stated in the paper. We do not use its ranking in the odds. Our own patch finder was fixed before the tests and finds the cloud without changes |
| B6 | The first place of the cloud in its list depends on a size limit of 150 km. Two longer cloud groups (near 3 S, 78 W and 17 N, 98 W) have a little more contrast | Fixed: stated in the paper. Our finder limits the area, not the length. How often nature makes such patches in this region is the subject of Test 3 |
| B7 | It was not blind to the question: a text passed on by the tool that started it named the question. It also knows from general knowledge where Lop Nur is | Fixed: stated in the paper. We had not intended it. It had not seen any of our results |
| B8 | Good landmarks near the cloud are few. The correction leans on landmarks more than 500 km away | Answered. Our fit uses all clear land within 650 km. Other choices in the fit move the cloud by up to 7<!--v summary/largest_other_fit_km--> km. We call the place good to about 10 km. The error that Test 1 allows (22.6 km east to west, 21.7 km north to south) was fixed beforehand and is larger |
| B9 | One view cannot tell the length of the cloud from its depth | Agreed. It is the second point in the limitations |
| B10 | A faint cooler strip runs from the cloud toward the west-northwest, past ground zero. It attaches no weight to it, because other low ground is just as cool | Answered. We do give it weight. A rule for this strip was fixed before the winds were opened, and it lowers the odds (factor 0.6). It can never raise them |
| B11 | The cloud is a streak, 150 km long and 48 km wide, drawn out toward 103 degrees | Fixed: added to the paper, together with the line along which debris would lie (100<!--v summary/debris_line_8_to_12_km/bearing--> degrees). It would fit, but cirrus is drawn out by the same winds and we noticed it only afterwards, so it does not count |
| B12 | The file alone does not say what made the cloud | Agreed. That is what the five tests are for |
| B13 | To match the clear sky at 6.7 µm, the vapour of a standard October atmosphere had to be multiplied by 2.7. So the air was moister than that, or colder aloft | Fixed: added to the paper under Test 1. We had left this point out of the first version of this file, and it speaks against the claim: natural ice cloud needs moist air. The test of the moisture itself waits for data |
| B14 | Its own first rule for the timing of the samples failed a test and was replaced by the one described in its report. The correction at the cloud hardly changed | Noted. We had left this out too. It does not touch our own rule, which was found separately |

## 2. Hostile review of the repository

Two more sessions received a clone of the repository (commit 28b0c41) and the task to find what is wrong with it. One looked at the satellite, the weather, the statistics and the programs ([task](review/hostile/task_science.md), [report](review/hostile/report_science.md)). The other looked at the history, the sources, the rebuild, privacy and the wording ([task](review/hostile/task_history.md), [report](review/hostile/report_history.md)). The grades are theirs: 1 fatal, 20 major, 17 minor. Line numbers in their reports refer to that commit. Points 2 and 3 of the first report are split into their parts here.

### 2.1 Science

| # | Grade | Point | Answer |
|---|---|---|---|
| S1 | Major | A natural cloud took almost the same path at the same hour on the day before, and the paper does not say so | **Fixed.** Measured again from the raw scan lines (`code/other_days.py`). At 04:32 UTC on 15 October a natural cloud lay 56<!--v other_days/day_before/first/true_km--> km from ground zero, at 06:15 one lay 29<!--v other_days/day_before/second/km_from_the_place_of_the_cloud--> km from where our cloud was a day later, 35<!--v other_days/day_before/second/depth_k--> K colder than its surroundings. This now stands in the abstract, the README, the text to Figure 2, Test 3 and "Other explanations". We fixed that it is always reported, whatever Test 3 gives |
| S2a | Major | The conflict between the height of the wind and the height of the temperature is not in the odds. With it, 95 % would be 86 % | **Fixed in part.** We had given this number ourselves in the log but not in the odds. It rested on our wrong cloud temperature (S4). With the corrected one the same calculation gives 98<!--v verdict/provisional/reported_only/place_at_the_height_of_its_temperature/central scale=100--> %, so it now helps the claim. We count it in neither direction, fixed that in Addendum 7, and say in the paper that it turned round |
| S2b | Major | "Least favourable" is not the least favourable. Other inputs that can be defended give 30 to 97 % | **Fixed.** The table of odds now shows loose isolation (82<!--v verdict/provisional/reported_only/loose_isolation/central scale=100--> and 45<!--v verdict/provisional/reported_only/loose_isolation/least scale=100--> %), a scaled rate, moist and dry air and the value 0.1 for the chance to be seen. The range of all these choices, 44<!--v verdict/provisional/range/low scale=100--> to 99<!--v verdict/provisional/range/high scale=100--> %, stands in the abstract. Values that need a chance to be seen of 0.05 are not in it, because 0.1 was fixed beforehand as the lowest |
| S2c | Major | The number that decides, the chance that the cloud can still be seen after two hours, was never measured | **Agreed, and now said in the abstract**, together with what follows from 0.1 instead of 0.3: 84<!--v summary/if_the_main_assumption_is_worse scale=100--> %. The assumption itself stays, because it was fixed before the data |
| S2d | Major | Dividing the odds by four for the three other tests that we looked at has no basis | **Answered.** The division was fixed beforehand and is reported next to the verdict only. That the three other searches found nothing clear speaks for a lower chance to be seen, as the reviewer says. That is one more reason for showing the value with 0.1 |
| S2 | Major | Put no single number in the abstract and the README | **Fixed in part.** The number stays, because the fixed rules lead to it, but it never stands alone |
| S3a | Major | The stand-in for Test 3 would not pass Test 3: one hit is 64 K deep. Figure 5a shows it in a zone called "pass" | **Fixed** in the text, the caption, the figure and the README. The category would be unclear |
| S3b | Major | Nimbus 7 shows more natural patches than the stand-in, not fewer | **Fixed.** Counted per area: 0.39<!--v other_days/density/nimbus_7/strict_per_million_km2 digits=2--> against 0.18<!--v other_days/density/second_estimate/strict_per_million_km2 digits=2--> per million km². The paper gives both, and a row of the table with the rate scaled up to 2.6<!--v verdict/provisional/reported_only/rate_scaled_to_nimbus_7/rate scale=100 digits=1--> % |
| S3c | Major | The two years of the stand-in disagree, 7 hits against 1, and the upper limit ignores it | **Fixed in part.** The years are listed apart. The limit is not widened, because the way to work it out was fixed beforehand. The scaled rate above is close to what the reviewer expects for the real test, 2 to 4 % |
| S3d | Major | Look-alikes are commoner after a cloudy day (4 of 214 against 3 of 826) | **Answered.** The reviewer calls this exploratory. We do not use it, but the cloudy day before the test is now described in full |
| S3e | Major | "We hold only the two" files is not true | **Fixed.** Of the 155<!--v summary/thir_files/wanted--> files 2<!--v summary/thir_files/whole--> were known as a whole and 6<!--v summary/thir_files/part--> in part. The other 147<!--v summary/thir_files/never_opened--> have never been opened. The parts of the six are now in the repository |
| S4 | Major | The error bar of the cloud temperature is too small, and the method has errors of several kelvin | **Fixed. We were wrong.** We averaged three samples of one line, while the 6.7 µm channel sees a much wider spot. The size of the spot is now measured on other clouds of the same orbit, and the method is tried on artificial clouds of known temperature (`code/cloud_temperature.py`). Result: 219<!--v observation/two_channel/kelvin--> K, with 95 % of the cases between 196<!--v observation/two_channel/low95--> and 229<!--v observation/two_channel/high95--> K. The reviewer expected about 221 K. The temperature enters no rule |
| S5 | Major | The cloud is still placed 5 to 13 km too far west, because most of the positions in the file are interpolated | **Fixed. We were wrong a second time.** Only 32 of the 92 positions per line are used now. The cloud moved by 12<!--v summary/second_version_off_km--> km. All tests were run again. The wind misses by 1.5<!--v test1_wind/best/sigma digits=1--> sigma instead of 1.2, and Test 2 sees 74<!--v test2_version7/passes/1/areas/corrected/visible scale=100--> % of its area instead of 78 %. The place is now given with an uncertainty of about 10 km |
| S6 | Major | "We see nothing where the wind at 12 to 16 km would have carried debris" is wrong | **Fixed.** The sentence is gone. The paper compares the cloud with a whole column of debris instead: its middle would lie 20<!--v summary/average_cloud/0.6_mt/miss_km--> km away, in air of 218<!--v summary/average_cloud/0.6_mt/air_k--> K. The correct part of the argument stays in the limitations: a thick top above 12 km would look colder than this cloud |
| S7 | Major | A public source that could settle the question is not mentioned: the Japanese satellite GMS-1 | **Fixed as far as we can.** It is in the limitations and the README. Rules for its pictures were fixed before any of them was seen. The scans must be asked for by a person, so this is left to the author |
| S8 | Major | The paper does not say what was known before the rules were written | **Fixed.** A paragraph in "Rules first, data second" lists it, and the abstract says that the older balloon data had led us to expect the fit of the wind |
| S9 | Major | By the letter of the rules Test 2 is a fail, and the abstract and the README do not say so | **Fixed.** Both now say it, with the odds that follow from it: 28<!--v verdict/provisional/hirs_rule_as_written/central scale=100--> and 4<!--v verdict/provisional/hirs_rule_as_written/least scale=100--> %. The scorecard has a column for it. We settled in Addendum 7 that a good verdict must hold under both readings |
| S10 | Major | "It fits best at a height of 11 km" is the edge of the window, not the best fit | **Fixed.** The paper says so and names the best height of all, 17.5<!--v summary/wind_best_of_all/release_km digits=1--> km. A hidden limit in `code/summary.py` is gone |
| S11 | Minor | The rate with loose isolation is 5.0 %, not 4.0 % | **Fixed.** The program did not follow our own rule. Now 34<!--v extra_avhrr/sharp/afternoon_loose/hits--> of 685<!--v extra_avhrr/sharp/afternoon_loose/trials-->, and the paper gives the depth of the deepest of them |
| S12 | Minor | "No result changed its category" is not true for version 7 | **Fixed.** The paper names the one result that depends on the version of the position |
| S13 | Minor | Test 2 is worded too strongly | **Fixed.** The chance of one half, the contrast in both passes and the place that was not seen at 02:57 are all in the text |
| S14 | Minor | The image already says something about the moisture, and the paper does not report it | **Fixed**, see B13. The reviewer's own rough reading, no dryer than usual, points the same way |
| S15 | Minor | The pass of Test 5 bends its own rule | **Fixed.** The paper calls it a soft pass and says what it rests on |
| S16 | Minor | "Alone in a clear sky" is too much | **Fixed.** The words are gone. The paper gives the distances of the other clouds: a large one begins about 320 km to the south, and 560 km to the east-southeast it is as cold as ours |

What the reviewer said without a number:

| # | Point | Answer |
|---|---|---|
| S17 | Its own probability is about 75 %, and "undetermined" is right | Reported here. We do not replace the odds of the fixed rules by a new judgement, ours or the reviewer's. Its value lies inside the range that the abstract gives |
| S18 | The strongest argument against the claim: nature did almost the same thing the day before, nothing excludes a second time, and the two heights disagree | The first is S1. The second is now said under Test 2: we have no image between 02:57 and 06:34. The third no longer holds: with the corrected temperature the two heights agree within its wide range |
| S19 | The paper is unfair to its own claim: the odds give no credit for the clear sky before the test, for the depth of the cloud or for its clean surroundings | Answered. The paper reports that 98<!--v test2_version7/paths_seen_clear/corrected scale=100--> % of the paths were seen clear, and what the odds would be if the depth counted. Neither enters the odds, because the rules do not allow it |
| S20 | The program of the stand-in was changed after its images were opened. It was a true repair, but the log should say so | Fixed. The log has an entry: opened at 09:00:17 UTC, corrected at 09:25:44, result at 09:47. No rule changed |
| S21 | The strip was worked out with the slant of the cloud instead of that of ground zero | Left as it is. The reviewer finds a share of 8.6 to 9.1 % instead of our 9.3<!--v test1_wind/strip/share_upwind scale=100 digits=1--> %, so the result is the same |

### 2.2 History, sources and repository

| # | Grade | Point | Answer |
|---|---|---|---|
| H1 | Fatal | The paper is wrong about which heights fit the wind, first of all in the abstract | **Fixed.** See S6 and S10. The abstract no longer names a height for the wind. The text lists all heights that fit: 11 to 12.5 km and 14.5 to 18 km. PREDICTIONS.md has a dated note, its old text stays |
| H2 | Major | By the rules as registered, Test 2 is a fail | **Fixed.** See S9 |
| H3 | Major | The stand-in for Test 3 would not pass Test 3 | **Fixed.** See S3a |
| H4 | Major | The test that matters most could have been run, and the reason given for not running it is not right | **Fixed in part.** The count of files was wrong and is corrected (S3e). The reason is now stated plainly: the download needs the personal NASA login of the author, and the author's rule is that no program may enter it. The same holds for the original NOAA-6 file at EUMETSAT, which the paper now cites. Both downloads are prepared. The reviewer advises to publish only after Test 3. That decision is the author's |
| H5 | Major | GMS-1 is not mentioned | **Fixed as far as we can.** See S7 |
| H6 | Major | "Rules first, data second" is told too simply | **Fixed.** See S8. "What would have proved us wrong" says as well that we had a fair idea of the answer for the winds and the records |
| H7 | Major | The paper leaves out the eyewitness in its own records and says that nothing is recorded about the first hours | **Fixed.** The memoir is in the section on that day, with the height of 2 km, the time that is half an hour off and the slowly drifting cloud. Test 5 says that it would fail if the memoir counted |
| H8 | Major | The paper gives one later figure for the yield where the literature has several | **Fixed.** It gives 0.6, 0.7, 0.73 and 1.15 megatons with the range, and the average base and top of a cloud for the smallest and the largest of them |
| H9 | Major | The passage on satellites leaves out Vela and does not credit the finder of the Apollo 8 pictures | **Fixed.** Both sentences on Vela 6911 are in, the finder is named, and so are the two people who checked the pictures |
| H10 | Major | The number checker does not do what the paper says. Planted errors went through | **Fixed.** Every number from a source or a rule now has a row in `paper/stated_numbers.csv` with the page or the sentence where it stands, and the checker compares text and table. The numbers of the independent session are read from its own file (`code/blind.py`). We planted eight errors of the same kinds, and it noticed all eight. What it cannot do is read the source itself |
| H11 | Major | This file was not finished, and two points were missing | **Fixed.** Section 2 is here, the missing points are B13 and B14, and the number of sessions is corrected |
| H12 | Minor | Flight levels are given as if they were the heights of the debris | **Fixed.** The paper says that the flights over America took no samples below 11.3 km |
| H13 | Minor | A wrong name in the references: it is William K. Roberts | **Fixed** |
| H14 | Minor | Four statements about sources are not quite right | **Fixed.** Gupta's fixed point and the British places are named. The reference event of the seismological centre is named. The paper no longer says that the lists give no origin, and the table of numbers names the origin that Lipikhina and others give. The abstracts of Bauer and of the Nimbus 4 study are quoted for what they say. The EUMETSAT guide is cited |
| H15 | Minor | "All 34 references opened" was not true for 13 of them | **Fixed.** `paper/references_checked.csv` says for each of the 43 references of the new text whether the page itself was opened, and how: 24 by our program, 5 in a browser. 12 journal pages show a check against robots or did not answer, and there an open copy or a record with the title was read instead. For 2 data records NOAA's server was out of order, but the data files themselves name their version |
| H16 | Minor | "No result changed its category" | **Fixed.** See S12 |
| H17 | Minor | Three wrong statements in the logs | **Fixed** with dated corrections in DECISIONS.md and in `data/README.md` |
| H18 | Minor | "220 searches in five languages" counts too much | **Fixed.** Now "about 200 searches, most of them in English" |
| H19 | Minor | Papers on this very test are missing | **Fixed.** Mason, Sadasivan and Mishra, and Momoshima and Takashima are cited |
| H20 | Minor | Two displays mislead: Figure 3 and Table 2 | **Fixed.** The caption says that the place of the cloud depends on its height. Table 2 gives the time of the rule for the moisture |
| H21 | Minor | Wording that contradicts itself or loses a reader who is not a specialist (ten places) | **Fixed**, all ten. In the paper: "at half past noon" instead of "on the morning", no "small cloud", the strip of 1.6<!--v summary/strip_kelvin digits=1--> K against 4 K explained, "the prompt that started it". In the README: whose area is meant in Test 2, what an imagined test is, that Test 4 could not have found anything, 10 % instead of 30 %, and "by any country" |
| H22 | Minor | Three things that a reader should hear from the paper: the times of opening are our own statement, the whole history covers a few hours, and the commits name only the author | **Fixed.** The first is in the caption of Table 2, the other two in "How AI was used". The log says it in plain words |

What the reviewer said without a number:

| # | Point | Answer |
|---|---|---|
| H23 | The 0.8 km in the Los Alamos list may be the height of the ground, not of the burst | Possible. We cannot tell. The paper says that there is no official or measured height, and gives all that we found |
| H24 | H. Zhang's book of 2025 is the source to check for burst height and yield | Not read by us either. Nothing in the paper rests on it |
| H25 | Built on one Mac only. The comparison to one part in a million may fail elsewhere | Agreed. The README names the one system on which it was tested |
| H26 | A path to Python in `rebuild.sh` belongs to one machine, and the commit times show the author's time zone | Left as it is. The path is one of several that are tried, and does no harm where it is missing |
| H27 | No earlier report of this cloud was found, in searches in six languages | This agrees with our own search. The paper says "as far as we could find" |
