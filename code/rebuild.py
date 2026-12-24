"""Rebuild every number, every figure and the paper from the files in data/, then check them. Started by rebuild.sh.

The exit code is 0 only if
  every data file has the checksum it had when the work was done,
  every program ends without an error,
  every rebuilt result agrees with the result kept in the repository (numbers to one part in a million),
  and the number check finds no mismatch between the paper, the README and the results.
Steps that need files we do not have yet are left out and named.
"""
import concurrent.futures as cf
import csv
import io
import json
import math
import os
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import manifest  # noqa: E402

DER, RES = ROOT / "data" / "derived", ROOT / "results"
OLD = {"first position": {"LOPNUR_FIRST": "1"}, "second position": {"LOPNUR_SECOND": "1"}}       # the same programs with the two old versions of the geometry; results go to results/first/ and results/second/
CLOSE = 1e-6


def all_versions(name, *cmd):
    """A step done with the position as it is now and with the two old ones."""
    return [(name, cmd, None, {})] + [(f"{name}, {k}", cmd, None, v) for k, v in OLD.items()]


def one(name, *cmd, needs=None):
    return [(name, cmd, needs, {})]


# steps of one stage do not depend on each other
STAGES = [
    all_versions("observation", "code/observe.py"),
    all_versions("winds", "code/test1_wind.py", "run") + all_versions("ozone, prediction", "code/test4_ozone.py", "predict") + one("balloon check", "code/check_balloons.py", "run")
    + one("the other days", "code/other_days.py") + one("numbers of the independent sessions", "code/blind.py"),
    all_versions("search areas", "code/test1_wind.py", "areas") + all_versions("Test 2, version 5.3", "code/test2_before.py", "run") + all_versions("Test 2, second instrument", "code/test2_hirs.py", "run")
    + one("Test 2, version 7", "code/test2_version7.py", "run") + all_versions("evening look", "code/extra_evening.py") + all_versions("the real cloud by the rules of Test 3", "code/placebo.py", "real")
    + all_versions("ozone, result", "code/test4_ozone.py", "run")
    + one("look-alikes, second estimate", "code/extra_avhrr.py", "trials") + one("records of the time", "code/test5_records.py")
    + one("Test 3, trials", "code/placebo.py", "trials", needs=DER / "patches.csv")
    + one("moisture limit", "code/test1_moisture.py", "threshold", needs=DER / "moisture_samples.csv"),
    one("moisture at the cloud", "code/test1_moisture.py", "run", needs=DER / "moisture_cloud.json")
    + one("look-alikes in detail", "code/lookalikes.py", needs=DER / "lookalike_registration.json")
    + one("areas without the smoothing", "code/plain_areas.py", needs=DER / "patches.csv")
    + one("are the image files sound", "code/file_check.py", needs=DER / "file_check.csv")
    + one("Test 2, original files", "code/test2_orbits.py", "run", needs=next(DER.glob("noaa6_orbit_*.npz"), DER / "noaa6_orbit_0257.npz")),
    one("odds and verdict", "code/scorecard.py")
    + one("details of the original file", "code/orbit_details.py", needs=next(DER.glob("noaa6_orbit_*.npz"), DER / "noaa6_orbit_0257.npz")),
    one("numbers for the text", "code/summary.py") + one("order of rules and data", "tools/timeline.py", needs="git"),
    one("figures", "code/figures.py") + one("how often nature passes Test 2", "code/earlier_pass.py", needs=DER / "earlier_pass.csv"),
    one("paper", "code/paper.py"),
    one("number check", "tools/check_numbers.py"),
]


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True)


def full_history():
    """The order of rules and data can only be checked in a clone with its whole history, not in a ZIP file."""
    return git("cat-file", "-e", "0dc17b7^{commit}").returncode == 0 and git("cat-file", "-e", "f992647^{commit}").returncode == 0


def step(s):
    name, cmd, need, extra = s
    if need == "git" and not full_history():
        return name, None, 0.0, "left out, the Git history is not here; the file in the repository is used"
    if isinstance(need, pathlib.Path) and not need.exists():
        return name, None, 0.0, f"left out, {need.name} is not here yet"
    t = time.time()
    env = {**os.environ, "OPENBLAS_NUM_THREADS": "2", "OMP_NUM_THREADS": "2", "VECLIB_MAXIMUM_THREADS": "2", **extra}
    for k in ("LOPNUR_FIRST", "LOPNUR_SECOND"):
        if k not in extra:
            env.pop(k, None)
    r = subprocess.run([sys.executable, *cmd], cwd=ROOT, capture_output=True, text=True, env=env)
    return name, r.returncode, time.time() - t, r.stdout + r.stderr


def flat(name, text):
    """Every value of a result file with its place in the file."""
    out = {}

    def walk(x, at):
        if isinstance(x, dict):
            for k, v in x.items():
                walk(v, f"{at}/{k}")
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, f"{at}/{i}")
        else:
            out[at] = x
    if name.endswith(".json"):
        walk(json.loads(text), "")
    else:
        for i, row in enumerate(csv.reader(io.StringIO(text))):
            for j, v in enumerate(row):
                try:
                    out[f"/{i}/{j}"] = float(v)
                except ValueError:
                    out[f"/{i}/{j}"] = v
    return out


def kept():
    """The results as they are kept in the repository: from the last commit if Git is there, else as they lie on the disk."""
    names = sorted(str(p.relative_to(ROOT)) for p in RES.rglob("*") if p.suffix in (".json", ".csv"))
    out = {}
    for n in names:
        r = git("show", f"HEAD:{n}")
        out[n] = flat(n, r.stdout.decode() if r.returncode == 0 else (ROOT / n).read_text())
    return out


def number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def compare(before):
    """Compare each value with the kept one. Returns the number of values and a list of differences."""
    n, wrong = 0, []
    for name, old in before.items():
        new = flat(name, (ROOT / name).read_text())
        for at in sorted(set(old) | set(new)):
            n += 1
            a, b = old.get(at, "missing"), new.get(at, "missing")
            if number(a) and number(b):
                same = a == b or (math.isnan(a) and math.isnan(b)) or abs(a - b) <= CLOSE * max(abs(a), abs(b)) or abs(a - b) < 1e-9
            else:
                same = a == b
            if not same:
                wrong.append(f"{name}{at}: {a} in the repository, {b} now")
    return n, wrong


def main():
    t, code = time.time(), 0
    bad = manifest.check()
    print("checksums of the data:", "all good" if not bad else "WRONG\n  " + "\n  ".join(bad), flush=True)
    if bad:
        return 1
    before = kept()
    for stage in STAGES:
        with cf.ThreadPoolExecutor(4) as ex:
            for name, rc, sec, text in ex.map(step, stage):
                if rc is None:
                    print(f"     --  {name}: {text}", flush=True)
                    continue
                print(f"{sec:5.0f} s  {name}: {'done' if rc == 0 else 'FAILED'}", flush=True)
                if rc or name in ("number check", "order of rules and data"):
                    print("         " + text[-3000:].strip().replace("\n", "\n         "), flush=True)
                code = code or (1 if rc else 0)
        if code:
            break
    if not code:
        n, wrong = compare(before)
        print(f"results against those in the repository: {n} values compared, " + ("all agree" if not wrong else f"{len(wrong)} DIFFER\n  " + "\n  ".join(wrong[:20])), flush=True)
        code = 1 if wrong else 0
    print(f"finished in {time.time() - t:.0f} s, exit code {code}")
    return code


if __name__ == "__main__":
    sys.exit(main())
