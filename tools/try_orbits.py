"""Try code/test2_orbits.py on invented images, without opening a real one.

    python tools/try_orbits.py POSITIONS.nc

POSITIONS.nc gives the true place of every pixel of the pass of 02:57 UTC on 16 October 1980. It is an open sea-temperature file
(ESA CCI, 19801016022720-ESACCI-L2P_GHRSST-SSTskin-AVHRR06_G-CDR3.0-v02.0-fv01.0.nc). Only its positions and times are read.
Three images are invented on these pixels: a clear one, one with a cloud like ours on the path, and one with a small faint cloud.
They must end in PASS, FAIL and UNCLEAR.
"""
import json
import pathlib
import sys
import tempfile

import netCDF4
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "code"))

import patches  # noqa: E402
import scene  # noqa: E402
import test1_wind as t1  # noqa: E402
import test2_before as t2  # noqa: E402
import test2_orbits as orb  # noqa: E402
import thir  # noqa: E402

RADIUS, HEIGHT = 6371.0, 820.0                                    # km


def positions(path):
    with netCDF4.Dataset(path) as d:
        la, lo = np.ma.filled(d["lat"][:].astype(float), np.nan), np.ma.filled(d["lon"][:].astype(float), np.nan)
        start = float(d["time"][0]) + 347155200.0                 # seconds since 1981 to seconds since 1970
        line = np.ma.filled(np.ma.median(np.ma.masked_invalid(d["sst_dtime"][0].astype(float)), axis=1), np.nan)
    n = np.arange(len(line))
    good = np.isfinite(line)
    if good.sum() > 100:
        line = np.polyval(np.polyfit(n[good], line[good], 1), n)
    else:
        line = 0.5 * n                                            # two lines a second
    return la, lo, start + line


def write(path, la, lo, when, t):
    mid = la.shape[1] // 2
    arc = thir.distance_bearing(la, lo, la[:, mid:mid + 1], lo[:, mid:mid + 1])[0] / RADIUS
    v = np.degrees(np.arctan2(np.sin(arc), np.cos(arc) - RADIUS / (RADIUS + HEIGHT)))
    with netCDF4.Dataset(path, "w") as d:
        for k, n in (("y", la.shape[0]), ("x", la.shape[1]), ("num_flags", 7)):
            d.createDimension(k, n)
        for k, a in (("latitude", la), ("longitude", lo), ("brightness_temperature_channel_4", t), ("sensor_zenith_angle", v)):
            d.createVariable(k, "f4", ("y", "x"), fill_value=-32767.0)[:] = np.ma.masked_invalid(a)
        w = d.createVariable("acq_time", "f8", ("y",))
        w.units, w[:] = "seconds since 1970-01-01 00:00:00", when
        d.createVariable("qual_flags", "i2", ("y", "num_flags"))[:] = 0
        d.createVariable("global_quality_flag", "i2", ())[...] = 0
        d.gac_filename = "invented"
    return v


def main():
    la, lo, when = positions(sys.argv[1])
    keep = ((la > 20) & (la < 62) & (lo > 50) & (lo < 140)).any(1)
    la, lo, when = la[keep], lo[keep], when[keep]
    terrain, rng = scene.Terrain(), np.random.default_rng(7)
    ground = np.nan_to_num(terrain.at(terrain.z, la, lo))
    base = 278.0 - patches.LAPSE * ground - 0.4 * (la - 41) + rng.normal(0, 0.8, la.shape)
    air = t1.SmallAir("19801016")
    obs = json.load(open(ROOT / "results" / "observation.json"))
    steps = t1.upwind_cloud(air, obs)
    hour = float(np.median((when - 340502400.0)[((la > 38) & (la < 44) & (lo > 86) & (lo < 94)).any(1)])) / 3600
    _, pla, plo, h = min(steps, key=lambda q: abs((q[0] - orb.DAY).total_seconds() / 3600 - hour))
    ten = np.abs(h - 10) < 0.5
    place = thir.latlon(thir.unit(pla[ten], plo[ten]).mean(0))
    clear = np.where(True, 278.0 - patches.LAPSE * np.nan_to_num(terrain.at(terrain.z, patches.GLAT, patches.GLON)) - 0.4 * (patches.GLAT - 41), 0)
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        for name, size, cold, want in (("clear", 0, 0, "PASS"), ("a cloud like ours", 45.0, 72.0, "FAIL"), ("a small faint cloud", 16.0, 36.0, "UNCLEAR")):
            t = base.copy()
            if size:
                # drawn where the slanted view would show a cloud at 10 km
                mid = la.shape[1] // 2
                arc, az = thir.distance_bearing(la, lo, la[:, mid:mid + 1], lo[:, mid:mid + 1])
                v = np.arctan2(np.sin(arc / RADIUS), np.cos(arc / RADIUS) - RADIUS / (RADIUS + HEIGHT))
                tla, tlo = thir.destination(la, lo, az, 10.0 * np.tan(v))
                d, b = thir.distance_bearing(place[0], place[1], tla, tlo)
                t -= cold * np.exp(-(d / size) ** 4)
            nc = pathlib.Path(tmp) / f"{want}.nc"
            write(nc, la, lo, when, t)
            npz = orb.cut(nc, pathlib.Path(tmp) / f"{want}.npz")
            g = orb.to_grid(orb.read(npz), clear, terrain)
            daily = dict(t=g["t"] + 0.5, sec=g["sec"])            # stands in for PATMOS-x
            passes = orb.judge([npz], daily, clear, air, dict(corrected=(obs, steps)))
            got = orb.result(passes)
            print("==", name, "->", got, "(wanted", want + ")")
            orb.show(dict(passes=passes, result=got))
            ok &= got == want
    print("all as wanted" if ok else "NOT as wanted")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
