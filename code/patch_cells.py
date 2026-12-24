"""Which cells of the grid belong to each isolated patch?

    python code/patch_cells.py nimbus7        needs the THIR orbit files (code/fetch_thir.py), some minutes        -> data/derived/patch_cells.npz
    python code/patch_cells.py others         needs the daily files of the second estimate (code/extra_avhrr.py)   -> data/derived/avhrr_patch_cells.npz

The lists of patches (patches.csv, avhrr_patches.csv) have the middle, the area and the depth of every patch, but not its cells. They are needed
to count Test 3 exactly by the words of its rule (code/plain_areas.py). The steps are those of "placebo.py passes" and "extra_avhrr.py passes",
and every patch must come out as it stands in the list.
"""
import concurrent.futures as cf
import csv
import pathlib
import sys

import numpy as np
from scipy.ndimage import label

import extra_avhrr
import patches
import placebo

DER = placebo.DER


def cells_of(found, con):
    """Cells of every loosely isolated patch, as places in the flat grid."""
    lab, _ = label(np.nan_to_num(con, nan=-99) >= patches.EDGE, structure=np.ones((3, 3)))
    out = []
    for p in found:
        if not p["isolated_loose"]:
            continue
        deepest = np.where((con == np.float32(p["depth_k"])) & (lab > 0))
        k = next(lab[j, i] for j, i in zip(*deepest) if (lab == lab[j, i]).sum() * patches.CELL ** 2 == p["area_km2"])
        out.append((p, np.flatnonzero(lab == k).astype(np.int32)))
    return out


def one_year(job):
    """The part of placebo.passes() after the grids, for the passes of one October."""
    grids = [g for g in map(placebo._safe_grid, job) if g]
    stack = np.stack([g[2]["t"] for g in grids])
    n = np.isfinite(stack).sum(0)
    with np.errstate(all="ignore"):
        ref = np.where(n >= placebo.REF_MIN, np.nanpercentile(stack, placebo.REF_PCT, axis=0), np.nan)
    out = []
    for orbit, _, g in grids:
        low = g["z"] < placebo.MAX_Z_OFFSET
        d = (g["t"] - ref)[low & np.isfinite(g["t"]) & np.isfinite(ref)]
        if len(d) < 2000:
            continue
        found, con, _ = patches.find(g, ref + float(np.percentile(d, 70)))
        out += [(orbit, p, c) for p, c in cells_of(found, con)]
    return out


def one_day_pass(job):
    """The part of extra_avhrr._state() that finds the patches in one pass, at full sharpness."""
    _, orbit, _, g, ref = job
    low = g["z"] < placebo.MAX_Z_OFFSET
    d = (g["t"] - ref)[low & np.isfinite(g["t"]) & np.isfinite(ref)]
    if len(d) < 1000:
        return []
    found, con, _ = patches.find(g, ref + float(np.percentile(d, 70)))
    return [(orbit, p, c) for p, c in cells_of(found, con)]


def others():
    sets, jobs = {}, []
    with cf.ProcessPoolExecutor(8) as ex:
        for name, g in ex.map(extra_avhrr._grid, sorted(map(str, extra_avhrr.PARTS.glob("*.npz")))):
            sets.setdefault(tuple(name.split("_")[2:4]), []).append((name, g))
        for key, gs in sorted(sets.items()):
            stack = np.stack([g["t"] for _, g in gs])
            n = np.isfinite(stack).sum(0)
            with np.errstate(all="ignore"):
                ref = np.where(n >= placebo.REF_MIN, np.nanpercentile(stack, placebo.REF_PCT, axis=0), np.nan)
            for name, g in gs:
                for start, p in extra_avhrr.split(name, g):
                    jobs.append((key, len(jobs) + 1, start, p, ref))
        rows = [q for part in ex.map(one_day_pass, jobs, chunksize=1) for q in part]
    save(rows, [r for r in csv.DictReader(open(DER / "avhrr_patches.csv")) if r["blurred"] == "0"], DER / "avhrr_patch_cells.npz")


def nimbus7():
    files = sorted(map(str, placebo.EXT.glob("Nimbus7-THIRCLDT_*.TAP")))
    with cf.ProcessPoolExecutor(8) as ex:
        regs = list(ex.map(placebo._reg, files))
        fits = {f: r for f, r, _ in regs if r and not r["at_limit"] and r["r2"] >= 0.2}
        middle = float(np.median([r["offset"] for r in fits.values()])), float(np.median([r["north_km"] for r in fits.values()]))
        jobs = {}
        for f in files:
            r = fits.get(f)
            jobs.setdefault(pathlib.Path(f).name.split("_")[1][:4], []).append((f, r["offset"], r["north_km"]) if r else (f, *middle))
        rows = [q for part in ex.map(one_year, jobs.values()) for q in part]
    save(rows, list(csv.DictReader(open(DER / "patches.csv"))), DER / "patch_cells.npz")


def save(rows, listed, path):
    """Only if every patch is the same as in the list."""
    listed = [r for r in listed if r["isolated_loose"] == "True"]
    mine = {(o, round(p["x"], 4), round(p["y"], 4)): (p, c) for o, p, c in rows}
    if len(rows) != len(listed) or len(mine) != len(rows):
        raise SystemExit(f"{len(rows)} patches here, {len(listed)} in the list")
    cells, first, strict, orbit = [], [0], [], []
    for r in listed:                                                                          # in the order of the list
        p, c = mine[int(r["orbit"]), float(r["x"]), float(r["y"])]
        if round(p["depth_k"], 4) != float(r["depth_k"]) or len(c) * patches.CELL ** 2 != float(r["area_km2"]) or p["isolated"] != (r["isolated"] == "True"):
            raise SystemExit(f"another patch than in the list: {r}")
        cells.append(c)
        first.append(first[-1] + len(c))
        strict.append(p["isolated"])
        orbit.append(int(r["orbit"]))
    np.savez_compressed(path, cells=np.concatenate(cells), first=np.array(first, np.int32), strict=np.array(strict), orbit=np.array(orbit, np.int32))
    print(len(listed), "loosely isolated patches,", sum(strict), "of them strictly,", first[-1], "cells; all as in the list")


if __name__ == "__main__":
    {"nimbus7": nimbus7, "others": others}[sys.argv[1]]()
