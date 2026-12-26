# A candidate nuclear test cloud in a weather satellite image of 16 October 1980

**Zachary J. Lewis** | Independent researcher

[zachthinksmedia@gmail.com](mailto:zachthinksmedia@gmail.com) | December 2026

[Read the paper](lop-nur-1980-nimbus7.pdf) | [LaTeX source](lop-nur-1980-nimbus7.tex) | [Verifier](verify.py) | [Data](data/README.md)

## Result

On 16 October 1980 China exploded a nuclear weapon in the air above Lop Nur, the last test of any
country in the atmosphere. Two hours later an infrared image of the weather satellite Nimbus 7 shows a
small, very cold cloud 154 km from ground zero, with clear sky around it.

![Infrared image of 16 October 1980 with the cloud, and the same place on the days around it](figures/figure1.png)

White is cold. The cross is ground zero. The dot is the true place of the cloud for a top at 10.5 km. The
small pictures show the same place on 14, 15 and 17 October, and the ellipse marks where the cloud was on
the 16th.

Is it the cloud of the test? The evidence supports this, but does not confirm it. We set up five tests and
fixed their rules, each time before we opened new data.

- **Wind and humidity: passed.** Air from 11 km above ground zero ends 34 km from the cloud. This fits, but
  only at the edge of the heights that the rule allows. In a weather reanalysis the air there is drier than
  at most natural clouds, but the satellite itself points to moister air.
- **An image before the explosion: passed.** An image from 93 minutes before shows no cold cloud upwind. But
  a natural cloud can form later, and there is no image from the 3.6 hours before ours.
- **Natural clouds: not passed.** In 16 of 1,604 imagined tests at other times and places a natural cloud
  would have fooled us. Two of these stood out almost as strongly as ours, which the rule does not allow.
- **Ozone: no result.** The signal to be expected is much smaller than the usual changes from day to day.
- **Records of the time: passed.** One news story has the main cloud at 9.1 to 12.2 km. It names no source,
  and this test has no weight in the verdict.

These points weaken the claim or leave it open:

- A natural cloud of 28 October 1979 looks much like ours, so its look alone cannot tell what our cloud is.
  Weaker natural clouds stood near the same place on 1, 7 and 15 October 1980.
- How often a test cloud can still be seen after two hours has never been measured. In 1970 an instrument like
  ours on Nimbus 4 [probably saw](https://ntrs.nasa.gov/citations/19760003846) the cloud of a French test
  after three hours, but one case gives no rate. We suppose three cases in ten, and with one in ten the
  evidence is about four times weaker. Three other points could cost as much. We looked at images of four
  Chinese tests, and only this one showed a clear candidate. The air may have been moist after all. And with a
  looser definition of an isolated cloud there are more natural ones. With any one of these four the claim is
  still supported. With two of them the question is undetermined, and with the least favourable values of all
  a natural cloud is the likelier explanation.
- A faint cool strip runs from the cloud over ground zero and beyond it, against the wind. Its far end is not
  there on 14 and 17 October. The thin end of a natural cloud could look like this.
- The rule for a second instrument was faulty and counted warm desert as cloud. This left the question
  undetermined until the original recording of the earlier image came.
- The satellite that took the earlier image had passed once before, at 01:17. Of the area that matters in that
  pass we know only 24 of 100 parts, all clear. With a cloud like ours in the rest the verdict would be
  undetermined.

We found no earlier report of this cloud in about 300 searches.

The rules, the log of all steps and mistakes, all programs, the reviews and the strength of the evidence as a
number are in the [full working record](https://github.com/ZachL111/lop-nur-1980-nimbus7/tree/e6f6f1331392a01bf408ce853cc292dcdcb93568),
the state of this repository at commit e6f6f13. The first rules went to GitHub in
[commit 0dc17b7](https://github.com/ZachL111/lop-nur-1980-nimbus7/commit/0dc17b7e74dbfb0f349cf2cae857869855972c88),
before their data were opened.

## Files

| File | Contents |
|---|---|
| [lop-nur-1980-nimbus7.pdf](lop-nur-1980-nimbus7.pdf), [lop-nur-1980-nimbus7.tex](lop-nur-1980-nimbus7.tex) | The paper and its source |
| [verify.py](verify.py), [verification.txt](verification.txt) | Program that recomputes the numbers in the paper, and its recorded output |
| [requirements.txt](requirements.txt) | The one package that the program needs, NumPy |
| [data/](data/README.md) | Extracts of the satellite images, winds and humidity, natural clouds, imagined tests, ozone and records, with sources, terms and further details |
| [figures/](figures) | The satellite pictures of Figures 1 to 3 |
| [SHA256SUMS](SHA256SUMS) | File hashes for this copy |

## Reproduction

### Rebuild the PDF

Use Tectonic or a standard pdfLaTeX installation. The curves, points and outlines of the figures are drawn
from tables in `data/` during the run.

```sh
tectonic lop-nur-1980-nimbus7.tex
```

or

```sh
pdflatex -halt-on-error lop-nur-1980-nimbus7.tex
pdflatex -halt-on-error lop-nur-1980-nimbus7.tex
```

### Reproduce the numbers

Run the following with Python 3.9 or later:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -I -B verify.py
```

The program reads only the files in `data/`, compares the numbers with the values printed in the paper and
takes a few seconds. We ran it on one computer, a Mac with an Apple chip, with Python 3.9 and 3.12. It
finds the cold patches again, follows the air both ways and counts the hits. The corrected positions of the
samples and the predicted areas of the imagined tests come from the full programs in the record.
[data/README.md](data/README.md) lists the numbers that it cannot check. Expected output is recorded in
[verification.txt](verification.txt).

## Status and disclosure

This is a research preprint. It has not been reviewed by a human expert. Section 8 of the paper lists the
limitations.

Zachary J. Lewis is the sole author. The author credits **Claude Opus 5.6** (Anthropic) as AI research
assistant. AI tools found the cloud, wrote the rules and the programs, ran the tests and prepared the
manuscript under the author's direction. Separate AI sessions repeated parts of the work and looked for
errors. The last one checked nearly the present text.

The code and the text are under the [MIT License](LICENSE). The data keep the terms of their sources, see
[data/README.md](data/README.md).
