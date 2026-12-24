# A candidate nuclear test cloud in a weather satellite image of 16 October 1980

On 16 October 1980 China exploded a nuclear weapon in the air above Lop Nur, the last test of any country in the atmosphere. About two hours later the American weather satellite Nimbus 7 took a heat picture of the region, and it shows one small, very cold cloud, alone in a clear sky, 145 km<!--v summary/cloud_km--> from the place of the explosion. We asked whether it is the cloud of the test: the winds and the records of the time allow it, but the most important check still waits for data, so our answer for now is that we do not know yet.

![The cloud in the Nimbus 7 image, and its place on a map](figures/fig1_cloud.png)

Dark is cold. The orange cross is the place of the explosion, the orange dot is the cloud.

## Verdict: undetermined

| | Central assumptions | Least favourable assumptions |
|---|---|---|
| Provisional probability that it is the cloud of the test | 95 %<!--v verdict/provisional/central scale=100--> | 69 %<!--v verdict/provisional/least scale=100--> |

This probability is provisional. It uses a stand-in for Test 3 and leaves out the moisture of the air. By the rules that we fixed in advance, no verdict other than undetermined is possible until Test 3 has its data. The assumption that moves the result most is the chance that such a cloud can still be seen after two hours. Nobody has measured it. If it is 0.1 instead of 0.3, 95 %<!--v verdict/provisional/central scale=100--> becomes 84 %<!--v summary/if_the_main_assumption_is_worse scale=100-->.

One of our rules was faulty, the one for a second instrument in Test 2. Taken exactly as we first wrote it, Test 2 is a FAIL and the probability is 28 %<!--v verdict/provisional/hirs_rule_as_written/central scale=100-->, or 4 %<!--v verdict/provisional/hirs_rule_as_written/least scale=100--> with the least favourable assumptions. The paper says what was wrong with the rule and gives both results.

| Test | Result | In short |
|---|---|---|
| 1. The air | UNCLEAR | Wind from a height of 11 km<!--v test1_wind/best/release_km--> ends 26 km<!--v test1_wind/best/miss_km--> from the cloud, which fits. The moisture of the air has not been looked at yet |
| 2. The image before the test | UNCLEAR | Another satellite saw 78 %<!--v test2_version7/passes/1/areas/corrected/visible scale=100--> of the area before the test, and no cold cloud in it. Our rule asks for 80 %. With the faulty rule as first written: FAIL |
| 3. How often nature makes such a cloud there | NO DATA | Waits for 153<!--v summary/thir_files_beside_ours--> files from NASA. On two other satellites it happened in 1.2 %<!--v extra_avhrr/sharp/afternoon/rate scale=100 digits=1--> of imagined tests |
| 4. Ozone on the next day | NEUTRAL | No signal could be expected, and none was found |
| 5. The records of the time | PASS | A news story put the main cloud at 9.1<!--v test5_records/main_layer_km/0 digits=1--> to 12.2 km<!--v test5_records/main_layer_km/1 digits=1--> two days later |

The whole story, with everything that speaks against the claim, is in the paper: [paper/paper.pdf](paper/paper.pdf). It is a preprint and has not been peer reviewed.

## Rebuild everything

```sh
git clone https://github.com/ZachL111/lop-nur-1980-nimbus7
cd lop-nur-1980-nimbus7
./rebuild.sh
```

It needs Python 3.12 or newer and, the first time, the internet for five Python packages. It computes every number and figure from the files in `data/`, builds the paper, compares each result with the one in this repository and each number in the text with the results. The exit code is 0 only if all of them agree. No account is needed, and nothing is downloaded except the packages.

## What is still open

Two sets of files would settle most of what is open. Both are free but need an account.

1. The images of the same satellite from three Octobers (NASA). They are needed for Test 3 and for the moisture in Test 1. `python code/fetch_thir.py` downloads them, `python code/finish_tests.py` does the rest in the right order.
2. The original NOAA-6 orbit file of 02:57 UTC (EUMETSAT). It shows the whole search area of Test 2. `python code/test2_orbits.py cut FILE` takes in the file, `./rebuild.sh` works out the result. The name of the file and our rules for it are in Addendum 6 of [PREDICTIONS.md](PREDICTIONS.md).

## What is where

| Place | What it holds |
|---|---|
| [paper/](paper/) | The paper, its source, and a list of all references with the date on which each link was opened |
| [PREDICTIONS.md](PREDICTIONS.md) | What each test should show, the pass and fail rules and the odds, all fixed before the data of that test were opened. Later additions carry their time |
| [results/](results/) | Every computed number. `timeline.json` shows that the rules came before the data. `first/` holds the results with our first, wrong position of the cloud |
| [REVIEW.md](REVIEW.md) | Three checks by sessions of Claude that had not seen the work, and our answer to every point |
| [DECISIONS.md](DECISIONS.md) | Choices we made and errors we found, with the reasons |
| [code/](code/), [tools/](tools/) | The programs. Each says at its top what it does |
| [data/](data/) | The two raw image files, small extracts of all other data, checksums, and where everything came from |

## How this was made

Claude, an AI model made by Anthropic, found the cloud in old satellite images, did the analysis and wrote the text. The author set the question and the conditions and decides what is published. No outside expert has reviewed the work. If you find a mistake, please open an issue.

## Licences and credits

Programs: MIT ([LICENSE](LICENSE)). Text and figures: CC BY 4.0 ([LICENSE-text.txt](LICENSE-text.txt)). The data belong to their archives, see [data/README.md](data/README.md). This work contains modified Copernicus Climate Change Service information, 2026. Neither the European Commission nor ECMWF is responsible for any use that may be made of the Copernicus information or data it contains.
