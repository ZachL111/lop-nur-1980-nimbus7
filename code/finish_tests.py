"""Finish Test 3 and the moisture half of Test 1, once the Nimbus 7 files are here.

    python code/fetch_thir.py        first: downloads the files (free NASA Earthdata login)
    python code/finish_tests.py      then: run it, commit what it asks for, and run it again

It stops once. The limit between moist and too dry air comes from natural clouds in the images of Test 3. The humidity of
16 October 1980 is opened only after that limit is committed to Git, so that it cannot be bent to fit.
Afterwards ./rebuild.sh works out the odds and the verdict. The text of the paper must then be brought up to date by hand:
the number check fails until it is.
"""
import csv
import datetime as dt
import pathlib
import subprocess
import sys

import fetch_thir

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES, DER, OPENED = ROOT / "results", ROOT / "data" / "derived", ROOT / "data" / "manifest" / "opened.csv"
LIMIT = RES / "test1_moisture_rule.json"


def run(*cmd):
    print(">", " ".join(cmd), flush=True)
    subprocess.run([sys.executable, *cmd], cwd=ROOT, check=True)


def opened(test, what, when, how):
    """Note when the data of a test were first opened."""
    rows = list(csv.reader(open(OPENED)))
    if not any(r[0] == test for r in rows):
        with open(OPENED, "a", newline="") as f:
            csv.writer(f, lineterminator="\n").writerow([test, what, when.strftime("%Y-%m-%dT%H:%M:%S"), how])


def committed(path):
    git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
    name = str(path.relative_to(ROOT))
    return bool(git("log", "-1", "--format=%H", "--", name).stdout.strip()) and git("diff", "--quiet", "HEAD", "--", name).returncode == 0


def main():
    files = [fetch_thir.OUT / name for _, _, name in fetch_thir.wanted()]
    missing = [p.name for p in files if not fetch_thir.looks_complete(p)]
    if missing:
        print(f"{len(missing)} of {len(files)} files are missing. Run code/fetch_thir.py first.")
        return 2
    now = lambda: dt.datetime.now(dt.timezone.utc)
    if not LIMIT.exists():
        new = [p.stat().st_mtime for p in files if not (ROOT / "data" / "raw" / p.name).exists()]
        opened("3", "Nimbus 7 THIR files of October 1979, 1980 and 1981", dt.datetime.fromtimestamp(min(new), dt.timezone.utc), "time stamp of the first downloaded file")
        for step in ("passes", "winds", "trials"):
            run("code/placebo.py", step)
        for step in ("samples", "threshold"):
            run("code/test1_moisture.py", step)
        run("code/views.py")
    if not committed(LIMIT):
        print("\nTest 3 is done and the moisture limit is fixed. Commit and push now, then run this program again.")
        return 3
    if not (DER / "moisture_cloud.json").exists():
        opened("1b", "ERA5 humidity of 16 October 1980 at the cloud", now(), "clock just before the first field was read")
        run("code/test1_moisture.py", "cloud")
    run("code/test1_moisture.py", "run")
    run("tools/manifest.py")
    print("\nAll tests have their data. Commit, then run ./rebuild.sh and bring the text up to date.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
