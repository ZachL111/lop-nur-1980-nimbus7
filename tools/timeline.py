"""Were the rules public before the data were opened? Compares commit times, GitHub's own record of the pushes, and the opening times.

    python tools/timeline.py            -> results/timeline.json, exit code 1 if any order is wrong
    python tools/timeline.py --github   asks GitHub again for the push times -> data/manifest/github_pushes.csv
"""
import csv
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAN = ROOT / "data" / "manifest"
# test, name in the table, commit that fixed the last rule needed, commit with the result
ROWS = [("1a", "1. Wind", "0dc17b7", "7d413f5"), ("1b", "1. Moisture", "0dc17b7", None), ("2a", "2. NOAA-6, first instrument", "2b9a826", "2ddbddd"), ("2b", "2. NOAA-6, second instrument", "9ff70c2", "9983256"),
        ("2c", "2. NOAA-6, version 7", "6870cd2", "b47dbfb"), ("2d", "2. NOAA-6, original recording", None, None), ("3", "3. Look-alikes", "0dc17b7", None), ("3b", "3. Look-alikes, second estimate", "26a5072", "f992647"), ("4", "4. Ozone", "f793674", "4e29e55"),
        ("5", "5. Records of the time", "0dc17b7", "b47dbfb")]


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def commit_time(h):
    return git("log", "-1", "--format=%cd", "--date=format-local:%Y-%m-%dT%H:%M:%S", h)


def main():
    import os
    os.environ["TZ"] = "UTC"
    if "--github" in sys.argv:
        r = subprocess.run(["gh", "api", "repos/ZachL111/lop-nur-1980-nimbus7/activity?per_page=100", "--jq", '.[] | [.timestamp, .activity_type, .after] | @tsv'], capture_output=True, text=True, check=True).stdout
        rows = sorted(line.split("\t") for line in r.splitlines())
        with open(MAN / "github_pushes.csv", "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["time (UTC, GitHub's clock)", "what", "newest commit in the push"])
            w.writerows([a.rstrip("Z"), b, c] for a, b, c in rows)
    pushes = list(csv.reader(open(MAN / "github_pushes.csv")))[1:]
    order = git("log", "--reverse", "--format=%H").split()
    opened = {r[0]: r[2] for r in list(csv.reader(open(MAN / "opened.csv")))[1:]}

    def pushed(h):
        full = git("rev-parse", h)
        i = order.index(full)
        t = [a for a, _, c in pushes if c in order and order.index(c) >= i]
        return min(t) if t else None

    def first(name):
        """The commit that brought this file into the repository, if there is one."""
        h = git("log", "--reverse", "--format=%h", "--diff-filter=A", "--", name).split()
        return h[0] if h else None

    out, bad = [], []
    for key, name, rule, result in ROWS:
        if key == "3":                                             # these two have commits only once their data have come
            result = first("results/test3_placebo.json")
        if key == "1b":
            limit = first("results/test1_moisture_rule.json")      # the limit between moist and dry follows from the images of Test 3; it must be public before the humidity is opened
            rule, result = limit or rule, first("results/test1_moisture.json")
        if key == "2d":                                            # Addendum 6 came with the program
            if key not in opened:
                continue
            rule, result = first("code/test2_orbits.py"), first("results/test2_orbits.json")
        a, p, o, z = commit_time(rule) if rule else None, pushed(rule) if rule else None, opened.get(key), commit_time(result) if result else None
        if o and not (a and p and a < o and p < o):
            bad.append(f"{name}: rules {a}, on GitHub {p}, data opened {o}")
        if z and o and not o < z:
            bad.append(f"{name}: result {z} before the data were opened {o}")
        short = lambda t: t[11:] if t else "waiting"
        out.append(dict(test=key, name=name, rules=f"{short(a)}" if a else "waiting", on_github=short(p), opened=short(o), result=short(z), rule_commit=rule, result_commit=result))
    json.dump(dict(date="24 December 2026", rows=out, problems=bad), open(ROOT / "results" / "timeline.json", "w"), indent=1)
    print(f"{'test':32}{'rules':>10}{'on GitHub':>11}{'opened':>10}{'result':>10}")
    for r in out:
        print(f"{r['name']:32}{r['rules']:>10}{r['on_github']:>11}{r['opened']:>10}{r['result']:>10}")
    print("\n".join(bad) if bad else "every rule was on GitHub before its data were opened")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
