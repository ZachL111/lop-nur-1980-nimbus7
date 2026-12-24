"""Step 1: re-derive the observation from the raw orbit file. Writes results/observation.json."""
import concurrent.futures as cf
import json
import pathlib
import warnings

import numpy as np
from scipy.ndimage import label

import cloud_temperature
import patches
import scene
import thir

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
F9992 = RAW / "Nimbus7-THIRCLDT_1980m1016t053044_o09992_DR6306.TAP"
F9991 = RAW / "Nimbus7-THIRCLDT_1980m1016t034632_o09991_DR6306.TAP"
GZ = (40.719, 89.651)
SHOT = np.datetime64("1980-10-16T04:30:29.67")
warnings.filterwarnings("ignore", category=RuntimeWarning)


def channel_lag(t, t6, ms=np.arange(14, 170)):
    """Offset s for which 6.7 um sample m sees the same place as 11.5 um sample 2m + s."""
    b3 = np.full(t.shape, np.nan, np.float32)
    b3[:, 1:-1] = (t[:, :-2] + t[:, 1:-1] + t[:, 2:]) / 3         # 20 mrad against 7 mrad field of view
    ss, r = np.arange(-7, 5), []
    for s in ss:
        x = 2 * ms + s
        a, b = t6[:, ms], b3[:, x]
        da, db = np.diff(a, axis=1), np.diff(b, axis=1)
        k = np.isfinite(da) & np.isfinite(db)
        r.append(np.corrcoef(da[k], db[k])[0, 1])
    r = np.array(r)
    k = int(r.argmax())
    y0, y1, y2 = r[k - 1:k + 2]
    return float(ss[k] + 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)), float(y1)


def two_channel_temperature(o, rows, cloud_rows, seed=2, boot=400):
    """The first way of measuring the temperature of the cloud, from the slope of 6.7 um against 11.5 um radiance.
    Along a line of growing cloud cover both radiances move from the clear value toward those of a black body at
    the cloud's temperature. It averages three samples of one line only, but the 6.7 um channel also sees the lines beside it.
    That makes the result too warm. cloud_temperature.py replaces it; this one is kept for the first two versions."""
    c115, c67 = o.count115[rows].astype(float), o.count67[rows].astype(float)
    r115, r67 = c115 / 8.0, c67 / 64.0                                  # W m-2 sr-1, NASA's scale factors
    r115[c115 == 255] = np.nan
    r67[c67 == 255] = np.nan
    m = np.arange(8, 18)                                               # 6.7 um samples around the cloud
    x115 = np.stack([np.nanmean(r115[:, 2 * k - 2 - 1:2 * k - 2 + 2], 1) for k in m], 1)
    near = np.arange(len(rows))
    lo, hi = cloud_rows
    ref = ((near >= lo - 16) & (near < lo - 3)) | ((near > hi + 3) & (near <= hi + 16))
    d115 = np.nanmedian(x115[ref], 0) - x115
    d67 = np.nanmedian(r67[ref][:, m], 0) - r67[:, m]
    base115, base67 = np.nanmedian(x115[ref], 0), np.nanmedian(r67[ref][:, m], 0)
    in_cloud = (near >= lo) & (near <= hi)
    J, K = np.where(in_cloud[:, None] & (d115 > 0.08 * base115))
    temps = np.arange(190.0, 260.0, 0.25)
    B115 = np.interp(temps, o.lut115[1:255], np.arange(1, 255) / 8.0)
    B67 = np.interp(temps, o.lut67[1:255], np.arange(1, 255) / 64.0)

    def solve(idx):
        a, b, k = d115[J[idx], K[idx]], d67[J[idx], K[idx]], K[idx]
        # model: d67 = cover * (base67 - B67(T)), d115 = cover * (base115 - B115(T)); least squares over T
        ratio = (base67[k][None] - B67[:, None]) / (base115[k][None] - B115[:, None])
        cost = ((b[None] - ratio * a[None]) ** 2).sum(1)
        return temps[cost.argmin()]

    all_ = np.arange(len(J))
    rng = np.random.default_rng(seed)
    bs = np.array([solve(rng.choice(all_, len(all_))) for _ in range(boot)])
    a, b = d115[J, K], d67[J, K]
    corr = np.corrcoef(d115[lo - 6:hi + 7].ravel(), d67[lo - 6:hi + 7].ravel())[0, 1]
    return dict(kelvin=float(solve(all_)), low=float(np.percentile(bs, 16)), high=float(np.percentile(bs, 84)),
                low95=float(np.percentile(bs, 2.5)), high95=float(np.percentile(bs, 97.5)), pairs=int(len(J)),
                correlation_aligned=float(corr), largest_cover=float(np.max(a / (base115[K] - np.interp(solve(all_), temps, B115)))))


OTHER_WAYS = {"ground out to 1,000 km": dict(radius=1000.0), "seen more than 55 degrees from vertical": dict(radius=1000.0, views=(55, 90)),
              "seen less than 55 degrees from vertical": dict(radius=1000.0, views=(0, 55)), "without sunlit slopes": dict(sunlit=False)}


def another_way(job):
    """The registration once more, with another choice of ground or of terrain maps."""
    name, centre = job
    o = thir.read(F9992)
    return scene.register(o, scene.daytime(o), scene.Terrain(), centre, **OTHER_WAYS[name])


def main():
    o = thir.read(F9992)
    rows = scene.daytime(o)
    t, t6 = o.t115[rows], o.t67[rows]
    terrain = scene.Terrain()
    out = {"file": F9992.name, "orbit": o.orbit, "scans": int(len(o.count115))}

    # the cloud as the file gives it
    la0, lo0, vz0, az0, _ = scene.positions(o, rows, jitter=False)
    d0, b0 = thir.distance_bearing(*GZ, la0, lo0)
    lab, _ = label((t < 285) & (d0 < 300), structure=np.ones((3, 3)))
    k = np.unravel_index(np.nanargmin(np.where(d0 < 300, t, np.nan)), t.shape)
    m = lab == lab[k]
    back = float(np.nanmedian(t[(d0 < 300) & (t >= 285)]))
    when = np.datetime64(o.when(rows[k[0]]))
    minutes = float((when - SHOT) / np.timedelta64(1, "s")) / 60
    cen = lambda la, lo: thir.latlon(((back - t[m])[:, None] * thir.unit(la[m], lo[m])).sum(0))
    c = cen(la0, lo0)
    dist = thir.distance_bearing(*GZ, *c)
    out["as_filed"] = dict(t_min=float(t[k]), lat=float(la0[k]), lon=float(lo0[k]), scan=int(rows[k[0]]), sample=int(k[1]),
                           time=str(when)[:22], minutes_after=minutes, seconds_after=minutes * 60, background=back,
                           samples_below_285=int(m.sum()), first_scan=int(rows[np.where(m)[0].min()]), last_scan=int(rows[np.where(m)[0].max()]),
                           centre_lat=float(c[0]), centre_lon=float(c[1]), centre_km=float(dist[0]), centre_bearing=float(dist[1]))
    away = thir.distance_bearing(float(la0[k]), float(lo0[k]), la0, lo0)[0]
    out["isolation"] = {f"nearest_below_{q}": float(np.nanmin(np.where((t < q) & ~m & (vz0 < 80), away, np.nan))) for q in (285, 270, 250)}

    # line jitter, and how much of it the timing rule explains (the edge of the disc was not used to find the rule)
    ja, jb, left, right = scene.line_shift(t)
    seg = np.arange(k[0] - 12, k[0] + 12)
    phase = (rows[seg] - rows[0]) % 4
    out["jitter"] = dict(pattern=[float(np.median(ja[seg][phase == q])) for q in range(4)],
                         within_class_sd=[float(np.std(ja[seg][phase == q])) for q in range(4)])
    from scipy.ndimage import uniform_filter1d
    true = scene.places(o, rows)

    def scatter(e, rule):
        x = np.array([np.interp(v, np.arange(368), a) if rule else v for v, a in zip(np.nan_to_num(e, nan=np.nanmedian(e)), true)])
        d = (x - uniform_filter1d(x, 40, mode="nearest"))[np.isfinite(e)]
        return float((np.percentile(d, 84) - np.percentile(d, 16)) / 2)

    out["jitter"].update(largest=float(np.ptp(out["jitter"]["pattern"])), edge_scatter_as_stored=scatter(left, False), edge_scatter_with_rule=scatter(left, True))

    # channel alignment
    s, r = channel_lag(o.t115, o.t67)
    parts = [channel_lag(o.t115[a:a + 600], o.t67[a:a + 600])[0] for a in range(0, 4800, 600)]
    out["channel_lag"] = dict(offset=s, correlation=r, by_section=parts, sd=float(np.std(parts)))

    # registration and corrected position
    reg = scene.register(o, rows, terrain, (float(la0[k]), float(lo0[k])), boot=60)
    la1, lo1, _, _, _ = scene.positions(o, rows)
    la, lo, vz, az, _ = scene.positions(o, rows, offset=reg["offset"], north_km=reg["north_km"])
    moved = thir.distance_bearing(float(la1[k]), float(lo1[k]), float(la[k]), float(lo[k]))
    reg["km_at_cloud"] = float(moved[0])
    reg["km_east_at_cloud"] = float(moved[0] * np.sin(np.radians(moved[1])))
    reg["km_east_sd"] = float(reg["km_east_at_cloud"] / reg["offset"] * reg["offset_sd"])
    out["registration"] = reg
    out["registration_variants"] = {}
    with cf.ProcessPoolExecutor(len(OTHER_WAYS)) as ex:
        others = list(ex.map(another_way, [(name, (float(la0[k]), float(lo0[k]))) for name in OTHER_WAYS]))
    for name, q in zip(OTHER_WAYS, others):
        e, f, _, _, _ = scene.positions(o, rows, offset=q["offset"], north_km=q["north_km"])
        g = cen(e, f)
        out["registration_variants"][name] = dict(offset=q["offset"], north_km=q["north_km"], r2=q["r2"], centre_lat=float(g[0]), centre_lon=float(g[1]))
    c = cen(la, lo)
    dist = thir.distance_bearing(*GZ, *c)
    vzc, azc = float(np.average(vz[m], weights=(back - t[m]))), float(np.average(az[m], weights=(back - t[m])))
    out["corrected"] = dict(centre_lat=float(c[0]), centre_lon=float(c[1]), centre_km=float(dist[0]), centre_bearing=float(dist[1]),
                            coldest_lat=float(la[k]), coldest_lon=float(lo[k]), view_zenith=vzc, bearing_to_satellite=azc,
                            parallax_km_per_km=float(np.tan(np.radians(vzc))))
    a = out["as_filed"]
    gone = thir.distance_bearing(a["centre_lat"], a["centre_lon"], *c)
    out["corrected"].update(east_of_file_km=float(gone[0] * np.sin(np.radians(gone[1]))), north_of_file_km=float(gone[0] * np.cos(np.radians(gone[1]))))
    for v in out["registration_variants"].values():
        d, b = thir.distance_bearing(float(c[0]), float(c[1]), v["centre_lat"], v["centre_lon"])
        v.update(east_km=float(d * np.sin(np.radians(b))), north_shift_km=float(d * np.cos(np.radians(b))))
    out["true_position"] = {}
    for h in (5, 6, 7, 8, 9, 9.3, 9.5, 10, 11, 12, 13, 14, 16, 18) + (() if scene.FIRST or scene.SECOND else (10.5, 15)):
        p = thir.destination(c[0], c[1], azc, h * np.tan(np.radians(vzc)))
        q = thir.distance_bearing(*GZ, *p)
        out["true_position"][str(h)] = dict(lat=float(p[0]), lon=float(p[1]), km=float(q[0]), bearing=float(q[1]))

    # cloud temperature from both channels
    r0, r1 = np.where(m)[0].min(), np.where(m)[0].max()
    out["two_channel"] = two_channel_temperature(o, rows, (r0, r1))
    if not (scene.FIRST or scene.SECOND):
        out["two_channel_first_way"] = out["two_channel"]
        out["two_channel"] = cloud_temperature.measure(o, int(rows[k[0]]), int(k[1]))

    # the patch finder on this pass, and its natural patches
    g = patches.to_grid(o, reg["offset"], reg["north_km"], terrain)
    found, con, _ = patches.find(g)
    near = min(found, key=lambda p: thir.distance_bearing(p["lat"], p["lon"], *c)[0])
    out["patch"] = near
    out["patches_in_pass"] = dict(strict=int(sum(p["isolated"] for p in found)), loose=int(sum(p["isolated_loose"] for p in found)), all=len(found))

    # faint streak: strip 26 km wide along the line from the cloud through ground zero, against its two sides
    up = float(thir.distance_bearing(float(c[0]), float(c[1]), *GZ)[1])
    dd, bb = thir.distance_bearing(*GZ, la, lo)
    along, across = dd * np.cos(np.radians(bb - up)), dd * np.sin(np.radians(bb - up))
    tz = t + 0.0065 * (terrain.at(terrain.z, la, lo) - 800)
    out["streak"] = dict(bearing_upwind=up, bins=[])
    for a0, a1 in ((-90, -50), (-50, -10), (-10, 20), (20, 40), (40, 60), (60, 80), (80, 110)):
        i = np.isfinite(tz) & (along >= a0) & (along < a1) & (np.abs(across) < 13)
        j = np.isfinite(tz) & (along >= a0) & (along < a1) & (np.abs(across) > 28) & (np.abs(across) < 65)
        out["streak"]["bins"].append(dict(upwind_from_km=a0, upwind_to_km=a1, kelvin=float(tz[i].mean() - tz[j].mean()),
                                          se=float(tz[j].std() / np.sqrt(i.sum())), n=int(i.sum())))

    # the earlier pass: data gap
    p = thir.read(F9991)
    ds = np.diff(p.seconds)
    j = int(ds.argmax())
    out["orbit_9991_gap"] = dict(orbit=p.orbit, start=str(p.when(j))[:22], end=str(p.when(j + 1))[:22], seconds=float(ds[j]))
    scene.RESULTS.mkdir(parents=True, exist_ok=True)
    (scene.RESULTS / "observation.json").write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    r = main()
    for key in ("as_filed", "isolation", "jitter", "channel_lag", "registration", "registration_variants", "corrected", "two_channel", "patch", "patches_in_pass", "orbit_9991_gap"):
        print(key, json.dumps(r[key]))
    print("true position", {h: [round(v["lat"], 2), round(v["lon"], 2), round(v["km"]), round(v["bearing"])] for h, v in r["true_position"].items()})
    print("streak", [(q["upwind_from_km"], q["upwind_to_km"], round(q["kelvin"], 1), round(q["se"], 1)) for q in r["streak"]["bins"]])
