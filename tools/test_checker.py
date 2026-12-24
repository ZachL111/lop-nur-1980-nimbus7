"""Does the number checker notice errors? Plant them one at a time in a copy of the text and look.

    python tools/test_checker.py        exit code 0 only if every error of the first list is noticed and the unchanged copy is clean

The second list holds errors that the checker cannot see. They are planted too, and shown to pass, so that nobody takes the checker for more
than it is. People have to read for errors like these.

The copy is made in a temporary folder, so nothing in the repository changes. The PDF in the copy is not built again. That the PDF does not
show a changed number would give every error away, so these messages do not count here.
Most of the errors below are the ones that three reviewers planted (review/hostile/, review/answers/ and review/new_text/). Many went
unnoticed at that time.
"""
import concurrent.futures as cf
import pathlib
import queue
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORKERS = 6
P, M, N, W, L = "paper/paper.typ", "README.md", "paper/stated_numbers.csv", "paper/stated_words.csv", "paper/refs.typ"
CASES = [
    # name of the error, then file, what stands there, what is planted
    ("computed number wrong", (P, '#v("154", "summary/cloud_km")', '#v("164", "summary/cloud_km")')),
    ("computed number rounded too roughly", (P, '#v("154", "summary/cloud_km")', '#v("200", "summary/cloud_km", digits: -2)')),
    ("right number in the place of another", (P, '#v("8", "extra_avhrr/sharp/afternoon/hits")', '#v("7", "extra_avhrr/sharp/by_set/TIROS-N_asc/hits")')),
    ("wrong unit of a computed number", (P, '#v("34", "test1_wind/best/miss_km") km', '#v("34", "test1_wind/best/miss_km") m')),
    ("wrong height of the other session", (P, '#v("9.4", "summary/blind_top_in_air_of_the_day_km")', '#v("8.4", "summary/blind_top_in_air_of_the_day_km")')),
    ("wrong latitude of ground zero", (P, '#f("40.719", "gupta")', '#f("41.719", "gupta")')),
    ("wrong yield from a source", (P, '#f("0.6", "unscear")', '#f("0.9", "unscear")')),
    ("wrong height in a news story", (P, '#f("30,000", "upi18") to #f("40,000", "upi18")', '#f("50,000", "upi18") to #f("60,000", "upi18")')),
    ("wrong unit of a stated number", (P, '#f("40,000", "upi18") feet', '#f("40,000", "upi18") metres')),
    ("rule changed in the text", (P, '#f("80", "rules") % of the area and for no patch', '#f("60", "rules") % of the area and for no patch')),
    ("rule turned round", (P, "Our rule asks for at least #f", "Our rule asks for less than #f")),
    ("rule changed in the text and in the table", (P, '#f("30", "rules")', '#f("35", "rules")'), (N, "rules,30,", "rules,35,")),
    ("number of tests", (P, "We set up five tests", "We set up nine tests")),
    ("number of tests in the text and in the table", (P, "We set up five tests", "We set up nine tests"), (W, "We set up five tests", "We set up nine tests")),
    ("number of Chinese tests looked at", (P, "images of four Chinese tests", "images of two Chinese tests")),
    ("tests needed for the best verdict", (P, "Tests 1, 2 and 3 passed", "Tests 1 and 2 passed")),
    ("chance in words", (P, "passes this test in one case of two", "passes this test in one case of ten")),
    ("years of comparison", (P, "the air in October 1979 or October 1981", "the air in October 1977 or October 1983")),
    ("years in the table of data", (P, "NOAA-6 for October 1980 and NOAA-7 for October 1981", "NOAA-6 for October 1970 and NOAA-7 for October 1971")),
    ("year of an older test", (P, "December 1978", "December 1976")),
    ("hours in words", (P, "still be seen after two hours. We assume", "still be seen after six hours. We assume")),
    ("rule changed in the README", (M, "80 %<!--f rules-->", "60 %<!--f rules-->")),
    ("hours in the README", (M, "about two hours later", "about six hours later")),
    ("interval of the pictures in the README", (M, "every three hours", "every nine hours")),
    ("year in the README", (M, "October 1980 China exploded", "October 1981 China exploded")),
    ("day in the README", (M, "On 16<!--f rules-->", "On 17<!--f rules-->")),
    ("number without a mark", (P, "We set up five tests", "We set up five tests in 90 minutes")),
    ("number without a mark in the README", (M, "about two hours later", "about two hours and 14 minutes later")),
    ("source that is not in the list", (P, '#f("0.6", "unscear")', '#f("0.6", "nobody")')),
    ("result that does not exist", (P, '"summary/cloud_km")', '"summary/cloud_kilometres")')),
    ("sentence deleted, row left behind", (P, "We set up five tests and fixed their rules and odds, each time before", "We fixed their rules and odds, each time before")),
    ("year in the title", ("paper/meta.json", "16 October 1980", "16 October 1981")),
    ("author in the citation file", ("CITATION.cff", "given-names: Zachary J.", "given-names: Zachary")),
    ("year of a reference", (L, "The Space Review, 27 June 2022", "The Space Review, 27 June 2012")),
    ("link of a reference", (L, "thespacereview.com/article/4412/2", "thespacereview.com/article/4411/2")),
    ("name of another satellite", (P, "Studies with Nimbus 4", "Studies with Nimbus 5")),
    ("name of another satellite in the abstract", (P, "Another satellite, NOAA-6", "Another satellite, NOAA-7")),
    ("version of the AI", (P, "Claude Opus 5.6, so", "Claude Opus 4.6, so")),
    ("licence", (P, "the text under CC BY 4.0", "the text under CC BY 3.0")),
    ("version of Python in the README", (M, "Python 3.12 or newer", "Python 3.8 or newer")),
    ("addendum in the README", (M, "Addendum 7", "Addendum 5")),
    ("name of a program in the README", (M, "tools/test_checker.py", "tools/check_tests.py")),
    ("verdict in the abstract", (P, "Our verdict is: supported", "Our verdict is: confirmed")),
    ("verdict in the README", (M, "Verdict: supported", "Verdict: confirmed")),
    ("result of a test in the README", (M, "| 1. The air | PASS", "| 1. The air | FAIL")),
    ("result of the test that is not passed", (M, "makes such a cloud there | UNCLEAR", "makes such a cloud there | PASS")),
    ("number of deep look-alikes in words", (P, "But two of these clouds stood out from the ground", "But three of these clouds stood out from the ground")),
    ("day of the best look-alike", (P, '#f("28", "code") October 1979', '#f("18", "code") October 1979')),
    ("depth of a look-alike", (P, '#v("70", "lookalikes/twin/1/depth_k")', '#v("52", "lookalikes/twin/0/depth_k")')),
    ("twice in place of half", (P, "a natural cloud that stood out half as much", "a natural cloud that stood out twice as much")),
    ("a cloudy area in place of a clear one", (P, "and no cold cloud was in it", "and a cold cloud was in it")),
    ("a cold cloud in place of none in the README", (M, "and no cold cloud in it", "and one cold cloud in it")),
    ("the odds of the time before the last file", (P, '"verdict/central", scale: 100)', '"verdict/before_the_orbit_file/central", scale: 100)')),
]
UNSEEN = [
    # errors that pass: none of them touches a number, a name or a phrase of the tables
    ("could not in place of could", (P, "The wind could have carried air", "The wind could not have carried air")),
    ("the wrong picture", (P, "fig5_placebo.png", "fig4_before.png")),
    ("after in place of before", (P, "each time before we opened new data", "each time after we opened new data")),
    ("a sentence left out", (P, " Nobody has measured the chance that such a cloud can still be seen", " The chance that such a cloud can still be seen")),
    ("the wrong table named", (P, "@tab-odds shows the result", "@tab-score shows the result")),
    ("moist in place of dry", (P, "the air there is drier than at most natural clouds", "the air there is moister than at most natural clouds")),
    ("heads of a table exchanged", (M, "| Central assumptions, our best estimates | Least favourable assumptions |", "| Least favourable assumptions | Central assumptions, our best estimates |")),
    ("a number of a source changed in the text and in the table", (P, '#f("30,000", "upi18") to', '#f("20,000", "upi18") to'), (N, 'upi18,"30,000"', 'upi18,"20,000"')),
]


def run(folder):
    r = subprocess.run([sys.executable, str(folder / "tools" / "check_numbers.py")], capture_output=True, text=True, cwd=folder)
    lines = r.stdout.splitlines()
    if not lines or r.returncode not in (0, 1):
        raise SystemExit("the checker itself broke:\n" + r.stdout[-500:] + r.stderr[-1500:])
    return r.returncode, [x for x in lines[:-1] if not x.startswith("PDF: ") and "the PDF does not show" not in x]


def make_copy(copy):
    copy.mkdir()
    for name in ("paper", "results", "code", "tools"):
        shutil.copytree(ROOT / name, copy / name, ignore=shutil.ignore_patterns("__pycache__"))
    for f in ROOT.rglob("*"):                               # every other file only by its name, because the checker asks whether it is there
        name = f.relative_to(ROOT)
        if f.is_file() and name.parts[0][0] != "." and name.parts[:2] != ("data", "external") and not (copy / name).exists():
            (copy / name).parent.mkdir(parents=True, exist_ok=True)
            (copy / name).touch()
    for name in ("README.md", "REVIEW.md", "PREDICTIONS.md", "DECISIONS.md", "CITATION.cff", "LICENSE", "LICENSE-text.txt", "requirements.txt", "data/README.md", "review/blind/report.md"):
        shutil.copy(ROOT / name, copy / name)


def plant(copy, edits):
    """Put one error into the copy, let the checker look, and take the error out again."""
    before = {f: (copy / f).read_text() for f, _, _ in edits}
    for f, old, new in edits:
        (copy / f).write_text((copy / f).read_text().replace(old, new, 1))
    result = run(copy)
    for f, text in before.items():
        (copy / f).write_text(text)
    return result


def main():
    gone = [f"{name}: no longer in {f}: {old}" for name, *edits in CASES + UNSEEN for f, old, _ in edits if old not in (ROOT / f).read_text()]
    if gone:
        raise SystemExit("The text has changed. Bring these planted errors up to date:\n" + "\n".join(gone))
    missed = seen = 0
    with tempfile.TemporaryDirectory() as t, cf.ThreadPoolExecutor(WORKERS) as ex:
        copies = [pathlib.Path(t) / str(k) for k in range(WORKERS)]         # each worker has its own copy, with one error in it at a time
        list(ex.map(make_copy, copies))
        for code, found in ex.map(run, copies):
            missed += code != 0 or bool(found)
        print(f"unchanged copies: {'clean' if not missed else 'NOT clean'}")
        free = queue.Queue()
        for copy in copies:
            free.put(copy)

        def one(case):
            copy = free.get()
            try:
                return plant(copy, case[1:])
            finally:
                free.put(copy)

        for (name, *edits), (code, found) in zip(CASES + UNSEEN, ex.map(one, CASES + UNSEEN)):
            expected = (name, *edits) in CASES
            ok = code == 1 and bool(found)
            missed += expected and not ok
            seen += ok and not expected
            print(f"{'noticed' if ok else 'MISSED ' if expected else 'passes '}  {name}" + (f": {found[0][:150]}" if found else ""))
        dirty = sum(code != 0 or bool(found) for code, found in ex.map(run, copies))
        print(f"copies put back: {'clean' if not dirty else 'NOT clean'}")
        missed += dirty
    print(f"{len(CASES)} errors planted, {len(CASES) - missed} noticed; {len(UNSEEN)} errors that it cannot see planted, {len(UNSEEN) - seen} passed" if missed <= len(CASES) else "the unchanged copy is not clean")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
