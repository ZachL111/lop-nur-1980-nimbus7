"""Run every step in order, side by side where one does not need the other. Started by rebuild.sh."""
import concurrent.futures as cf
import hashlib
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
DER = ROOT / "data" / "derived"
# (name, command, file that must be there)
STAGES = [
    [("observation", ["code/observe.py"], None)],
    [("winds", ["code/test1_wind.py", "run"], None), ("balloon check", ["code/check_balloons.py", "run"], None), ("ozone, prediction", ["code/test4_ozone.py", "predict"], None)],
    [("search areas", ["code/test1_wind.py", "areas"], None), ("Test 2, daily file", ["code/test2_before.py", "run"], None), ("Test 2, second instrument", ["code/test2_hirs.py", "run"], None),
     ("Test 2, orbit files", ["code/test2_orbits.py", "run"], DER / "noaa6_orbits.npz"),
     ("evening look", ["code/extra_evening.py"], None), ("ozone, result", ["code/test4_ozone.py", "run"], None), ("Test 3, trials", ["code/placebo.py", "trials"], DER / "patches.csv"),
     ("moisture limit", ["code/test1_moisture.py", "threshold"], DER / "moisture_samples.csv")],
    [("moisture at the cloud", ["code/test1_moisture.py", "run"], DER / "moisture_cloud.json")],
    [("odds and verdict", ["code/scorecard.py"], None)],
    [("numbers for the text", ["code/summary.py"], None)],
    [("figures", ["code/figures.py"], None)],
    [("paper", ["code/paper.py"], None)],
    [("number check", ["tools/check_numbers.py"], None)],
]


def checksums():
    bad = []
    for line in (ROOT / "data" / "SHA256SUMS").read_text().splitlines():
        want, name = line.split(None, 1)
        p = ROOT / "data" / name.strip()
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != want:
            bad.append(name)
    return bad


def step(s):
    name, cmd, need = s
    if need is not None and not need.exists():
        return name, None, 0.0, f"left out, {need.name} is not here yet"
    t = time.time()
    r = subprocess.run([sys.executable, *cmd], cwd=ROOT, capture_output=True, text=True)
    return name, r.returncode, time.time() - t, (r.stdout + r.stderr)


def main():
    t = time.time()
    bad = checksums()
    print("checksums of the data:", "all good" if not bad else f"WRONG for {bad}", flush=True)
    code = 1 if bad else 0
    for stage in STAGES:
        with cf.ThreadPoolExecutor(4) as ex:
            for name, rc, sec, text in ex.map(step, stage):
                if rc is None:
                    print(f"  --    {name}: {text}", flush=True)
                    continue
                print(f"{sec:5.0f} s  {name}: {'done' if rc == 0 else 'FAILED'}", flush=True)
                if rc or name == "number check":
                    print(text[-3000:], flush=True)
                if rc:
                    code = 1
        if code and stage[0][0] not in ("number check",):
            break
    same = subprocess.run(["git", "diff", "--stat", "--", "results"], cwd=ROOT, capture_output=True, text=True)
    if same.returncode == 0:
        print("results against the committed ones:", "identical" if not same.stdout.strip() else "\n" + same.stdout, flush=True)
    print(f"finished in {time.time() - t:.0f} s, exit code {code}")
    return code


if __name__ == "__main__":
    sys.exit(main())
