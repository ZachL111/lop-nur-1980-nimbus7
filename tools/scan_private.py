"""Look for things that must not be published: names, email addresses, local paths, tokens, session ids.
Checks every file Git knows about, the commit messages and the author lines. Exit code 1 if something is found.
Personal words to look for are given on the command line, so that they are not stored here:
    python tools/scan_private.py word1 word2 ..."""
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
RULES = {
    "email address": r"[A-Za-z0-9._%+-]+@(?!users\.noreply\.github\.com|np\.(?:linalg|array)\b)[A-Za-z0-9-]+\.[A-Za-z]{2,}",
    "local path": r"/Users/[A-Za-z]|/private/tmp|/home/[a-z]+/|[A-Z]:\\\\Users|scratch-workspaces|Application Support",
    "token or key": r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_|sk-[A-Za-z0-9-]{20,}|AKIA[0-9A-Z]{16}|eyJ[A-Za-z0-9_-]{20,}\.|-----BEGIN",
    "session id": r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b|local_[0-9a-f-]{20,}|claude\.ai/(code|chat)",
}


def main():
    git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, check=True).stdout
    words = {f"word: {w}": re.escape(w) for w in sys.argv[1:]}
    hits = []
    for name in git("ls-files", "-z").decode().split("\0"):
        p = ROOT / name
        if not name or not p.is_file():
            continue
        raw = p.read_bytes()
        texts = [raw.decode("utf-8", "ignore")]
        binary = b"\0" in raw[:65536] and not name.endswith(".pdf")
        if name.endswith(".pdf"):
            from pypdf import PdfReader
            r = PdfReader(p)
            texts = ["\n".join(q.extract_text() or "" for q in r.pages) + str(r.metadata)]
        for what, rule in {**RULES, **words}.items():
            if name == "tools/scan_private.py" and what in RULES:
                continue
            if binary and what == "email address":          # random bytes look like addresses; ask for a common ending
                rule = r"[A-Za-z0-9._%+-]{3,}@[A-Za-z0-9-]{3,}\.(com|org|net|edu|gov|io|de|uk|cn|jp)\b"
            for t in texts:
                for m in re.finditer(rule, t, re.I if what.startswith("word") else 0):
                    hits.append((name, what, t[max(0, m.start() - 25):m.end() + 25].replace("\n", " ")))
    log = git("log", "--all", "--format=%an <%ae> %cn <%ce>%n%B").decode()
    for what, rule in RULES.items():
        for m in re.finditer(rule, log):
            hits.append(("commit log", what, log[max(0, m.start() - 25):m.end() + 25].replace("\n", " ")))
    for h in hits:
        print("  FOUND", h)
    print(f"private scan: {len(hits)} finding(s)")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
