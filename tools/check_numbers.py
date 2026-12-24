"""Compare every number in the paper and the README with the computed results.

    python tools/check_numbers.py        exit code 0 only if there is nothing wrong

In the paper (Typst) a computed number is written    #v("16", "test1_wind/best/miss_km")          rounded as it is written
                                                     #v("5,800", "observation/patch/area_km2", digits: -2)
                                                     #v("50", "test2_before/passes/1/seen", scale: 100)
and a number taken from a source                     #f("200", "upi1980b")                         the key must be in the reference list
or set by us before the data were opened             #f("30", "rules")       must stand in PREDICTIONS.md
or written down in the log                           #f("20", "log")         must stand in DECISIONS.md
or fixed in a program                                #f("0.04", "code")      must stand in one of the programs
In the README a computed number is followed by       <!--v test1_wind/best/miss_km digits=0 scale=1-->
and every other number in it must stand in PREDICTIONS.md.
Any other digit in the paper is reported as unmarked. The finished PDF must contain every marked number.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAPER, README, PDF = ROOT / "paper" / "paper.typ", ROOT / "README.md", ROOT / "paper" / "paper.pdf"
V = re.compile(r'#v\(\s*"([^"]*)"\s*,\s*"([^"]*)"((?:\s*,\s*[a-z]+:\s*[-\d.]+)*)\s*\)')
F = re.compile(r'#f\(\s*"([^"]*)"\s*,\s*"([^"]*)"\s*\)')
R = re.compile(r'([+\-\u2212]?\d[\d,.:]*\d|\d)(?:\s?(?:%|K|km|km²))?<!--v (\S+?)((?: [a-z]+=[-\d.]+)*)-->')
# names that contain digits but are not numbers
NAMES = [r"Nimbus[ ~]\d", r"NOAA-\d+", r"ERA5", r"Tests \d to \d", r"\b(?:19|20)\d\ds\b", r"Tests? \d(?:(?:, \d)* and \d)?", r"Test \d[a-c]?", r"AVHRR/\d", r"HIRS/\d", r"v\d+(?:\.\d+)+", r"UCRL-[\d-]+", r"CC BY \d\.\d", r"km²",
         r"Apollo \d", r"(?:October|December) \d{4}", r"information, \d{4}", r"GMS-\d", r"CO2", r"Opus \d(?:\.\d)?", r"[A-Z]{2,}[-\w]*\d[\w.-]*\.(?:TAP|nc|GC|WI)", r"Python \d\.\d+"]
SPECIAL = {"rules": ["PREDICTIONS.md"], "log": ["DECISIONS.md"], "code": ["code/*.py"]}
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


def stands_in(text, key):
    """Is this number written, as a number of its own, in the file that is said to hold it?"""
    own = r"(?<![\d.])" + re.escape(text.replace(",", "")) + r"(?!\.?\d)"
    return any(re.search(own, re.sub(r"(?<=\d),(?=\d{3})", "", p.read_text())) for g in SPECIAL[key] for p in ROOT.glob(g))


def options(s, sep):
    return {k: (int(float(v)) if k == "digits" else float(v)) for k, v in re.findall(rf"([a-z]+){sep}\s*([-\d.]+)", s)}


def main():
    wrong, computed, cited, loose = [], [], [], []
    src = PAPER.read_text()
    body = src.split("// BODY", 1)[1].split("// REFERENCES", 1)[0]
    body = re.sub(r"(?m)^\s*//.*$", "", body)
    for text, path, opt in V.findall(body):
        e = compare(text, path, **options(opt, ":"))
        computed.append((text, path))
        if e:
            wrong.append("paper: " + e)
    refs = re.findall(r'key: "([^"]+)"', (ROOT / "paper" / "refs.typ").read_text())
    used = [k for q in re.findall(r'#c\(([^)]*)\)', body) for k in re.findall(r'"([^"]+)"', q)]
    for k in refs:
        if k not in used:
            wrong.append(f"reference {k} is never cited")
    if [k for k in dict.fromkeys(used)] != [k for k in refs if k in used]:
        wrong.append(f"references are not in the order of first citation: {list(dict.fromkeys(used))}")
    for t in re.findall(r'#todo\[', body):
        wrong.append("the text still waits for data (#todo)")
    for text, key in F.findall(body):
        cited.append((text, key))
        if key in SPECIAL:
            if not stands_in(text, key):
                wrong.append(f"paper: {text} is not in {SPECIAL[key][0]}")
        elif key not in refs:
            wrong.append(f"paper: {text} cites an unknown source {key}")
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
    if README.exists():
        text = README.read_text()
        for t, path, opt in R.findall(text):
            e = compare(t, path, **options(opt, "="))
            computed.append((t, path))
            if e:
                wrong.append("README: " + e)
        rest = re.sub(r"```.*?```", " ", R.sub(" ", text), flags=re.S)                  # commands
        rest = re.sub(r"\]\([^)]*\)|`[^`]*`|(?m:^\| \d\. )", " ", rest)                      # links, file names, numbers of the tests in the table
        for n in NAMES:
            rest = re.sub(n, " ", rest)
        for t in re.findall(r"\d[\d.,:]*\d|\d", rest):
            if not stands_in(t, "rules"):                                              # a number set beforehand stands in PREDICTIONS.md
                loose.append(f"README, unmarked number {t!r}")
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
    for line in wrong + loose:
        print(line)
    print(f"{len(computed)} computed numbers compared, {len([w for w in wrong if 'text says' in w])} mismatches; {len(cited)} numbers from named sources; {len(loose)} unmarked; {len(wrong)} problems")
    return 1 if wrong or loose else 0


def V_pairs(body):
    return {(a, b) for a, b, _ in V.findall(body)}


if __name__ == "__main__":
    sys.exit(main())
