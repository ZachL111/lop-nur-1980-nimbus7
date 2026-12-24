"""Download the Nimbus 7 THIR orbit files listed in data/manifest/thir_files.tsv from NASA GES DISC.

A free NASA Earthdata account is needed (https://urs.earthdata.nasa.gov), with the application
"NASA GESDISC DATA ARCHIVE" approved in the account's profile. The script asks for the user name and
password in the terminal. They are sent only to urs.earthdata.nasa.gov, kept in memory, never written to
disk, and never printed.

    python code/fetch_thir.py            # all files in the list
    python code/fetch_thir.py --year 1980
    python code/fetch_thir.py --check    # no login: only report what is already here

Files that are already present and complete are skipped, so the command can be repeated after an interruption.
"""
import argparse
import concurrent.futures as cf
import getpass
import hashlib
import pathlib
import struct
import sys
import threading
from urllib.parse import urljoin, urlparse

import requests

ROOT = pathlib.Path(__file__).resolve().parent.parent
LIST = ROOT / "data" / "manifest" / "thir_files.tsv"
OUT = ROOT / "data" / "external" / "thir"
BASE = "https://acdisc.gesdisc.eosdis.nasa.gov/data/Nimbus7_THIR_Level1/THIRN7L1CLDT.001"
LOGIN_HOST = "urs.earthdata.nasa.gov"
AGENT = {"User-Agent": "lop-nur-1980-fetch/1.0"}


class LoginError(RuntimeError):
    pass


def wanted(year=None):
    rows = []
    for line in LIST.read_text().splitlines():
        if line.startswith("#") or not line.strip():
            continue
        y, doy, name, _size = line.split("\t")
        if year is None or int(y) == year:
            rows.append((int(y), int(doy), name))
    return rows


def looks_complete(path):
    """A good file is a chain of length-prefixed blocks that ends exactly at a tape mark."""
    try:
        data = path.read_bytes()
    except OSError:
        return False
    pos, blocks = 0, 0
    while pos + 4 <= len(data):
        n = struct.unpack_from("<I", data, pos)[0]
        if n == 0:
            pos += 4
            continue
        if n > 100_000 or pos + 8 + n > len(data):
            return False
        if struct.unpack_from("<I", data, pos + 4 + n)[0] != n:
            return False
        pos += 8 + n
        blocks += 1
    return pos == len(data) and blocks > 10


def get(session, url, auth):
    """Follow the login redirects by hand so that the password only ever goes to the login host."""
    for _ in range(12):
        host = urlparse(url).hostname
        r = session.get(url, headers=AGENT, timeout=120, allow_redirects=False,
                        auth=auth if host == LOGIN_HOST else None)
        if r.status_code in (301, 302, 303, 307, 308):
            url = urljoin(url, r.headers["Location"])
            continue
        if r.status_code == 401:
            raise LoginError("NASA did not accept that user name and password.")
        if host == LOGIN_HOST:
            raise LoginError("Login worked, but the account has not approved 'NASA GESDISC DATA ARCHIVE'.\n"
                             "Open https://urs.earthdata.nasa.gov/approve_app?client_id=e2WVk8Pw6weeLUKZYOxvTQ "
                             "in a browser, approve it, and run this command again.")
        r.raise_for_status()
        return r.content
    raise LoginError("Too many redirects while logging in.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--year", type=int)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    files = wanted(a.year)
    OUT.mkdir(parents=True, exist_ok=True)
    missing = [f for f in files if not looks_complete(OUT / f[2])]
    print(f"{len(files)} files in the list, {len(files) - len(missing)} already here, {len(missing)} to fetch")
    if a.check or not missing:
        return 0
    print("\nNASA Earthdata login. It goes only to urs.earthdata.nasa.gov and is not saved.")
    auth = (input("  user name: ").strip(), getpass.getpass("  password (stays hidden while you type): "))

    local = threading.local()
    lock = threading.Lock()
    done = [0]

    def job(item):
        y, doy, name = item
        if not hasattr(local, "s"):
            local.s = requests.Session()
            local.s.trust_env = False
        data = get(local.s, f"{BASE}/{y}/{doy:03d}/{name}", auth)
        tmp = OUT / (name + ".part")
        tmp.write_bytes(data)
        if not looks_complete(tmp):
            tmp.unlink()
            raise RuntimeError(f"{name}: what arrived is not a complete tape file")
        tmp.replace(OUT / name)
        with lock:
            done[0] += 1
            print(f"  {done[0]:3d}/{len(missing)}  {name}  {len(data) / 1e6:.1f} MB", flush=True)

    try:
        job(missing[0])                       # one file first, so a wrong password shows at once
    except LoginError as e:
        print(f"\n{e}")
        return 2
    failed = []
    with cf.ThreadPoolExecutor(6) as ex:
        futures = {ex.submit(job, m): m for m in missing[1:]}
        for f in cf.as_completed(futures):
            if f.exception():
                failed.append((futures[f][2], str(f.exception())[:150]))
    sums = [f"{hashlib.sha256((OUT / n).read_bytes()).hexdigest()}  {n}"
            for _, _, n in files if (OUT / n).exists()]
    (OUT / "SHA256SUMS").write_text("\n".join(sums) + "\n")
    for n, why in failed:
        print("  failed:", n, why)
    print(f"\nDone: {len(files) - len(failed)} of {len(files)} files here." +
          (" Run the same command again to retry the failed ones." if failed else " You can close this tab."))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
