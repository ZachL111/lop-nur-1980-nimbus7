"""Does the number checker notice errors? Plant them one at a time in a copy of the text and look.

    python tools/test_checker.py        exit code 0 only if every error is noticed and the unchanged copy is clean

The copy is made in a temporary folder, so nothing in the repository changes. The PDF in the copy is not built again. That the PDF does not
show a changed number would give every error away, so these messages do not count here.
Most of the errors below are the ones that two reviewers planted (review/hostile/ and review/answers/). Some went unnoticed at that time.
"""
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
P, M, N, W = "paper/paper.typ", "README.md", "paper/stated_numbers.csv", "paper/stated_words.csv"
CASES = [
    # name of the error, then file, what stands there, what is planted
    ("computed number wrong", (P, '#v("154", "summary/cloud_km")', '#v("164", "summary/cloud_km")')),
    ("computed number rounded too roughly", (P, '#v("154", "summary/cloud_km")', '#v("200", "summary/cloud_km", digits: -2)')),
    ("right number in the place of another", (P, '#v("8", "extra_avhrr/sharp/afternoon/hits")', '#v("7", "extra_avhrr/sharp/by_set/TIROS-N_asc/hits")')),
    ("wrong unit of a computed number", (P, '#v("34", "test1_wind/best/miss_km") km', '#v("34", "test1_wind/best/miss_km") m')),
    ("wrong height of the other session", (P, '#v("10.5", "blind_reanalysis/top_km")', '#v("9.5", "blind_reanalysis/top_km")')),
    ("wrong latitude of ground zero", (P, '#f("40.719", "gupta")', '#f("41.719", "gupta")')),
    ("wrong yield from a source", (P, '#f("0.6", "unscear")', '#f("0.9", "unscear")')),
    ("wrong height in a news story", (P, '#f("30,000", "upi18") to #f("40,000", "upi18")', '#f("50,000", "upi18") to #f("60,000", "upi18")')),
    ("wrong unit of a stated number", (P, '#f("40,000", "upi18") feet', '#f("40,000", "upi18") metres')),
    ("rule changed in the text", (P, '#f("80", "rules") %, so', '#f("60", "rules") %, so')),
    ("rule turned round", (P, "our rule asks for #f", "our rule asks for less than #f")),
    ("rule changed in the text and in the table", (P, '#f("30", "rules")', '#f("35", "rules")'), (N, "rules,30,", "rules,35,")),
    ("number of tests", (P, "We fixed five tests", "We fixed nine tests")),
    ("number of tests in the text and in the table", (P, "We fixed five tests", "We fixed nine tests"), (W, "We fixed five tests", "We fixed nine tests")),
    ("number of Chinese tests looked at", (P, "images of four Chinese tests", "images of two Chinese tests")),
    ("tests needed for the best verdict", (P, "Tests 1, 2 and 3 passed", "Tests 1 and 2 passed")),
    ("chance in words", (P, "the chance of that at one half", "the chance of that at one tenth")),
    ("years of comparison", (P, "the air in October 1979 or October 1981", "the air in October 1977 or October 1983")),
    ("years in the table of data", (P, "record for October 1979, October 1980 and October 1981", "record for October 1969, October 1970 and October 1971")),
    ("year of an older test", (P, "December 1978", "December 1976")),
    ("hours in words", (P, "still be seen after two hours. We assume", "still be seen after six hours. We assume")),
    ("rule changed in the README", (M, "80 %<!--f rules-->", "60 %<!--f rules-->")),
    ("hours in the README", (M, "About two hours later", "About six hours later")),
    ("interval of the pictures in the README", (M, "every three hours", "every nine hours")),
    ("year in the README", (M, "October 1980 China exploded", "October 1981 China exploded")),
    ("day in the README", (M, "On 16<!--f rules-->", "On 17<!--f rules-->")),
    ("number without a mark", (P, "We fixed five tests", "We fixed five tests in 90 minutes")),
    ("number without a mark in the README", (M, "About two hours later", "About two hours and 14 minutes later")),
    ("source that is not in the list", (P, '#f("0.6", "unscear")', '#f("0.6", "nobody")')),
    ("result that does not exist", (P, '"summary/cloud_km")', '"summary/cloud_kilometres")')),
    ("sentence deleted, row left behind", (P, "We fixed five tests, with their rules and odds, before", "We fixed them before")),
]


def run(folder):
    r = subprocess.run([sys.executable, str(folder / "tools" / "check_numbers.py")], capture_output=True, text=True, cwd=folder)
    lines = r.stdout.splitlines()
    if not lines or r.returncode not in (0, 1):
        raise SystemExit("the checker itself broke:\n" + r.stdout[-500:] + r.stderr[-1500:])
    return r.returncode, [x for x in lines[:-1] if not x.startswith("PDF: ") and "the PDF does not show" not in x]


def main():
    gone = [f"{name}: no longer in {f}: {old}" for name, *edits in CASES for f, old, _ in edits if old not in (ROOT / f).read_text()]
    if gone:
        raise SystemExit("The text has changed. Bring these planted errors up to date:\n" + "\n".join(gone))
    missed = 0
    with tempfile.TemporaryDirectory() as t:
        copy = pathlib.Path(t) / "copy"
        copy.mkdir()
        for name in ("paper", "results", "code", "tools"):
            shutil.copytree(ROOT / name, copy / name, ignore=shutil.ignore_patterns("__pycache__"))
        (copy / "review" / "blind").mkdir(parents=True)
        for name in ("README.md", "REVIEW.md", "PREDICTIONS.md", "DECISIONS.md", "requirements.txt", "review/blind/report.md"):
            shutil.copy(ROOT / name, copy / name)
        code, found = run(copy)
        print(f"unchanged copy: exit code {code}, {len(found)} problems")
        missed += code != 0 or bool(found)
        for name, *edits in CASES:
            before = {f: (copy / f).read_text() for f, _, _ in edits}
            for f, old, new in edits:
                text = (copy / f).read_text()
                (copy / f).write_text(text.replace(old, new, 1))
            code, found = run(copy)
            ok = code == 1 and bool(found)
            missed += not ok
            print(f"{'noticed' if ok else 'MISSED '}  {name}" + (f": {found[0][:150]}" if found else ""))
            for f, text in before.items():
                (copy / f).write_text(text)
        code, found = run(copy)
        print(f"copy put back: exit code {code}, {len(found)} problems")
        missed += code != 0 or bool(found)
    print(f"{len(CASES)} errors planted, {len(CASES) - missed} noticed" if missed <= len(CASES) else "the unchanged copy is not clean")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
