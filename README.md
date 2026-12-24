# A candidate nuclear test cloud in a weather satellite image of 16<!--f rules--> October 1980

On 16<!--f rules--> October 1980 China exploded a nuclear weapon in the air above Lop Nur, the last nuclear test in the atmosphere by any country. About two hours later the American weather satellite Nimbus 7 took a heat picture of the region, and it shows a very cold cloud, with clear sky around it, about 150 km<!--v summary/cloud_km digits=-1--> from the place of the explosion. We asked whether it is the cloud of the test: the winds and the records of the time allow it, but a natural cloud passed almost the same place on the day before, and the most important check still waits for data, so our answer for now is that we do not know yet.

![The cloud in the Nimbus 7 image, and its place on a map](figures/fig1_cloud.png)

Dark is cold. The orange cross is the place of the explosion, the orange dot is the cloud.

## Verdict: undetermined

| Provisional probability that it is the cloud of the test | Central assumptions | Least favourable assumptions |
|---|---|---|
| Our rules exactly as we fixed them in advance | 28 %<!--v verdict/provisional/hirs_rule_as_written/central scale=100--> | 4 %<!--v verdict/provisional/hirs_rule_as_written/least scale=100--> |
| With one faulty rule corrected, after we had seen its data | 95 %<!--v verdict/provisional/central scale=100--> | 69 %<!--v verdict/provisional/least scale=100--> |

The faulty rule is for a second instrument in Test 2. It took warm desert for a cold cloud, so the second row is closer to what we think. But a rule that is corrected after the fact is worth less than one that was right from the start. We will call the claim supported only if it holds in both rows.

Both rows use a stand-in for Test 3 and leave out the moisture of the air. By our rules no verdict other than undetermined is possible until Test 3 has its data.

The second row also looks more certain than it is.

- The weakest number in it is the chance that such a cloud can still be seen after two hours. Nobody has measured it. We assume 30 %<!--v verdict/visible/central scale=100-->. With 10 %<!--v verdict/visible/least scale=100--> instead, 95 %<!--v verdict/provisional/central scale=100--> becomes 84 %<!--v summary/if_the_main_assumption_is_worse scale=100-->.
- Other choices that a careful reader could defend move the 95 %<!--v verdict/provisional/central scale=100--> to between 82<!--v verdict/provisional/range/central/low scale=100--> and 99 %<!--v verdict/provisional/range/central/high scale=100--> if they are made one at a time, and the 69 %<!--v verdict/provisional/least scale=100--> to between 36<!--v verdict/provisional/range/least/low scale=100--> and 83 %<!--v verdict/provisional/range/least/high scale=100-->. The two worst together give 54<!--v verdict/provisional/two_at_once/central/low scale=100--> and 12 %<!--v verdict/provisional/two_at_once/least/low scale=100-->.

| Test | Result | In short |
|---|---|---|
| 1. The air | UNCLEAR | Of the heights where our rule looks, air from 11 km<!--v test1_wind/best/release_km--> comes closest. It ends 34 km<!--v test1_wind/best/miss_km--> from the cloud, which fits. Air from higher up fits as well. The moisture of the air at the cloud has not been looked at yet. The image hints that the air was moist, and that would speak against the claim |
| 2. The image before the test | UNCLEAR, or FAIL with the faulty rule | Another satellite saw 74 %<!--v test2_version7/passes/1/areas/corrected/visible scale=100--> of the area where a natural cloud would have been before the test, and no cold cloud in it. Our rule asks for 80 %<!--f rules--> |
| 3. How often nature makes such a cloud there | NO DATA | Needs 155<!--v summary/thir_files/wanted--> files from NASA. We have never opened 147<!--v summary/thir_files/never_opened--> of them. The stand-in: we imagined 678<!--v extra_avhrr/sharp/afternoon/trials--> tests on other days in the images of two other satellites, and asked each time whether a natural cloud would have been taken for the test cloud. That happened in 1.2 %<!--v extra_avhrr/sharp/afternoon/rate scale=100 digits=1--> of them. By our own rule even this would be unclear, because one of those clouds was very cold |
| 4. Ozone on the next day | NEUTRAL | The signal to be expected was far too weak to be found, so this test could not tell us anything |
| 5. The records of the time | PASS | A news story two days later put the main cloud at 9.1<!--v test5_records/main_layer_km/0 digits=1--> to 12.2 km<!--v test5_records/main_layer_km/1 digits=1-->. It does not name its source |

The whole story, with everything that speaks against the claim, is in the paper: [paper/paper.pdf](paper/paper.pdf). It is a preprint and has not been peer reviewed.

## Rebuild everything

```sh
git clone https://github.com/ZachL111/lop-nur-1980-nimbus7
cd lop-nur-1980-nimbus7
./rebuild.sh
```

It needs Python 3.12 or newer and, the first time, the internet for five Python packages. It computes every number and figure from the files in `data/` and builds the paper. Then it compares each result with the one in this repository, the computed numbers in the text with the results, and the other numbers, dates and number words with tables that say where they come from. The exit code is 0 only if all of them agree. No account is needed, and nothing is downloaded except the packages. We ran it on one computer, a Mac with an Apple chip and Python 3.12.16.

The packages go into the folder `.venv`. After the first rebuild, start the single programs with `.venv/bin/python`. For example, `.venv/bin/python tools/test_checker.py` plants errors in a copy of the text and shows which of them the comparison notices.

## What is still open

Three sources could settle most of what is open. By our rules the claim can be called supported only if the first two arrive and turn out well.

1. NASA has the images of the same satellite from three Octobers. We knew 8<!--v summary/thir_files/known--> of the 155<!--v summary/thir_files/wanted--> files, whole or in part, before we wrote the rules. The other 147<!--v summary/thir_files/never_opened--> have never been opened. They are free but need a personal login, and the author has not downloaded them yet. Test 3 and the moisture in Test 1 wait for them. `.venv/bin/python code/fetch_thir.py` downloads them, `.venv/bin/python code/finish_tests.py` does the rest in the right order.
2. EUMETSAT has the original NOAA-6 orbit file of the last pass before the test, free with an account. It should show the whole search area of Test 2. We have not seen it. `.venv/bin/python code/test2_orbits.py cut FILE` takes in the file, `./rebuild.sh` works out the result. The name of the file is in Addendum 6 of [PREDICTIONS.md](PREDICTIONS.md).
3. The Japan Meteorological Agency has scanned the films of its weather satellite GMS-1, which photographed this side of the Earth every three hours. There should be pictures from about two hours before the test and one hour after it. We have not seen them. The agency gives them out on request.

Our rules for all three were fixed before any of these pictures were opened, apart from the 8<!--v summary/thir_files/known--> files that we knew. They are in [PREDICTIONS.md](PREDICTIONS.md).

## What is where

| Place | What it holds |
|---|---|
| [paper/](paper/) | The paper, its source, a list of all references with the result of our check of each link, and the tables that say what each number in the text is and where it comes from |
| [PREDICTIONS.md](PREDICTIONS.md) | What each test should show, the pass and fail rules and the odds, all fixed before the data of that test were opened. Later additions carry their time |
| [results/](results/) | Every computed number. `timeline.json` shows that the rules came before the data. `first/` and `second/` hold the results with our two earlier, wrong positions of the cloud |
| [REVIEW.md](REVIEW.md) | The points of five sessions of Claude that had not seen the work, with our answers. Their full reports are in [review/](review/) |
| [DECISIONS.md](DECISIONS.md) | Choices we made and errors we found, with the reasons |
| [code/](code/), [tools/](tools/) | The programs. Each says at its top what it does |
| [data/](data/) | The raw image files, small extracts of all other data, checksums, and where everything came from |

## How this was made

Claude, an AI model made by Anthropic, found the cloud in old satellite images, did the analysis and wrote the text. The author set the question and the conditions and decides what is published. No outside expert has reviewed the work. If you find a mistake, please open an issue.

## Licences and credits

Programs: MIT ([LICENSE](LICENSE)). Text and figures: CC BY 4.0 ([LICENSE-text.txt](LICENSE-text.txt)). The data belong to their archives, see [data/README.md](data/README.md). This work contains modified Copernicus Climate Change Service information, 2026. Neither the European Commission nor ECMWF is responsible for any use that may be made of the Copernicus information or data it contains.
