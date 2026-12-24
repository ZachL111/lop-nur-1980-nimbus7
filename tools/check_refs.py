"""Open every reference of the paper, and compare our words with what the DOI registry or the page itself says.

    python tools/check_refs.py         needs the internet -> paper/references_checked.csv, exit code 1 if a reference fails

For a DOI: the registry's own record is asked through doi.org. Title, year, first author, volume and first page must fit our text.
For every link: the page must open. A web page is checked for words that must stand in it.
"""
import csv
import datetime as dt
import html
import io
import pathlib
import re
import sys
import time
import unicodedata

import requests

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "paper" / "references_checked.csv"
AGENT = {"User-Agent": "Mozilla/5.0"}
# words that must stand in the page or document behind a link that is not a DOI
WORDS = {"upi17": ["atmospheric nuclear", "peking"], "aecjp": ["第26回中国核実験", "ロプノール"], "unscear": ["Annex C", "man-made sources"], "upi18": ["radioactivity", "chinese nuclear"], "kownacka": ["CLOR", "stratosphere"],
         "miller": ["Nuclear weapons tests and short-term effects on atmospheric ozone"], "apollo": ["Apollo 8", "H-bomb"], "hirsdata": ["HIRS", "FIDUCEO"],
         "tiles": ["Terrain Tiles", "Mapzen"], "tomsguide": ["Nimbus-7 Total Ozone Mapping Spectrometer", "User's Guide"]}
# pages that refuse programs: opened by hand in a browser
BY_HAND = {"upi17": "refuses programs; opened in a browser on 24 December 2026, the story is there and says what we cite",
           "upi18": "refuses programs; opened in a browser on 24 December 2026, the story is there and says what we cite"}
# scans without a text layer: number of pages, and what was read by eye
SCANS = {"thirguide": (268, "a scan without text; title page and the pages used were read by eye on 24 December 2026")}
SMALL = set("a an the of on in at to for from and with by or its as is no de".split())


def plain(s):
    s = unicodedata.normalize("NFKD", html.unescape(re.sub(r"<[^>]+>", " ", s or "")))
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


def words(s):
    return [w for w in re.findall(r"[a-z0-9]+", plain(s)) if w not in SMALL]


def references():
    return re.findall(r'\(key: "([^"]+)", text: \[(.*?)\], url: "([^"]+)"\)', (ROOT / "paper" / "refs.typ").read_text())


def get(url, tries=3, most=60_000_000, **kw):
    """Open a link, with patience when the server asks for it. Reads at most this many bytes, for at most two minutes."""
    for k in range(tries):
        try:
            r = requests.get(url, headers={**AGENT, **kw.get("headers", {})}, timeout=60, stream=True)
            t, parts, n = time.time(), [], 0
            for part in r.iter_content(65536):
                parts.append(part)
                n += len(part)
                if n > most or time.time() - t > 120:
                    break
            r.close()
            r._content, r._content_consumed = b"".join(parts), True
            if r.status_code not in (429, 503):
                return r
        except requests.RequestException as e:
            r = e
        time.sleep(15 * (k + 1))
    return r


def record(doi):
    r = get("https://doi.org/" + doi, headers={"Accept": "application/vnd.citationstyles.csl+json"})
    if isinstance(r, Exception) or r.status_code != 200:
        return None
    d = r.json()
    first = (d.get("author") or [{}])[0]
    year = str(((d.get("issued") or d.get("published") or {}).get("date-parts") or [[""]])[0][0] or "")
    title = d.get("title") or ""
    return dict(title=title if isinstance(title, str) else " ".join(title), author=first.get("family") or first.get("literal") or first.get("name") or "", year=year, volume=str(d.get("volume") or ""),
                page=str(d.get("page") or "").split("-")[0], publisher=d.get("publisher") or "")


def text_of(r):
    if "pdf" in r.headers.get("content-type", "") or r.content[:4] == b"%PDF":
        from pypdf import PdfReader
        pages = PdfReader(io.BytesIO(r.content)).pages
        return " ".join((p.extract_text() or "") for p in pages[:12])
    if not r.encoding or r.encoding.lower() == "iso-8859-1":
        r.encoding = r.apparent_encoding
    return r.text


def check(key, text, url):
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    row = dict(key=key, link=url, checked_utc=now, registry_title="", registry_says="", fits="", page_status="", page_address="", result="")
    ours, problems = set(words(text)), []
    m = re.match(r"https://doi\.org/(.+)", url)
    if m:
        d = record(m[1])
        time.sleep(2)
        if d is None:
            problems.append("no record at the DOI registry")
        else:
            w = words(re.sub(r"\[.*?\]", " ", d["title"]))             # some registries add a description in brackets
            share = sum(x in ours for x in w) / max(1, len(w))
            row.update(registry_title=re.sub(r"\s+", " ", html.unescape(d["title"])).strip(), registry_says="; ".join(x for x in (d["author"], d["year"], d["volume"], d["page"], d["publisher"]) if x))
            fits = [f"title {100 * share:.0f} %"]
            if share < 0.8:
                problems.append("the title differs")
            for name in ("author", "year", "volume", "page"):
                if d[name]:
                    ok = all(x in ours for x in words(d[name])) if name != "author" else any(x in ours for x in words(d[name]) if x != "jr")
                    fits.append(f"{name} {'fits' if ok else 'DIFFERS'}")
                    if not ok:
                        problems.append(f"{name} {d[name]}")
            row["fits"] = ", ".join(fits)
    r = get(url, tries=2, most=300_000 if m else 60_000_000)
    if isinstance(r, Exception):
        row["page_status"] = "no answer"
        if not m:
            problems.append("the page does not open")
    else:
        row["page_status"], row["page_address"] = r.status_code, r.url
        if key in BY_HAND and r.status_code != 200:
            row["page_status"] = f"{r.status_code}, {BY_HAND[key]}"
        elif r.status_code != 200 and not m:
            problems.append("the page does not open")
        elif key in SCANS:
            from pypdf import PdfReader
            n = len(PdfReader(io.BytesIO(r.content)).pages)
            row["fits"] = f"{n} pages; {SCANS[key][1]}"
            if n != SCANS[key][0]:
                problems.append(f"{n} pages, not {SCANS[key][0]}")
        elif not m:
            t = plain(text_of(r))
            miss = [w for w in WORDS[key] if re.sub(r"\s+", "", plain(w)) not in re.sub(r"\s+", "", t)]
            row["fits"] = "the words looked for are there" if not miss else f"words not found: {miss}"
            problems += [f"not in the page: {w}" for w in miss]
    row["result"] = "good" if not problems else "LOOK: " + "; ".join(problems)
    return row


def main():
    want = sys.argv[1:]
    old = {r["key"]: r for r in csv.DictReader(open(OUT))} if OUT.exists() else {}
    rows = []
    for key, text, url in references():
        row = check(key, text, url) if not want or key in want or key not in old else old[key]
        rows.append(row)
        print(f"{key:12} {str(row['page_status'])[:3]:>4}  {row['result']}", flush=True)
        with open(OUT, "w", newline="") as f:
            w = csv.DictWriter(f, list(row), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    bad = [r["key"] for r in rows if r["result"] != "good"]
    print(f"{len(rows)} references, {len(rows) - len(bad)} good" + (f", to look at: {', '.join(bad)}" if bad else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
