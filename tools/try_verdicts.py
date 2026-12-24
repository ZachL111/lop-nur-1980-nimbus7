"""What does the scorecard make of the original NOAA-6 file? All cases played through with made-up results. Written before the file came.

    python tools/try_verdicts.py        -> prints one line per case, exit code 1 if one does not follow the rules

The rules are Test 2 and Addenda 3, 6 and 7 of PREDICTIONS.md. The made-up results take the place of results/test2_orbits.json in a copy of the
results. A reviewer found that the program broke the rules in three of these cases, so they are tried here one by one.
"""
import contextlib
import io
import json
import pathlib
import shutil
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "code"))

import scorecard  # noqa: E402

FAINT, LIKE, SAME = (dict(depth_k=k, similar=s, close_match=c) for k, s, c in ((35.0, False, False), (50.0, True, False), (73.0, True, True)))
#        what the file shows,                       share seen, result,   cold patches: mark of Test 2, probability with and without the moisture, verdict
CASES = [("no file", None, None, [], "UNCLEAR", "UNDETERMINED"),
         ("95 % of the area, no cold patch", 0.95, "PASS", [], "PASS", "SUPPORTED"),
         ("75 % of the area, no cold patch", 0.75, "UNCLEAR", [], "UNCLEAR", "UNDETERMINED"),
         ("not the same image as version 7", 0.95, "NOT USED", [], "UNCLEAR", "UNDETERMINED"),
         ("95 % of the area, a weaker cold patch", 0.95, "UNCLEAR", [FAINT], "UNCLEAR", "SUPPORTED"),
         ("75 % of the area, a weaker cold patch", 0.75, "UNCLEAR", [FAINT], "UNCLEAR", "UNDETERMINED"),
         ("a similar cloud", 0.95, "FAIL", [LIKE], "FAIL", "UNDETERMINED"),
         ("a cloud that closely matches ours", 0.95, "FAIL", [SAME], "FAIL", "UNDETERMINED")]
EXPECTED = {"95 % of the area, no cold patch": "no_cold_cloud", "95 % of the area, a weaker cold patch": "a_weaker_cloud", "a similar cloud": "a_similar_cloud",
            "a cloud that closely matches ours": "a_cloud_that_closely_matches"}


def one(folder, seen, result, groups):
    made_up = folder / "test2_orbits.json"
    made_up.unlink(missing_ok=True)
    if result:
        made_up.write_text(json.dumps(dict(result=result, passes=[dict(pass_time="01:17", visible=0.24, groups=[]), dict(pass_time="02:57", visible=seen, groups=groups)])))
    with contextlib.redirect_stdout(io.StringIO()):
        scorecard.main()
    return json.loads((folder / "verdict.json").read_text())


def main():
    bad, forecast = 0, None
    with tempfile.TemporaryDirectory() as tmp:
        folder = pathlib.Path(tmp)
        for f in (ROOT / "results").glob("*.json"):
            shutil.copy(f, folder)
        scorecard.RES = folder
        for name, seen, result, groups, mark, verdict in CASES:
            v = one(folder, seen, result, groups)
            forecast = v["if_the_noaa6_file_shows"] if forecast is None else forecast
            same = name not in EXPECTED or all(abs(v[k] - forecast[EXPECTED[name]][k]) < 1e-12 for k in ("central", "least"))      # the forecast in the paper
            good = v["tests"]["2"]["result"] == mark and v["verdict"] == verdict and same
            bad += not good
            print(f"{'good ' if good else 'WRONG'} {name}: Test 2 {v['tests']['2']['result']}, {100 * v['central']:.1f} and {100 * v['least']:.1f} %, {v['verdict']}")
    print(f"{len(CASES)} cases, {bad} against the rules")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
