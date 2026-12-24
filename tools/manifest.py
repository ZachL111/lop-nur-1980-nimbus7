"""Checksums and origin of every data file.

    python tools/manifest.py            write data/SHA256SUMS (files in the repository) and data/manifest/downloads.tsv (originals kept outside it)
    python tools/manifest.py --check    compare the files in the repository with data/SHA256SUMS; exit code 1 if one differs
"""
import concurrent.futures as cf
import csv
import datetime as dt
import hashlib
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA, SUMS, LIST = ROOT / "data", ROOT / "data" / "SHA256SUMS", ROOT / "data" / "manifest" / "downloads.tsv"
NCEI = "https://www.ncei.noaa.gov/data/"
ERA5 = {"u": ("131_u", "uv"), "v": ("132_v", "uv"), "w": ("135_w", "sc"), "t": ("130_t", "sc"), "q": ("133_q", "sc"), "z": ("129_z", "sc"), "cc": ("248_cc", "sc"), "ciwc": ("247_ciwc", "sc")}


def digest(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for part in iter(lambda: f.read(2 ** 20), b""):
            h.update(part)
    return h.hexdigest()


def own_files():
    """Everything under data/ that belongs to the repository, except the list itself."""
    return sorted(p for p in DATA.rglob("*") if p.is_file() and "external" not in p.relative_to(DATA).parts and p != SUMS and not p.name.startswith("."))


def origin(p):
    """Where a downloaded file came from."""
    folder, name = p.parent.name, p.name
    if folder == "era5":
        var, when = name[:-4].split("_")
        code, grid = ERA5[var]
        return (f"https://nsf-ncar-era5.s3.amazonaws.com/e5.oper.an.pl/{when[:6]}/e5.oper.an.pl.128_{code}.ll025{grid}.{when[:8]}00_{when[:8]}23.nc",
                f"hour {when[8:]}, cut to 28 to 54 N, 66 to 130 E, 50 to 950 hPa")
    if folder == "thir":
        year, doy = next((r[0], r[1]) for r in csv.reader(open(DATA / "manifest" / "thir_files.tsv"), delimiter="\t") if len(r) > 2 and r[2] == name)
        return f"https://acdisc.gesdisc.eosdis.nasa.gov/data/Nimbus7_THIR_Level1/THIRN7L1CLDT.001/{year}/{int(doy):03d}/{name}", "Earthdata login. Downloaded by the author in December 2026 for the earlier search; the time is that of the copy" if "o0999" in name else "Earthdata login"
    if folder == "igra":
        return NCEI + f"integrated-global-radiosonde-archive/access/data-por/{name.split('.')[0]}-data.txt.zip", ""
    if folder == "patmosx_v7":
        return f"https://noaa-cdr-patmosx-radiances-and-clouds-pds.s3.amazonaws.com/data/v07r00/1980/{name}", ""
    if folder in ("patmosx", "patmosx_parts"):
        year = re.search(r"_d(\d{4})", name).group(1)
        return NCEI + f"avhrr-reflectance-cloud-properties-patmos-extended/access/{year}/{p.stem}.nc", "cut to the region by code/extra_avhrr.py" if folder == "patmosx_parts" else ""
    if folder == "noaa6_orbits":
        return "https://data.eumetsat.int/product/EO:EUM:DAT:0862", "free EUMETSAT account. Downloaded by the author"
    if folder == "positions":
        return ("https://dap.ceda.ac.uk/neodc/eocis/data/global_and_regional/sea_surface_temperature/CDR_v3/AVHRR/L2P/v3.0/AVHRR06_G/1980/10/16/" + name,
                "only its positions and times are used, to try code/test2_orbits.py on invented images")
    if folder == "hirs":
        return "https://dap.ceda.ac.uk/neodc/fiduceo/data/fcdr/hirs/v2.00/noaa06/noaa06_hirs_1980/Oct/16/" + name, ""
    if folder == "toms":
        kind = {"ozone": "ozone", "reflc": "reflectivity", "aersl": "aerosol"}.get(name.split("_")[1], name.split("_")[1])
        return f"https://acd-ext.gsfc.nasa.gov/anonftp/toms/nimbus7/data/{kind}/Y1980/{name}", ""
    if folder == "terrain":
        z = re.match(r"(\d+)_(\d+)_(\d+)\.png", name)
        return ("https://s3.amazonaws.com/elevation-tiles-prod/terrarium/" + "/".join(z.groups()) + ".png" if z else "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/" + name), ""
    return "", ""


def write():
    with cf.ThreadPoolExecutor(4) as ex:
        ext = [p for p in sorted((DATA / "external").rglob("*")) if p.is_file() and p.parent != DATA / "external" and p.suffix not in (".part",) and ".tmp" not in p.name and p.name != SUMS.name and not p.name.startswith(".")]
        if ext:
            with open(LIST, "w", newline="") as f:
                w = csv.writer(f, delimiter="\t", lineterminator="\n")
                w.writerow(["file", "bytes", "sha256", "saved_utc", "source", "note"])
                for p, h in zip(ext, ex.map(digest, ext)):
                    q = p.stat()
                    w.writerow([p.relative_to(DATA / "external"), q.st_size, h, dt.datetime.fromtimestamp(q.st_mtime, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), *origin(p)])
        own = own_files()
        SUMS.write_text("".join(f"{h}  {p.relative_to(DATA)}\n" for p, h in zip(own, ex.map(digest, own))))
    print(len(own), "files in the repository,", len(ext), "originals outside it")


def check():
    want = {name: h for h, name in (line.split(None, 1) for line in SUMS.read_text().splitlines())}
    have = {str(p.relative_to(DATA)): digest(p) for p in own_files()}
    bad = [f"changed: {k}" for k in want if k in have and have[k] != want[k]] + [f"missing: {k}" for k in want if k not in have] + [f"not in the list: {k}" for k in have if k not in want]
    return bad


if __name__ == "__main__":
    if "--check" in sys.argv:
        wrong = check()
        print("\n".join(wrong) if wrong else "all data files agree with data/SHA256SUMS")
        sys.exit(1 if wrong else 0)
    write()
