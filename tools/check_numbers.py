"""Compare the numbers in the paper and the README with the computed results, and with tables that say what they mean.

    python tools/check_numbers.py        exit code 0 only if there is nothing wrong

In the paper (Typst) a computed number is written    #v("16", "test1_wind/best/miss_km")          rounded as it is written
                                                     #v("5,800", "observation/patch/area_km2", digits: -2)
                                                     #v("50", "test2_before/passes/1/seen", scale: 100)
and a number that no program computed                #f("200", "upi17")      from a source in the reference list
                                                     #f("30", "rules")       from our rules (PREDICTIONS.md)
                                                     #f("20", "log")         from the log (DECISIONS.md)
                                                     #f("0.04", "code")      fixed in a program
In the README the same marks are comments behind the number: <!--v test1_wind/best/miss_km digits=0 scale=1--> and <!--f rules-->.

Four tables hold what the running text says. A row that the text does not use is an error too.
    paper/computed_numbers.csv    every use of a computed number: the result it stands for, how it is rounded, and the words on both sides
                                  of it, with {} for the number. So a wrong unit, or a right number in the place of another, is noticed.
    paper/stated_numbers.csv      every number that we did not compute: its source, the words on both sides, what it is and where it stands.
                                  For our own files that place is a sentence, which must be there word for word and hold the number. For a
                                  source from outside it is the page or table where a person can look it up.
    paper/stated_words.csv        every number word (two to twelve, half, twice, third and so on), every month with its year, every test
                                  number, the verdict and a few statements that carry it: the words around it, how often they stand in the
                                  text, and where they come from.
                                  Results and sentences of our own files are looked up.
    paper/stated_names.csv        names that hold a digit, such as NOAA-6, and how often each stands in the text.
Any other digit or number word in the running text is reported as unmarked. Beyond the running text:
    the title and the author in the paper must be those in CITATION.cff, and the author the one in both licences,
    every reference must be, letter by letter, the one that tools/check_refs.py has checked and found good,
    the results in the README's table of tests must be those of results/scorecard.csv,
    every file named in the documents must exist, and the finished PDF must contain every marked number.
In REVIEW.md, which also quotes numbers of others, only our own present results are marked, and only their values are compared.

What this program cannot do: read the sources from outside; tell whether the words in the tables are the right ones; judge whether a sentence
is true ("could" for "could not" goes through, and so does a sentence that is taken out); see whether a sentence points to the right source,
table or figure, or whether the heads of a table fit. People have to read for that. tools/test_checker.py plants errors in a copy of the
text and shows which of them are noticed, and some that are not.
"""
import collections
import csv
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
V = re.compile(r'#v\(\s*"([^"]*)"\s*,\s*"([^"]*)"((?:\s*,\s*[a-z]+:\s*[-\d.]+)*)\s*\)')
F = re.compile(r'#f\(\s*"([^"]*)"\s*,\s*"([^"]*)"\s*\)')
R = re.compile(r'([+\-\u2212]?\d[\d,.:]*\d|\d)(?:\s?(?:%|K|km|km²))?<!--v (\S+?)((?: [a-z]+=[-\d.]+)*)-->')
G = re.compile(r'(\d[\d,.:]*\d|\d)(?:\s?(?:%|K|km|km²))?<!--f (\w+)-->')
# names that contain digits but are not numbers. Dates and test numbers are in the third table
NAMES = [r"Nimbus[ ~]\d", r"NOAA-\d+", r"ERA5", r"Tests \d to \d", r"\b(?:19|20)\d\ds\b", r"Tests? \d(?:(?:, \d)* and \d)?", r"AVHRR/\d", r"HIRS/\d", r"v\d+(?:\.\d+)+", r"UCRL-[\d-]+", r"CC BY \d\.\d", r"km²",
         r"Apollo \d", r"(?:January|February|March|April|May|June|July|August|September|October|November|December) (?:19|20)\d\d\b", r"information, \d{4}", r"GMS-\d", r"Vela \d{4}", r"CO2", r"Opus \d(?:\.\d)?",
         r"[A-Z]{2,}[-\w]*\d[\w.-]*\.(?:TAP|nc|GC|WI)", r"Python \d\.\d+(?:\.\d+)?", r"exit code is \d", r"Addendum \d"]
OWN = {"rules": "PREDICTIONS.md", "log": "DECISIONS.md", "code": "code/"}
VALUE = {w: n for n, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
SPOKEN = re.compile(r"\b(?:two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|\w+teen|twenty|thirty|forty|fifty|hundreds?|thousands?|half|halves|twice|thirds?|quarters?|tenths?|dozens?"
                    r"|one (?:hour|day|month|year|minute|second|half|third|quarter|tenth))\b"
                    r"|\b(?:January|February|March|April|May|June|July|August|September|October|November|December) (?:19|20)\d\d\b"
                    r"|\bTests? \d(?:(?:, \d)* (?:and|to) \d)?", re.I)
NAMED = re.compile(r"Nimbus \d|NOAA-\d+|GMS-\d|Vela \d{4}|Apollo \d|ERA5|Opus \d(?:\.\d)?|CC BY \d\.\d|AVHRR/\d|HIRS/\d|Python \d\.\d+(?:\.\d+)?|Addendum \d|CO2")
FILES = re.compile(r"(?<![\w/.])(?:code|tools|paper|results|data|review|figures)/[\w./-]*\w|\b[A-Z][A-Z]+\.md\b|\b(?:rebuild\.sh|LICENSE-text\.txt|LICENSE|CITATION\.cff|requirements[\w-]*\.txt)\b")
SIDE = 60                                                   # characters of the text that are looked at on each side of a number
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


def options(s, sep):
    return {k: (int(float(v)) if k == "digits" else float(v)) for k, v in re.findall(rf"([a-z]+){sep}\s*([-\d.]+)", s)}


def rounding(s, sep):
    """The options as they stand in the table, for example 'digits -1' or 'scale 100'."""
    return " ".join(f"{k} {v:g}" for k, v in sorted(options(s, sep).items()))


def flat(s):
    """Our text as a reader sees it, on one line, without the marks."""
    s = re.sub(r'#c\([^)]*\)|<!--.*?-->', "", F.sub(r"\1", V.sub(r"\1", s)).replace("#super[", " "))
    return re.sub(r"\s+", " ", re.sub(r"[*|\]\[]", " ", s))


def sides(before, after):
    """The words of the text on both sides of a number."""
    return flat(before[-2000:])[-SIDE:], flat(after[:2000])[:SIDE]


def fits(phrase, a, b):
    left, hole, right = phrase.partition("{}")
    return bool(hole) and a.endswith(left) and b.startswith(right)


def read(name):
    return list(csv.DictReader(open(ROOT / "paper" / f"{name}.csv", newline="")))


def outside():
    """Names of the sources in the reference list."""
    return re.findall(r'key: "([^"]+)"', (ROOT / "paper" / "refs.typ").read_text())


def stands_in(sentence, file):
    one_line = lambda s: re.sub(r"\s+", " ", s)
    return bool(sentence) and (ROOT / file).is_file() and one_line(sentence) in one_line((ROOT / file).read_text())


def check_stated(rows):
    """Is the table of stated numbers right in itself? The sentences in our own files must be there and hold the number."""
    wrong, keys = [], outside()
    for r in rows:
        name = f"stated_numbers.csv, {r['number']} from {r['source']}"
        if r["source"] in OWN:
            file, _, words = r["place"].partition(": ")
            own = r"(?<![\d.])" + re.escape(r["number"].replace(",", "")) + r"(?!\.?\d)"
            if not file.startswith(OWN[r["source"]]) or not stands_in(words, file):
                wrong.append(f"{name}: this sentence is not in {file}: {words}")
            elif not re.search(own, re.sub(r"(?<=\d),(?=\d{3})", "", words)):
                wrong.append(f"{name}: the sentence does not hold the number: {words}")
        elif r["source"] not in keys:
            wrong.append(f"{name}: not in the reference list")
        if not all(r.values()):
            wrong.append(f"{name}: an empty field")
    return wrong


def check_words(where, text, rows, used):
    """Number words, dates and test numbers: each must lie inside a phrase of the table, and the phrase must be true to its place."""
    wrong, free, covered, keys, n = [], [], [], outside(), 0
    for i, r in enumerate(rows):
        if r["text"] != where:
            continue
        used.add(i)
        name, found = f"stated_words.csv, {where}, {r['phrase']!r}", [m.start() for m in re.finditer(re.escape(r["phrase"]), text)]
        if len(found) != int(r["times"]):
            wrong.append(f"{name}: stands in the text {len(found)} times, not {r['times']}")
        covered += [(k, k + len(r["phrase"])) for k in found]
        head, _, rest = r["place"].partition(": ")
        if head.startswith("results/"):
            v = lookup(head[len("results/"):])
            v = len(v) if isinstance(v, (list, dict)) else v
            if isinstance(v, str) and not r["phrase"].lower().endswith(" " + v.lower()):
                wrong.append(f"{name}: the result is {v}")
            elif not isinstance(v, str) and v not in [VALUE[w] for w in re.findall(r"[a-z]+", r["phrase"].lower()) if w in VALUE]:
                wrong.append(f"{name}: the result is {v}")
        elif head.endswith((".md", ".py")):
            if not stands_in(rest, head):
                wrong.append(f"{name}: this sentence is not in {head}: {rest}")
        elif head not in keys and head not in ("this text", "other numbers", "the tests"):
            wrong.append(f"{name}: no such place: {head}")
        if not rest and not head.startswith("results/"):
            wrong.append(f"{name}: nothing says where it comes from")
    for m in SPOKEN.finditer(text):
        n += 1
        if not any(a <= m.start() and m.end() <= b for a, b in covered):
            free.append(f"{where}, unmarked word {m.group()!r} in: ...{text[max(0, m.start() - 45):m.end() + 45]}...")
    return wrong, free, n


def check_names(where, text, rows, used):
    """Names that hold a digit: each must stand in the text as often as the table says."""
    wrong, there = [], collections.Counter(NAMED.findall(text))
    for i, r in enumerate(rows):
        if r["text"] == where:
            used.add(i)
            n = there.pop(r["name"], 0)
            if n != int(r["times"]):
                wrong.append(f"stated_names.csv, {where}, {r['name']}: stands in the text {n} times, not {r['times']}")
    return wrong + [f"{where}: {n} is not in stated_names.csv" for n in there]


def check_the_rest(readme):
    """What lies outside the running text: the title, the reference list, the README's table of tests, and the names of files."""
    wrong = []
    meta, citation = json.load(open(ROOT / "paper" / "meta.json")), (ROOT / "CITATION.cff").read_text()
    if f'title: "{meta["title"]}"' not in citation:
        wrong.append(f"the title of the paper is not the one in CITATION.cff: {meta['title']}")
    given, _, family = meta["author"].rpartition(" ")
    if f"family-names: {family}\n    given-names: {given}\n" not in citation or any(f"(c) 2026 {meta['author']}" not in (ROOT / f).read_text().split("Permission")[0] for f in ("LICENSE", "LICENSE-text.txt")):
        wrong.append(f"the author of the paper is not the one in CITATION.cff and the licences: {meta['author']}")
    seen = {r["key"]: r for r in read("references_checked")}
    for key, text, url in re.findall(r'\(key: "([^"]+)", text: \[(.*?)\], url: "([^"]+)"\)', (ROOT / "paper" / "refs.typ").read_text()):
        r = seen.get(key)
        if r is None or (r["our_text"], r["link"]) != (text, url):
            wrong.append(f"reference {key} is not the one that was checked: run tools/check_refs.py {key}")
        elif r["result"] != "good":
            wrong.append(f"reference {key}: {r['result']}")
    for r in csv.DictReader(open(ROOT / "results" / "scorecard.csv", newline="")):
        m, first = re.search(rf"(?m)^\| {r['test']}\. [^|]*\| ([^|]*) \|", readme), r["result with the rule exactly as first written, if it differs"]
        if not m or not re.match(re.escape(r["result"]) + (rf", or {first}\b" if first else r"$"), m[1]):
            wrong.append(f"README, test {r['test']}: the table says {m and m[1]!r}, the scorecard {r['result']!r}" + (f" and {first!r} as first written" if first else ""))
    for f in ("README.md", "REVIEW.md", "DECISIONS.md", "PREDICTIONS.md", "data/README.md", "paper/paper.typ"):
        text = re.sub(r'<!--.*?-->|#[vf]\([^)]*\)', "", (ROOT / f).read_text())
        wrong += [f"{f} names a file that does not exist: {n}" for n in sorted(set(FILES.findall(text))) if not (ROOT / n).exists() and not (ROOT / "data" / n).exists()]
    return wrong


def texts():
    """The text of the paper without its comments, and the README."""
    body = (ROOT / "paper" / "paper.typ").read_text().split("// BODY", 1)[1].split("// REFERENCES", 1)[0]
    return re.sub(r"(?m)^\s*//.*$", "", body), (ROOT / "README.md").read_text()


def marks(where, text):
    """Every marked number of a text: kind, number, result or source, rounding, words before, words after."""
    v, f, sep = (V, F, ":") if where == "paper" else (R, G, "=")
    for kind, pattern in (("computed", v), ("stated", f)):
        for m in pattern.finditer(text):
            # in the README the unit stands between the number and its mark
            a, b = sides(text[:m.start()], text[m.end():]) if where == "paper" else sides(text[:m.start(1)], text[m.end(1):])
            yield kind, m[1], m[2], m[3] if kind == "computed" else "", sep, a, b


def main():
    pdf, review = ROOT / "paper" / "paper.pdf", ROOT / "REVIEW.md"
    computed_rows, stated_rows, word_rows, name_rows = (read(n) for n in ("computed_numbers", "stated_numbers", "stated_words", "stated_names"))
    used_c, used_s, used_w, used_n = set(), set(), set(), set()
    wrong, loose, computed, cited, spoken = check_stated(stated_rows), [], [], [], 0
    body, readme = texts()

    for where, text in (("paper", body), ("README", readme)):
        for kind, shown, source, opt, sep, a, b in marks(where, text):
            if kind == "computed":
                computed.append((where, shown))
                e = compare(shown, source, **options(opt, sep))
                if e:
                    wrong.append(f"{where}: {e}")
                good = [i for i, r in enumerate(computed_rows) if (r["text"], r["result"], r["rounding"]) == (where, source, rounding(opt, sep)) and fits(r["phrase"], a, b)]
                used_c.update(good)
            else:
                cited.append((where, shown))
                good = [i for i, r in enumerate(stated_rows) if (r["text"], r["source"], r["number"]) == (where, source, shown) and fits(r["phrase"], a, b)]
                used_s.update(good)
            if not good:
                wrong.append(f"{where}: {kind}_numbers.csv has no row for {shown} from {source} {rounding(opt, sep)} in: ...{a}{shown}{b}...")
        e, free, n = check_words(where, flat(text), word_rows, used_w)
        wrong, loose, spoken = wrong + e + check_names(where, flat(text), name_rows, used_n), loose + free, spoken + n
    wrong += check_the_rest(readme)
    for t, path, opt in R.findall(review.read_text()) if review.exists() else []:      # our own present results in REVIEW.md
        computed.append(("REVIEW", t))
        e = compare(t, path, **options(opt, "="))
        if e:
            wrong.append(f"REVIEW: {e}")
    for name, rows, used in (("computed_numbers", computed_rows, used_c), ("stated_numbers", stated_rows, used_s), ("stated_words", word_rows, used_w), ("stated_names", name_rows, used_n)):
        wrong += [f"{name}.csv: the text does not use the row {' | '.join(list(r.values())[:4])}" for i, r in enumerate(rows) if i not in used]

    # references
    refs = outside()
    named = [k for q in re.findall(r'#c\(([^)]*)\)', body) for k in re.findall(r'"([^"]+)"', q)]
    wrong += [f"reference {k} is never cited" for k in refs if k not in named]
    if list(dict.fromkeys(named)) != [k for k in refs if k in named]:
        wrong.append(f"references are not in the order of first citation: {list(dict.fromkeys(named))}")
    wrong += ["the text still waits for data (#todo)" for _ in re.findall(r'#todo\[', body)]

    # digits that nobody marked
    rest = F.sub(" ", V.sub(" ", body))
    rest = re.sub(r"(?m)^\s*\.\.(?:csv|json)\(.*$", " ", rest)              # tables filled in from the results
    rest = re.sub(r'(?:image|label|cite|c)\("[^"]*"[^)]*\)|<[a-z][\w-]*>|@[\w-]+|"https?://[^"]*"', " ", rest)      # file names, labels, links
    rest = re.sub(r"\b(?:width|columns|gutter|inset|size|height|above|below|dx|dy|spacing|align|stroke|weight)\s*:\s*(?:\([^)]*\)|[\w.%+-]+)", " ", rest)
    rest = re.sub(r"\b\d+(?:\.\d+)?(?:pt|em|cm|mm|fr)\b", " ", rest)
    for n in NAMES:
        rest = re.sub(n, " ", rest)
    for line in rest.splitlines():
        for m in re.finditer(r"\d[\d.,:]*", line):
            loose.append(f"paper, unmarked number {m.group()!r} in: ...{line[max(0, m.start() - 40):m.end() + 25].strip()}...")
    rest = re.sub(r"```.*?```", " ", G.sub(" ", R.sub(" ", readme)), flags=re.S)      # commands
    rest = re.sub(r"\]\([^)]*\)|`[^`]*`|(?m:^(?:\| )?\d\. )", " ", rest)                # links, file names, numbers of tests and list items
    for n in NAMES:
        rest = re.sub(n, " ", rest)
    loose += [f"README, unmarked number {t!r}" for t in re.findall(r"\d[\d.,:]*\d|\d", rest)]

    # the finished PDF
    if pdf.exists():
        from pypdf import PdfReader
        pages = PdfReader(pdf).pages
        printed = re.sub(r"\s+", "", "".join(p.extract_text() for p in pages))
        wrong += [f"the PDF does not show {t!r}" for where, t in computed + cited if where == "paper" and re.sub(r"\s+", "", t) not in printed]
        print(f"PDF: {len(pages)} pages")
    else:
        wrong.append("there is no paper/paper.pdf")
    for line in wrong + loose:
        print(line)
    print(f"{len(computed)} computed numbers compared, {len([w for w in wrong if 'text says' in w])} mismatches; {len(cited)} numbers from sources and rules and {spoken} number words, "
          f"dates and test numbers compared with the tables; {len(loose)} unmarked; {len(wrong)} problems")
    return 1 if wrong or loose else 0


if __name__ == "__main__":
    sys.exit(main())
