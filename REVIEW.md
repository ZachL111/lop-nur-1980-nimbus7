# Review

Three sessions of Claude that had not seen the work checked it: one analysed the raw file again, two reviewed the finished repository. All ran the same model as the work itself (Claude Opus 5.6), so they may share its blind spots. No outside expert has reviewed anything here. Every point they raised is listed below with our answer.

## 1. Independent re-analysis of the raw file

One session received the raw file of orbit 9992, NASA's description of the format and a neutral task: decode the file, look for isolated cold patches over land, check the geometry, and find the height and the true place of the strongest ones. It did not receive our numbers, code, pictures or conclusions. We meant it to be blind. It was blind to our results but not to the question (see B7), so we call it independent. The task is in [review/blind/task.md](review/blind/task.md), its report in [review/blind/report.md](review/blind/report.md), its programs next to it.

### What it confirms

| Item | Independent session | This work |
|---|---|---|
| Time of the coldest sample | 06:34:15 UTC, scan 3049, sample 23 (counted from 1) | the same (scan 3048, sample 22, counted from 0) |
| Coldest reading | 229.5 K | 229.5 K |
| Samples more than 13 K colder than the surroundings | 23 | 23 |
| Cloud temperature from both channels | 226 K | 225 K |
| Middle of the cloud, for a top at 10 km | 40.23 N, 91.29 E | 5.8 km from there |
| Nearest other cloud | 248 km away | 258 km away (colder than 270 K) |
| A fault of the instrument? | No: eight scans in a row, both channels, no copied samples | No, for the same reasons |

### Points raised, and our answers

| # | Point | Answer |
|---|---|---|
| B1 | The positions in the file must be moved by 27 km east and 10 km north at this cloud | **We were wrong.** Our first version moved the cloud by only 9 km east and 3 km north. The comparison showed three effects that we had missed: the clock that restarts inside every scan line, the slanted view of high ground, and the warmth of sunlit slopes. With them we find 31 km east and 9 km north. All tests were run again. None changed its category, but the wind fits less well than before (1.19 sigma instead of 0.74). The first version can still be run, and its results are in `results/first/` |
| B2 | Every 34th place in a scan line holds a copy of its neighbour, and the samples run ahead inside each frame of the telemetry | Now part of `code/scene.py`. Checked on the edge of the Earth's disc, which is not used to set the rule: the scatter falls from 0.73 to 0.05 samples. The independent session finds 0.78 and 0.09 with its own method |
| B3 | The top of the cloud is at 10.5 km, and between 8.5 and 11.8 km for other standard atmospheres | It used standard atmospheres on purpose. Its cloud temperature is almost ours. In the air of that day the same temperature lies at 9.4 km. So this does not close the gap between the wind, which fits best at 11 km, and the temperature, which points to 9.5 km. The paper says that this counts against the claim |
| B4 | If the particles in the cloud are very small, the true top is higher than both of us say | Agreed, and stated in the paper. We cannot show that they were |
| B5 | The cloud passes only the second version of its search rule. The first version cut off the edge of the view, and the change was made after the region had been recognised | Stated in the paper. We do not use its ranking in the odds. Our own patch finder was fixed before the tests and finds the cloud without changes |
| B6 | The first place of the cloud in its list depends on a size limit of 150 km. Two longer cloud groups (near 3 S, 78 W and 17 N, 98 W) have a little more contrast | Added to the paper. Our finder limits the area, not the length. How often nature makes such patches in this region is the subject of Test 3 |
| B7 | It was not blind to the question: a text passed on by the tool that started it named the question. It also knows from general knowledge where Lop Nur is | True, and stated in the paper. We had not intended it. It had not seen any of our results |
| B8 | Good landmarks near the cloud are few. The correction leans on landmarks more than 500 km away | Our fit uses all clear land within 650 km. Other choices in the fit move the cloud by up to 7 km. The error that Test 1 allows (22.6 km east to west, 21.7 km north to south) was fixed beforehand and is larger |
| B9 | One view cannot tell the length of the cloud from its depth | Agreed. It is the second point in the limitations |
| B10 | A faint cooler strip runs from the cloud toward the west-northwest, past ground zero. It attaches no weight to it, because other low ground is just as cool | We do. A rule for this strip was fixed before the winds were opened, and it lowers the odds (factor 0.6). It can never raise them |
| B11 | The cloud is a streak, 150 km long and 48 km wide, drawn out toward 103 degrees | Added to the paper, together with the line along which debris would lie. It would fit, but cirrus is drawn out by the same winds and we noticed it only afterwards, so it does not count |
| B12 | The file alone does not say what made the cloud | Agreed. That is what the five tests are for |

## 2. Hostile review of the repository

To follow.
