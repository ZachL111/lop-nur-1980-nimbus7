"""Is every Nimbus 7 file of Test 3 sound? One has a wrong calibration (orbit 9923, 11 October 1980). What does it change?

    python code/file_check.py read      needs the original files (code/fetch_thir.py)     -> data/derived/file_check.csv
    python code/file_check.py           uses only that small file and the list of trials  -> results/file_check.json

An independent session that counted the clouds again found the damaged file (review/recount/). We had not noticed it. The rule of Test 3
says nothing about damaged files, so the result keeps it, and this program shows what happens without it. The whole test was also run
again in a copy of the repository without that file and without the grid made from it (code/placebo.py passes, then trials).
The result of that run is kept in data/derived/test3_without_orbit_9923.json.
"""
import concurrent.futures as cf
import csv
import json
import pathlib
import sys

import numpy as np

import placebo
import thir

HALF_AN_ORBIT = 2500                                   # scan lines, one every 1.25 s
ROOT = pathlib.Path(__file__).resolve().parent.parent
DER, RES = ROOT / "data" / "derived", ROOT / "results"


def one(path):
    o = thir.read(str(path))
    count, t = np.asarray(o.count115, float), np.asarray(o.t115, float)
    ok = np.isfinite(t) & (count > 2) & (count < 255)
    return dict(orbit=o.orbit, start=o.start.isoformat(timespec="seconds"), scan_lines=len(t), median_count=float(np.median(count[ok])), median_k=round(float(np.median(t[ok])), 2))


def read():
    files = sorted((ROOT / "data" / "external" / "thir").glob("Nimbus7-THIRCLDT_*.TAP"))
    with cf.ProcessPoolExecutor(4) as ex:
        rows = list(ex.map(one, files, chunksize=8))
    with open(DER / "file_check.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "files")


def main():
    every = list(csv.DictReader(open(DER / "file_check.csv")))
    rows = [r for r in every if int(r["scan_lines"]) >= HALF_AN_ORBIT]          # a short piece may show warm land only
    k = np.array([float(r["median_k"]) for r in rows])
    usual = float(np.median(k))
    scatter = 1.4826 * float(np.median(abs(k - usual)))
    bad = [r for r, v in zip(rows, k) if abs(v - usual) > 8 * scatter]
    orbits = {int(r["orbit"]) for r in bad}
    trials = [r for r in csv.DictReader(open(RES / "test3_trials.csv")) if r["day"] != placebo.TEST_DAY and float(r["seen"]) >= placebo.SEEN and float(r["clear"]) >= placebo.CLEAR]
    of_bad = [r for r in trials if int(r["orbit"]) in orbits]
    rest = [r for r in trials if int(r["orbit"]) not in orbits]
    hits = lambda a: sum(float(r["strict"]) > 0 for r in a)
    out = dict(files=len(every), files_of_half_an_orbit_or_more=len(rows), usual_median_k=usual, scatter_k=scatter,
               damaged=[dict(orbit=int(r["orbit"]), start=r["start"], median_k=float(r["median_k"]), too_cold_by_k=usual - float(r["median_k"])) for r in bad],
               next_largest_difference_k=float(max(abs(v - usual) for r, v in zip(rows, k) if int(r["orbit"]) not in orbits)),
               trials_of_the_damaged=len(of_bad), hits_of_the_damaged=hits(of_bad), trials_without=len(rest), hits_without=hits(rest), rate_without=hits(rest) / len(rest))
    again = json.load(open(DER / "test3_without_orbit_9923.json"))
    out["whole_test_again_without_it"] = {k: {q: again[k][q] for q in ("trials", "hits", "rate", "upper95", "hits_60K")} for k in ("primary", "loose")}
    json.dump(out, open(RES / "file_check.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    read() if sys.argv[1:] == ["read"] else main()
