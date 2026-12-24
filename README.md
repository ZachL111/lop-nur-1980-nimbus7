# A candidate nuclear test cloud in a weather satellite image of 16<!--f rules--> October 1980

On 16<!--f rules--> October 1980 China exploded a nuclear weapon in the air above Lop Nur, the last such test by any country, and about two hours later the American weather satellite Nimbus 7 took a heat picture that shows a very cold cloud about 150 km<!--v summary/cloud_km digits=-1--> away, with clear sky around it. The last image from before the test shows the whole area from which the wind could have brought a natural cloud, and there was no cold cloud in it. The winds and the records of the time fit the test, and natural ice clouds rarely stand in such a place. But they can look the same, and our sources do not agree on whether the air was too dry for one. So it is probably the cloud of the test, but this is not proven.

![The cloud in the Nimbus 7 image, and its place on a map](figures/fig1_cloud.png)

Dark is cold. The orange cross is the place of the explosion, the orange dot is the cloud.

## Verdict: supported, not confirmed

| Probability that it is the cloud of the test | Central assumptions, our best estimates | Least favourable assumptions |
|---|---|---|
| By the rules that we fixed in advance | 99 %<!--v verdict/central scale=100--> | 88 %<!--v verdict/least scale=100--> |

By these rules, supported means at least 90 %<!--f rules--> with the central assumptions and no failed test. Confirmed would need 99 %<!--f rules--> and 90 %<!--f rules-->, and Tests 1, 2 and 3 passed. Test 3 is not passed.

The 99 %<!--v verdict/central scale=100--> looks more certain than it is. It says what follows from our own assumptions.

- The weakest number in it is the chance that such a cloud can still be seen after two hours. Nobody has measured it. We assume 30 %<!--v verdict/visible/central scale=100-->. With 10 %<!--v verdict/visible/least scale=100--> instead, 99 %<!--v verdict/central scale=100--> becomes 97 %<!--v verdict/central_if_seen_less scale=100-->.
- Other choices that a careful reader could defend move the 99 %<!--v verdict/central scale=100--> to between 96<!--v verdict/range/central/low scale=100--> and 99.9 %<!--v verdict/range/central/high scale=100 digits=1--> if they are made one at a time, and the 88 %<!--v verdict/least scale=100--> to between 65<!--v verdict/range/least/low scale=100--> and 95 %<!--v verdict/range/least/high scale=100-->. The two worst together give 87<!--v verdict/two_at_once/central/low scale=100--> and 40 %<!--v verdict/two_at_once/least/low scale=100-->, and then the verdict would be undetermined.
- "Least favourable" is the name of one set of values that we fixed beforehand. Worse cases can be thought of, as these numbers show.

The verdict was undetermined until the last file came, the original recording of the image from before the test. Until then we had only 74 %<!--v test2_version7/passes/1/areas/corrected/visible scale=100--> of the area, and a rule for a second instrument that turned out to be faulty: it took warm desert for a cold cloud. By the rules as they then stood the probability was 32 %<!--v verdict/before_the_orbit_file/hirs_rule_as_written/central scale=100--> (11 %<!--v verdict/before_the_orbit_file/hirs_rule_as_written/central_if_seen_less scale=100--> with the lower chance to be seen). With the faulty rule corrected, after we had seen its data, it was already 98 %<!--v verdict/before_the_orbit_file/central scale=100--> (94 %<!--v verdict/before_the_orbit_file/central_if_seen_less scale=100-->). So the recording changed the verdict more than the probability.

That original recordings would replace the faulty result, whatever they showed, was fixed before we opened the data of that second instrument. But the rule then named the recordings of both NOAA-6 passes of that morning. That the later one is enough we fixed only after we knew the faulty result, though seven hours before we opened the recording. How to read it, and what each answer would mean, was on GitHub before we opened it. With a cloud like ours in the area the probability would now be 32 %<!--v verdict/before_the_orbit_file/if_the_noaa6_file_shows/a_similar_cloud/central scale=100--> (11 %<!--v verdict/before_the_orbit_file/if_the_noaa6_file_shows/a_similar_cloud/central_if_seen_less scale=100-->). That was unlikely, because the public record had already shown most of the area clear.

By the faulty rule the earlier pass fails too, and its original recording is still missing. If that fail counted, the probability would be 32 %<!--v verdict/before_the_orbit_file/hirs_rule_as_written/central scale=100--> (11 %<!--v verdict/before_the_orbit_file/hirs_rule_as_written/central_if_seen_less scale=100-->) and the verdict undetermined. We do not count it, because the public record shows clear ground at the places in question.

Two natural clouds are the best arguments against the claim. One, from October 1979, looks much like ours. The other passed nearly the same place at nearly the same hour on the day before the test. Against the desert it stood out half as much as ours.

| Test | Result | In short |
|---|---|---|
| 1. The air | PASS | Of the heights where our rule looks, only air from 11 km<!--v test1_wind/best/release_km--> fits. It ends 34 km<!--v test1_wind/best/miss_km--> from the cloud. Air from lower down misses the cloud, and air from most greater heights fits as well. And in the weather data the air at the cloud is drier than at most natural clouds. Its humidity over ice, which tells how close the air is to forming ice cloud, is 60 %<!--v test1_moisture/rh_max_at_cloud-->. Our limit, taken from 484<!--v test1_moisture_rule/natural_patches--> natural clouds, is 74 %<!--v test1_moisture_rule/threshold_rh_percent-->. The satellite itself points to somewhat moister air, which could lie above the limit |
| 2. The image before the test | PASS | Another satellite, NOAA-6, passed 93<!--v test2_orbits/passes/1/minutes_before_test--> minutes before the explosion. Its image shows 100 %<!--v test2_orbits/passes/1/visible scale=100--> of the area where a natural cloud would have been, and no cold cloud in it. Our rule asks for 80 %<!--f rules-->. From the 3.6<!--v summary/noaa6_second/hours_before_our_image--> hours between this image and ours we have none, so a natural cloud could still have formed then |
| 3. How often nature makes such a cloud there | UNCLEAR | In the images of three Octobers we imagined 1,604<!--v test3_placebo/primary/trials--> tests at other times and places and asked each time whether a natural cloud would have been taken for the test cloud. That happened in 1.0 %<!--v test3_placebo/primary/rate scale=100 digits=1--> of them, which is rare enough for our rule. But two of these natural clouds stood out from the ground almost as much as ours, and our rule does not allow that |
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

The 155<!--v summary/thir_files/wanted--> original image files of Test 3 are too large for this repository. It holds the grids and lists that we made from them. NASA gives the files out free of charge after a personal login: `.venv/bin/python code/fetch_thir.py` downloads them, `.venv/bin/python code/placebo.py passes` makes the grids again.

The packages go into the folder `.venv`. After the first rebuild, start the single programs with `.venv/bin/python`. For example, `.venv/bin/python tools/test_checker.py` plants errors in a copy of the text and shows which of them the comparison notices.

## What is still open

Two sources are still missing. By our rules they cannot raise the probability. They can only leave it as it is or lower it.

The first is the original recording of an earlier NOAA-6 pass, more than three hours before the test. We have only the public version, which shows 24 %<!--v test2_version7/passes/0/areas/corrected/visible scale=100--> of its search area. EUMETSAT gives the original to registered users. By our rule a cold cloud in it would change the result of Test 2, and with a cloud like ours the verdict would be undetermined again. Such a cloud could hardly have become ours, though. It would have had to cross the area that the later image shows without any cold cloud.

The second is a set of pictures from Japan. The Japan Meteorological Agency has scanned the films of its weather satellite GMS-1, which took pictures of Asia every three hours. There should be pictures from about two hours before the test and one hour after it. The agency gives them out on request. Our rules for them are fixed, in Addendum 7 of [PREDICTIONS.md](PREDICTIONS.md).

## What is where

| Place | What it holds |
|---|---|
| [paper/](paper/) | The paper, its source, a list of all references with the result of our check of each link, and the tables that say what each number in the text is and where it comes from |
| [PREDICTIONS.md](PREDICTIONS.md) | What each test should show, the pass and fail rules and the odds, all fixed before each new file was opened. Later additions carry their date |
| [results/](results/) | Every computed number. `timeline.json` shows that the rules came before the data. `first/` and `second/` hold the results with our two earlier, wrong positions of the cloud |
| [REVIEW.md](REVIEW.md) | The points of twelve sessions of Claude that had not seen the work, with our answers. Their full reports are in [review/](review/) |
| [DECISIONS.md](DECISIONS.md) | Choices we made and errors we found, with the reasons |
| [code/](code/), [tools/](tools/) | The programs. Each says at its top what it does |
| [data/](data/) | The raw image files, small extracts of all other data, checksums, and where everything came from |

## How this was made

Claude, an AI model made by Anthropic, found the cloud in old satellite images, did the analysis and wrote the text. The author set the question and the conditions and decides what is published. No outside expert has reviewed the work. If you find a mistake, please open an issue.

## Licences and credits

Programs: MIT ([LICENSE](LICENSE)). Text and figures: CC BY 4.0 ([LICENSE-text.txt](LICENSE-text.txt)). The data belong to their archives, see [data/README.md](data/README.md). This work contains modified Copernicus Climate Change Service information, 2026. Neither the European Commission nor ECMWF is responsible for any use that may be made of the Copernicus information or data it contains.
