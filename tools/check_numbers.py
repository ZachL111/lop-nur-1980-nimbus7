"""Compare every number in the paper and the README with the computed results.

    python tools/check_numbers.py        exit code 0 only if there is nothing wrong

In the paper (Typst) a computed number is written    #v("16", "test1_wind/best/miss_km")          rounded as it is written
                                                     #v("5,800", "observation/patch/area_km2", digits: -2)
                                                     #v("50", "test2_before/passes/1/seen", scale: 100)
and a number that no program computed                #f("200", "upi17")      from a source in the reference list
                                                     #f("30", "rules")       from our rules (PREDICTIONS.md)
                                                     #f("20", "log")         from the log (DECISIONS.md)
                                                     #f("0.04", "code")      fixed in a program
In the README the same marks are comments behind the number: <!--v test1_wind/best/miss_km digits=0 scale=1--> and <!--f rules-->.

Every number of the second kind needs a row in paper/stated_numbers.csv: its source, the number, the words next to it in our text,
what it is, and where it stands. For our own files that place is a sentence, which must be there word for word and hold the number.
For a source from outside it is the page or table where a person can look it up. A row that no text uses is an error too.
Any other digit in the paper or the README is reported as unmarked. In REVIEW.md, which also quotes numbers of others, only our own present
results are marked and compared. The finished PDF must contain every marked number.
"""
import csv
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAPER, README, REVIEW, PDF, TABLE = ROOT / "paper" / "paper.typ", ROOT / "README.md", ROOT / "REVIEW.md", ROOT / "paper" / "paper.pdf", ROOT / "paper" / "stated_numbers.csv"
V = re.compile(r'#v\(\s*"([^"]*)"\s*,\s*"([^"]*)"((?:\s*,\s*[a-z]+:\s*[-\d.]+)*)\s*\)')
F = re.compile(r'#f\(\s*"([^"]*)"\s*,\s*"([^"]*)"\s*\)')
R = re.compile(r'([+\-\u2212]?\d[\d,.:]*\d|\d)(?:\s?(?:%|K|km|km²))?<!--v (\S+?)((?: [a-z]+=[-\d.]+)*)-->')
G = re.compile(r'(\d[\d,.:]*\d|\d)(?:\s?(?:%|K|km|km²))?<!--f (\w+)-->')
# names that contain digits but are not numbers
NAMES = [r"Nimbus[ ~]\d", r"NOAA-\d+", r"ERA5", r"Tests \d to \d", r"\b(?:19|20)\d\ds\b", r"Tests? \d(?:(?:, \d)* and \d)?", r"Test \d[a-c]?", r"AVHRR/\d", r"HIRS/\d", r"v\d+(?:\.\d+)+", r"UCRL-[\d-]+", r"CC BY \d\.\d", r"km²",
         r"Apollo \d", r"(?:October|December) \d{4}", r"information, \d{4}", r"GMS-\d", r"Vela \d{4}", r"CO2", r"Opus \d(?:\.\d)?", r"[A-Z]{2,}[-\w]*\d[\w.-]*\.(?:TAP|nc|GC|WI)", r"Python \d\.\d+(?:\.\d+)?", r"exit code is \d", r"Addendum \d"]
OWN = {"rules": "PREDICTIONS.md", "log": "DECISIONS.md", "code": "code/"}
cache = {}


def lookup(path):
    stem, *keys = path.split("/")
    if stem not in cache:
        cache[stem] = json.load(open(ROOT / "results" / f"{stem}.json"))
    v = cache[stem]
    for k in keys:
        v = v[int(k)] if isinstance(v, list) else v[k]
    return v


def number(text):
    t = text.replace("\u2212", "-").replace(",", "").replace("\u2009", "").replace("\u00a0", "").strip()
    m = re.search(r"[+-]?\d+(?:\.\d+)?", t)
    return float(m.group()) if m else None


def compare(text, path, digits=None, scale=1.0):
    try:
        v = lookup(path)
    except Exception as e:
        return f"no such result: {path} ({type(e).__name__})"
    if isinstance(v, str):
        return None if text == v else f"{path}: text says {text!r}, result is {v!r}"
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return f"{path} is not a number"
    x = number(text)
    if x is None:
        return f"{path}: no number in {text!r}"
    if digits is None:
        m = re.search(r"\d+\.(\d+)", text)
        digits = len(m.group(1)) if m else 0
    want = round(v * scale + 0.0, digits)
    # a half can fall either way
    ok = abs(x - want) < 1e-9 or abs(abs(x - v * scale) - 0.5 * 10.0 ** -digits) < 1e-6
    return None if ok else f"{path}: text says {text}, result is {v * scale:.6g}"


def flat(s):
    """Our text as a reader sees it, on one line, without the marks."""
    s = re.sub(r'#c\([^)]*\)|<!--.*?-->', "", F.sub(r"\1", V.sub(r"\1", s)).replace("#super[", " "))
    return re.sub(r"\s+", " ", re.sub(r"[*|\]\[]", " ", s))


def table():
    """Check the table itself: the sentences in our own files must be there and hold the number."""
    rows, wrong = list(csv.DictReader(open(TABLE, newline=""))), []
    keys = re.findall(r'key: "([^"]+)"', (ROOT / "paper" / "refs.typ").read_text())
    for r in rows:
        name = f"stated_numbers.csv, {r['number']} from {r['source']}"
        if r["source"] in OWN:
            file, _, words = r["place"].partition(": ")
            held = re.sub(r"\s+", " ", (ROOT / file).read_text()) if file.startswith(OWN[r["source"]]) and (ROOT / file).is_file() else ""
            own = r"(?<![\d.])" + re.escape(r["number"].replace(",", "")) + r"(?!\.?\d)"
            if not words or re.sub(r"\s+", " ", words) not in held:
                wrong.append(f"{name}: this sentence is not in {file}: {words}")
            elif not re.search(own, re.sub(r"(?<=\d),(?=\d{3})", "", words)):
                wrong.append(f"{name}: the sentence does not hold the number: {words}")
        elif r["source"] not in keys:
            wrong.append(f"{name}: not in the reference list")
        if not all(r.values()):
            wrong.append(f"{name}: an empty field")
    return rows, wrong


def stated(where, text, source, before, after, rows, used):
    """Compare one stated number with the table. The words next to it decide which row is meant."""
    around = flat(before[-400:])[-70:] + text + flat(after[:400])[:70]
    fits = [i for i, r in enumerate(rows) if r["source"] == source and r["number"] == text and r["next_to"] in around]
    used.update(fits)
    return None if fits else f"{where}: no row in stated_numbers.csv for {text} from {source} in: ...{around}..."


def options(s, sep):
    return {k: (int(float(v)) if k == "digits" else float(v)) for k, v in re.findall(rf"([a-z]+){sep}\s*([-\d.]+)", s)}


def main():
    wrong, computed, cited, loose, used = [], [], [], [], set()
    rows, bad = table()
    wrong += bad
    src = PAPER.read_text()
    body = src.split("// BODY", 1)[1].split("// REFERENCES", 1)[0]
    body = re.sub(r"(?m)^\s*//.*$", "", body)
    for text, path, opt in V.findall(body):
        e = compare(text, path, **options(opt, ":"))
        computed.append((text, path))
        if e:
            wrong.append("paper: " + e)
    refs = re.findall(r'key: "([^"]+)"', (ROOT / "paper" / "refs.typ").read_text())
    named = [k for q in re.findall(r'#c\(([^)]*)\)', body) for k in re.findall(r'"([^"]+)"', q)]
    for k in refs:
        if k not in named:
            wrong.append(f"reference {k} is never cited")
    if [k for k in dict.fromkeys(named)] != [k for k in refs if k in named]:
        wrong.append(f"references are not in the order of first citation: {list(dict.fromkeys(named))}")
    for t in re.findall(r'#todo\[', body):
        wrong.append("the text still waits for data (#todo)")
    for m in F.finditer(body):
        cited.append((m[1], m[2]))
        wrong.append(stated("paper", m[1], m[2], body[:m.start()], body[m.end():], rows, used))
    rest = F.sub(" ", V.sub(" ", body))
    rest = re.sub(r"(?m)^\s*\.\.(?:csv|json)\(.*$", " ", rest)              # tables filled in from the results
    rest = re.sub(r'(?:image|label|cite|c)\("[^"]*"[^)]*\)|<[a-z][\w-]*>|@[\w-]+|"https?://[^"]*"', " ", rest)      # file names, labels, links
    rest = re.sub(r"\b(?:width|columns|gutter|inset|size|height|above|below|dx|dy|spacing|align|stroke|weight)\s*:\s*(?:\([^)]*\)|[\w.%+-]+)", " ", rest)
    rest = re.sub(r"\b\d+(?:\.\d+)?(?:pt|em|cm|mm|fr)\b", " ", rest)
    for n in NAMES:
        rest = re.sub(n, " ", rest)
    for i, line in enumerate(rest.splitlines(), 1):
        for m in re.finditer(r"\d[\d.,:]*", line):
            loose.append(f"paper, unmarked number {m.group()!r} in: ...{line[max(0, m.start() - 40):m.end() + 25].strip()}...")
    told = []
    if README.exists():
        text = README.read_text()
        for t, path, opt in R.findall(text):
            e = compare(t, path, **options(opt, "="))
            computed.append((t, path))
            if e:
                wrong.append("README: " + e)
        for m in G.finditer(text):
            told.append(m[1])
            wrong.append(stated("README", m[1], m[2], text[:m.start()], text[m.end(1):], rows, used))
        rest = re.sub(r"```.*?```", " ", G.sub(" ", R.sub(" ", text)), flags=re.S)      # commands
        rest = re.sub(r"\]\([^)]*\)|`[^`]*`|(?m:^(?:\| )?\d\. )", " ", rest)                # links, file names, numbers of tests and list items
        for n in NAMES:
            rest = re.sub(n, " ", rest)
        loose += [f"README, unmarked number {t!r}" for t in re.findall(r"\d[\d.,:]*\d|\d", rest)]
    for t, path, opt in R.findall(REVIEW.read_text()) if REVIEW.exists() else []:      # our own present results in REVIEW.md; it also quotes numbers of others
        e = compare(t, path, **options(opt, "="))
        computed.append((t, path))
        if e:
            wrong.append("REVIEW: " + e)
    if PDF.exists():
        from pypdf import PdfReader
        pages = PdfReader(PDF).pages
        flat = re.sub(r"\s+", "", "".join(p.extract_text() for p in pages))
        for t, _ in [q for q in computed if q in V_pairs(body)] + cited:
            if re.sub(r"\s+", "", t) not in flat:
                wrong.append(f"the PDF does not show {t!r}")
        print(f"PDF: {len(pages)} pages")
    else:
        wrong.append("there is no paper/paper.pdf")
    wrong += [f"stated_numbers.csv: no text uses the row {r['number']} from {r['source']}, next to {r['next_to']!r}" for i, r in enumerate(rows) if i not in used]
    wrong = [w for w in wrong if w]
    for line in wrong + loose:
        print(line)
    print(f"{len(computed)} computed numbers compared, {len([w for w in wrong if 'text says' in w])} mismatches; {len(cited) + len(told)} numbers from sources and rules compared with {len(rows)} rows of the table; {len(loose)} unmarked; {len(wrong)} problems")
    return 1 if wrong or loose else 0


def V_pairs(body):
    return {(a, b) for a, b, _ in V.findall(body)}


if __name__ == "__main__":
    sys.exit(main())
