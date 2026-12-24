"""Do the small files in this repository hold what the original files say?

    python tools/check_extracts.py        needs the originals in data/external -> data/manifest/extracts_checked.csv

The programs that made the small files cannot check themselves, so this one shares no code with them. It opens the originals in another way
(h5py instead of netCDF4, every value looked up by its own latitude and longitude, the text files of TOMS cut by columns) and compares each
value. The largest difference must not exceed what rounding to the stored step allows. Whoever has no originals can read the result.
Not compared here: the ground heights, and the tables of the balloons.
"""
import csv
import datetime as dt
import gzip
import hashlib
import math
import pathlib
import re
import struct
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXT, DER, RAW = ROOT / "data" / "external", ROOT / "data" / "derived", ROOT / "data" / "raw"
rows = []


def note(small, original, values, largest, allowed, unit):
    good = values > 0 and largest <= allowed
    rows.append([small, original, values, f"{largest:.6g}", f"{allowed:.6g}", unit, "good" if good else "DIFFERENT"])
    print(f"{'good     ' if good else 'DIFFERENT'} {small}: {values} values, largest difference {largest:.4g}, allowed {allowed:.4g} {unit}", flush=True)


def records(raw):
    """Records of a tape file: length, body, length."""
    pos, out = 0, []
    while pos + 4 <= len(raw):
        n = struct.unpack_from("<I", raw, pos)[0]
        if n == 0:
            pos += 4
            continue
        out.append(raw[pos + 4:pos + 4 + n])
        pos += 8 + n
    return out


def tapes():
    """Whole orbits must be the same bytes. Every record of a part must stand in the original, in the same order and without a gap."""
    for f in sorted(RAW.glob("*.TAP")):
        a, b = (hashlib.sha256(p.read_bytes()).hexdigest() for p in (f, EXT / "thir" / f.name))
        note(f"raw/{f.name}", f.name, f.stat().st_size, 0.0 if a == b else 1.0, 0.0, "bytes")
    for f in sorted(RAW.glob("*/*.TAP")):
        orbit = re.search(r"orbit(\d+)", f.name).group(1)
        original = next((EXT / "thir").glob(f"*_o{orbit}_*.TAP"))
        part, whole = records(f.read_bytes()), records(original.read_bytes())
        place = {hashlib.sha256(b).digest(): k for k, b in enumerate(whole)}
        at = [place.get(hashlib.sha256(b).digest(), -9) for b in part]
        wrong = sum(k < 0 for k in at) + sum(b - a != 1 for a, b in zip(at[1:], at[2:]))       # the first record is the header of the file
        note(f"raw/{f.parent.name}/{f.name}", original.name, len(part), float(wrong), 0.0, "records")


def era5():
    lat0, lon0 = 28.0, 66.0                                 # the stored fields run from 28 N and 66 E in steps of 0.25 degree
    levels = [50, 70, 100, 125, 150, 175, 200, 225, 250, 300, 350, 400, 450, 500, 550, 600, 650, 700, 750, 775, 800, 825, 850, 875, 900, 925, 950]
    for name in ("air_19801016", "air_downwind"):
        f = np.load(DER / f"{name}.npz")
        k = [levels.index(int(round(p))) for p in f["p"]]
        j, i = np.rint((f["lat"] - lat0) / 0.25).astype(int), np.rint((f["lon"] - lon0) / 0.25).astype(int)
        for v in "uvwtz":
            step, n, worst = 1 / float(f[f"scale_{v}"]), 0, 0.0
            for h, when in enumerate(f["hours"]):
                field = np.load(EXT / "era5" / f"{v}_{dt.datetime.fromisoformat(str(when)):%Y%m%d%H}.npy", mmap_mode="r")
                d = np.abs(f[v][h] * step - np.asarray(field[np.ix_(k, j, i)], float))
                n, worst = n + d.size, max(worst, float(d.max()))
            note(f"derived/{name}.npz, {v}", "ERA5 fields of the same hours", n, worst, step / 2 * 1.002, {"t": "K", "z": "m2/s2", "w": "Pa/s"}.get(v, "m/s"))


def unpack(x):
    """Values of a packed variable, with nothing where the file says that there is nothing."""
    a = x[()].squeeze()
    empty = np.zeros(a.shape, bool)
    for q in ("_FillValue", "missing_value"):
        if q in x.attrs:
            empty |= a == np.ravel(x.attrs[q])[0]
    one = lambda name, usual: float(np.ravel(x.attrs.get(name, usual))[0])
    return np.where(empty, np.nan, a.astype(float) * one("scale_factor", 1.0) + one("add_offset", 0.0))


def noaa6():
    import h5py
    files = [("noaa6_19801016_des", "patmosx/patmosx_v05r03_NOAA-06_des_d19801016_c20140329.nc", dict(t="temp_11_0um_nom", clear="temp_11_0um_nom_clear_sky", vza="sensor_zenith_angle")),
             ("noaa6_19801016_asc", "patmosx/patmosx_v05r03_NOAA-06_asc_d19801016_c20140329.nc", dict(t="temp_11_0um_nom", clear="temp_11_0um_nom_clear_sky", vza="sensor_zenith_angle")),
             ("noaa6_v7_19801016", "patmosx_v7/patmosx_v07r00_NOAA-06_des_d19801016_c20260902.nc", dict(t="temp_ch31", clear="temp_clear_sky_ch31", vza="sensor_zenith_angle"))]
    for name, path, names in files:
        f = np.load(DER / f"{name}.npz")
        with h5py.File(EXT / path) as d:
            la, lo = unpack(d["latitude"]), unpack(d["longitude"])
            la, lo = (la[:, 0], lo[0]) if la.ndim == 2 else (la, lo)
            j, i = (np.array([int(np.abs(axis - v).argmin()) for v in want]) for axis, want in ((la, f["lat"]), (lo, f["lon"])))
            for key, v in list(names.items()) + [("hour", "scan_line_time" if "scan_line_time" in d else "datetime")]:
                a = unpack(d[v])[np.ix_(j, i)]
                if v == "datetime":                                                     # seconds since 1970; the hours of the next day are left out
                    a = a / 3600 - 24 * np.floor(np.nanmin(unpack(d[v])) / 86400)
                    a[a >= 24] = np.nan
                elif key == "hour":
                    a[(a < 0) | (a > 24)] = np.nan
                step = 1 / (2500.0 if key == "hour" else 100.0)
                mine = np.where(f[key] == 65535, np.nan, f[key] * step)
                both = np.isfinite(mine) & np.isfinite(a)
                lost = int((np.isfinite(mine) != np.isfinite(a)).sum())                          # a value on one side only
                note(f"derived/{name}.npz, {key}", path.split("/")[1], int(both.sum()), float(np.abs(mine - a)[both].max()) + 1000.0 * lost, step / 2 * 1.03, "h" if key == "hour" else "degrees" if key == "vza" else "K")


def orbits():
    """The original NOAA-6 orbits: every kept scan line is looked up by its time, and all its samples are compared. The zip is read as it was downloaded."""
    import io
    import zipfile

    import h5py
    for small in sorted(DER.glob("noaa6_orbit_*.npz")):
        f = np.load(small)
        name = str(f["origin"])
        with zipfile.ZipFile(EXT / "noaa6_orbits" / name.replace(".nc", ".zip")) as z, h5py.File(io.BytesIO(z.read(name))) as d:
            sec = d["acq_time"][()] - dt.datetime(1980, 10, 16, tzinfo=dt.timezone.utc).timestamp()
            at = np.array([int(np.abs(sec - v).argmin()) for v in f["sec"]])
            flagged = (d["qual_flags"][()][at][:, 1:4] != 0).any(1)
            good = bool((np.diff(at) == 1).all()) and int(flagged.sum()) == int(f["dropped"])
            note(f"derived/{small.name}, sec", name, len(at), float(np.abs(sec[at] - f["sec"]).max()) + (0.0 if good else 1000.0), 0.0005, "s")
            for key, v, step, unit in (("lat", "latitude", 0.0, "degrees"), ("lon", "longitude", 0.0, "degrees"), ("t", "brightness_temperature_channel_4", 0.01, "K"), ("vza", "sensor_zenith_angle", 0.01, "degrees")):
                a, mine = unpack(d[v])[at], f[key].astype(float)
                if step:
                    mine = np.where(f[key] == -32768, np.nan, mine * step)
                if key == "t":
                    a[flagged] = np.nan
                both = np.isfinite(mine) & np.isfinite(a)
                lost = int((np.isfinite(mine) != np.isfinite(a)).sum())
                note(f"derived/{small.name}, {key}", name, int(both.sum()), float(np.abs(mine - a)[both].max()) + 1000.0 * lost, step / 2 * 1.03 or 0.00001, unit)


def hirs():
    """Every line is looked up in the orbit file by its number and decoded byte by byte: place, time, and the counts turned into a temperature."""
    f = np.load(DER / "noaa6_hirs_19801016.npz")
    slot = 10                                               # channel 8 (11.1 um) is the eleventh of the twenty channels in each frame
    for k, name in enumerate(f["files"]):
        raw = (EXT / "hirs" / str(name)).read_bytes()
        raw = gzip.decompress(raw) if raw[:2] == bytes([31, 139]) else raw
        lines = {}
        for at in range(4256, len(raw) - 4255, 4256):
            lines.setdefault(struct.unpack_from(">h", raw, at)[0], at)
        n, far, late, warm, lost = 0, 0.0, 0.0, 0.0, 0
        for row, number in enumerate(f[f"line_{k}"]):
            at = lines[int(number)]
            half = struct.unpack_from(">HHH", raw, at + 2)
            hour = ((half[1] & 2047) * 65536 + half[2]) / 3.6e6
            late = max(late, abs(hour - float(f[f"hour_{k}"][row])))
            a2, a1, a0 = (struct.unpack_from(">i", raw, at + 16 + 12 * (20 + slot) + 4 * q)[0] / 2.0 ** e for q, e in enumerate((44, 30, 22)))
            c0, c1, c2 = (struct.unpack_from(">i", raw, at + 16 + 12 * (40 + slot) + 4 * q)[0] / 2.0 ** e for q, e in enumerate((22, 30, 44)))
            for v in range(56):
                la, lo = (x / 128 for x in struct.unpack_from(">hh", raw, at + 740 + 4 * v))
                far = max(far, abs(la - float(f[f"lat_{k}"][row, v])), abs(lo - float(f[f"lon_{k}"][row, v])))
                count = struct.unpack_from(">h", raw, at + 964 + 44 * v + 2 * (2 + slot))[0]
                x = c0 + c1 * count + c2 * count * count
                radiance = a0 + a1 * x + a2 * x * x
                mine = float(f[f"t_{k}"][row, v])
                theirs = (1.4387752 * 900.64 / math.log(1 + 1.1910427e-5 * 900.64 ** 3 / radiance) - 0.185) / 0.99961 if radiance > 0 else float("nan")
                theirs = theirs if 150 <= theirs <= 350 else float("nan")
                if math.isnan(mine) != math.isnan(theirs):
                    lost += 1
                elif not math.isnan(mine):
                    n, warm = n + 1, max(warm, abs(mine - theirs))
        note(f"derived/noaa6_hirs_19801016.npz, t_{k}", str(name), n, warm + 1000.0 * lost, 0.0001, "K")
        note(f"derived/noaa6_hirs_19801016.npz, places_{k}", str(name), 112 * len(f[f"line_{k}"]), far, 0.00001, "degrees")
        note(f"derived/noaa6_hirs_19801016.npz, hour_{k}", str(name), len(f[f"line_{k}"]), late, 0.00001, "h")


def toms():
    f = np.load(DER / "toms_october_1980.npz")
    for kind, short in (("ozone", "ozone"), ("reflectivity", "reflc"), ("aerosol", "aersl")):
        n, wrong = 0, 0
        for day in f["days"]:
            text = (EXT / "toms" / f"L3_{short}_n7t_198010{day:02d}.txt").read_text().splitlines()[3:]
            bands, now = {}, ""
            for line in text:
                m = re.search(r"\s+lat\s*=\s*(-?\d+\.\d)", line)
                now += line[1:m.start()] if m else line[1:]
                if m:
                    now = now.ljust(864)
                    bands[round(float(m.group(1)) + 89.5)] = [int(now[3 * k:3 * k + 3].strip() or 0) for k in range(288)]
                    now = ""
            for a, j in enumerate(f["j"]):
                mine, theirs = f[kind][int(day) - 1, a], np.array(bands[int(j)])[f["i"]]
                n, wrong = n + len(mine), wrong + int((mine != theirs).sum())
        note(f"derived/toms_october_1980.npz, {kind}", "31 daily maps", n, float(wrong), 0.0, "values that differ")


def main():
    for part in (tapes, era5, noaa6, orbits, hirs, toms):
        part()
    out = ROOT / "data" / "manifest" / "extracts_checked.csv"
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["file", "original", "values_compared", "largest_difference", "allowed_by_rounding", "unit", "result"])
        w.writerows(rows)
    bad = sum(r[-1] != "good" for r in rows)
    print(f"{len(rows)} comparisons, {bad} different")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
