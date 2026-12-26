"""The small files behind the paper in its LaTeX form, cut or copied out of data/ and results/ of the full working record.

    python code/small_files.py OUT        writes all of them into the folder OUT

Nothing is decided here and no result is changed. Images are cut to the region around the clouds, winds to the box that the air paths
cross, tables to the columns that the paper needs. OUT/README.md in the new layout describes every file. The program verify.py there
starts from these files and compares its numbers with the printed ones.
"""
import csv
import datetime as dt
import json
import pathlib
import sys

import numpy as np
from scipy.ndimage import gaussian_filter

import lookalikes
import patches
import placebo
import plain_areas
import scene
import test1_wind as t1
import test2_before as t2
import test2_hirs
import test2_orbits as orbits
import test2_version7 as t7
import thir

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW, DER, RES = ROOT / "data" / "raw", ROOT / "data" / "derived", ROOT / "results"
load = lambda name: json.load(open(RES / f"{name}.json"))
HALF = {"cloud": (720, 620), "other": (480, 470)}                 # km from the middle of a view to its sides, east and north
VIEWS = {                                                           # name in the new file, orbit, middle of the view
    "1980-10-14_0414": (9963, (40.6, 90.5)), "1980-10-14_0556": (9964, (40.6, 90.5)), "1980-10-15_0432": (9977, (40.6, 90.5)),
    "1980-10-15_0615": (9978, (40.6, 90.5)), "1980-10-16_0634": (9992, (40.2, 91.7)), "1980-10-17_0509": (10005, (40.6, 90.5)),
    "1979-10-28_0441": (5099, (38.7, 79.0)), "1979-10-28_0624": (5100, (38.7, 79.0))}


def small(a, scale, kind):
    """Whole numbers instead of decimals. What is missing becomes the lowest number of the kind (0 for the unsigned ones)."""
    lowest = np.iinfo(kind).min
    return np.where(np.isfinite(a), np.round(np.nan_to_num(a) * scale), lowest).astype(kind)


def table(path, rows, columns=None):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns or list(rows[0]), lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(path.name, len(rows), "rows")


def orbit_file(orbit):
    for folder in (RAW, RAW / "other_days", RAW / "lookalike"):
        for f in folder.glob("*.TAP"):
            if f"o{orbit:05d}_" in f.name or f"orbit{orbit:05d}_" in f.name:
                return f
    raise SystemExit(f"no file for orbit {orbit}")


def fit(orbit):
    """Pointing correction of a pass, as it was found in the working record."""
    if orbit == 9992:
        r = load("observation")["registration"]
    elif orbit in (5099, 5100):
        r = json.load(open(DER / "lookalike_registration.json"))[str(orbit)]
    else:
        r = next(q for q in load("other_days")["registration"] if q["orbit"] == orbit)
    return r["offset"], r["north_km"]


def nimbus7(out):
    """Single samples of eight Nimbus 7 passes with their corrected places, and the height of the ground on the 10 km grid."""
    terrain, z = scene.Terrain(), {}
    for name, (orbit, middle) in VIEWS.items():
        ours = orbit == 9992
        o = thir.read(orbit_file(orbit))
        rows = scene.daytime(o)
        offset, north = fit(orbit)
        la, lo, vz, az, _ = scene.positions(o, rows, offset=offset, north_km=north)
        x, y = patches.to_xy(la, lo)
        x0, y0 = patches.to_xy(*middle)
        w, h = HALF["cloud" if ours else "other"]
        inside = (np.abs(x - x0) < w + 30) & (np.abs(y - y0) < h + 30) & (vz < 80)
        r, c = np.where(inside.any(1))[0], np.where(inside.any(0))[0]
        k = slice(r[0], r[-1] + 1), slice(c[0], c[-1] + 1)
        put = lambda key, a: z.__setitem__(f"{name}/{key}", a)
        put("kelvin64", small(o.t115[rows][k], 64, np.uint16))
        put("lat", small(la[k], 1e4, np.int32))
        put("lon", small(lo[k], 1e4, np.int32))
        put("zenith", small(vz[k], 100, np.int16))
        put("azimuth", small(az[k], 50, np.int16))
        put("seconds", np.array([(o.when(q) - dt.datetime.combine(o.when(q).date(), dt.time())).total_seconds() for q in rows[k[0]]]))
        put("line_sample", np.array([rows[k[0]][0], k[1].start]))
        # the grid cells of this view, and the height of the ground that the slanted view meets in each
        i = np.where(np.abs(patches.X - x0) <= w)[0]
        j = np.where(np.abs(patches.Y - y0) <= h)[0]
        g = patches.to_grid(o, offset, north, terrain)
        put("x_km", patches.X[i].astype(np.int16))
        put("y_km", patches.Y[j].astype(np.int16))
        put("ground_m", small(g["z"][np.ix_(j, i)], 1, np.int16))
        if ours:
            a, b, _, _, _ = scene.positions(o, rows, jitter=False)
            put("lat_in_file", small(a[k], 1e4, np.int32))
            put("lon_in_file", small(b[k], 1e4, np.int32))
            put("water_vapour_kelvin64", small(np.repeat(o.t67[rows], 2, axis=1)[k], 64, np.uint16))
            put("ground_m_of_sample", small(terrain.at(terrain.z, la[k], lo[k]), 1, np.int16))
    np.savez_compressed(out / "nimbus7_images.npz", **z)
    print("nimbus7_images.npz", round((out / "nimbus7_images.npz").stat().st_size / 1e6, 2), "MB", {n: z[f"{n}/lat"].shape for n in VIEWS})


def era5(out, box=(37.0, 45.25, 83.0, 100.0)):
    """Winds, vertical motion and heights of the pressure levels over the box, 01 to 07 UTC, and the temperature above the cloud."""
    a = t1.SmallAir("19801016")
    j, i = np.where((a.lat >= box[0]) & (a.lat <= box[1]))[0], np.where((a.lon >= box[2]) & (a.lon <= box[3]))[0]
    cut = lambda v, s: small(v[1:][:, :, j][:, :, :, i], s, np.int16)
    place = load("observation")["true_position"]
    lat, lon = place["10.5"]["lat"], place["10.5"]["lon"]
    height, kelvin = a.temperature(lat, lon, 6.57 * 3600)
    np.savez_compressed(out / "era5_air.npz", lat=a.lat[j], lon=a.lon[i], hpa=a.p, hour=np.arange(1, 8), east_cm_s=cut(a.u, 100), north_cm_s=cut(a.v, 100), up_mm_s=cut(a.w, 1000), height_m=cut(a.z4, 1),
                        column_place=np.array([lat, lon]), column_height_m=np.round(height, 1), column_kelvin=np.round(kelvin, 2))
    print("era5_air.npz", round((out / "era5_air.npz").stat().st_size / 1e6, 2), "MB")


def noaa6(out, x=(-800, 260), y=(-520, 460)):
    """The original image of 02:57 UTC, the two passes in the public record on the 10 km grid, and the pairs that compare them."""
    s = orbits.read(orbits.small("0257"))
    sx, sy = patches.to_xy(s["lat"], s["lon"])
    inside = (sx > x[0] - 30) & (sx < x[1] + 30) & (sy > y[0] - 30) & (sy < y[1] + 30)
    r, c = np.where(inside.any(1))[0], np.where(inside.any(0))[0]
    k = slice(r[0], r[-1] + 1), slice(c[0], c[-1] + 1)
    s7 = t7.read("19801016")
    g7, g5 = t2.to_grid(s7), t2.to_grid(t2.read("19801016", "des"))
    usual, terrain = np.where(np.isfinite(g7["clear"]), g7["clear"], g5["clear"]), scene.Terrain()
    g = orbits.to_grid(s, usual, terrain)
    i, j = np.where((patches.X >= x[0]) & (patches.X <= x[1]))[0], np.where((patches.Y >= y[0]) & (patches.Y <= y[1]))[0]
    box = np.ix_(j, i)
    z = dict(kelvin100=small(s["t"][k], 100, np.int16), lat=small(s["lat"][k], 1e4, np.int32), lon=small(s["lon"][k], 1e4, np.int32), zenith=small(s["vza"][k], 100, np.int16), seconds=s["sec"][k[0]],
             x_km=patches.X[i].astype(np.int16), y_km=patches.Y[j].astype(np.int16), ground_m=small(g["z"][box], 1, np.int16), usual_clear_kelvin100=small(usual[box], 100, np.int16),
             azimuth=small(g["az"][box], 50, np.int16))
    for name, hour in zip(("0117", "0257"), [h for h in t2.pass_times(g7) if h < t2.LAST]):
        q, own7, own5 = t7.together(g7, g5, hour)
        zen, az, _ = t7.view(s7, hour)
        own = np.isfinite(q["t"]) & (np.abs(q["sec"] / 3600 - hour) < t2.SAME_PASS)
        con = patches.surroundings(q["tz"]) - q["tz"]
        z.update({f"public_{name}_kelvin100": small(np.where(own, q["t"], np.nan)[box], 100, np.int16), f"public_{name}_contrast100": small(np.where(own, con, np.nan)[box], 100, np.int16),
                  f"public_{name}_usual_clear_kelvin100": small(q["clear"][box], 100, np.int16),
                  f"public_{name}_zenith": small(zen[box], 100, np.int16), f"public_{name}_azimuth": small(az[box], 50, np.int16), f"public_{name}_hour": np.array(hour)})
    # means over 3 by 3 cells where both show the pass, as in test2_orbits.agrees
    from scipy.ndimage import uniform_filter
    hour = t2.pass_times(g)[0]
    b = (patches.GLAT > 33) & (patches.GLAT < 49) & (patches.GLON > 74) & (patches.GLON < 104)
    m = np.isfinite(g["t"]) & np.isfinite(g7["t"]) & (np.abs(g7["sec"] / 3600 - hour) < t2.SAME_PASS)
    share = uniform_filter(m.astype(float), 3, mode="constant")
    mean = lambda a: uniform_filter(np.where(m, np.nan_to_num(a), 0.0), 3, mode="constant")[(share > 0.99) & b]
    z.update(pairs_original_kelvin100=small(mean(g["t"]), 100, np.int16), pairs_public_kelvin100=small(mean(g7["t"]), 100, np.int16))
    np.savez_compressed(out / "noaa6_images.npz", **z)
    print("noaa6_images.npz", round((out / "noaa6_images.npz").stat().st_size / 1e6, 2), "MB", z["lat"].shape, len(z["pairs_public_kelvin100"]), "pairs")


def hirs(out):
    """The views of the sounder inside the search areas, and what our cloud would have shown there."""
    rows = []
    s, steps, look, f = t2.read("19801016", "des"), t1.upwind_cloud(t1.SmallAir("19801016"), load("observation")), test2_hirs.pattern(), np.load(test2_hirs.SMALL)
    for k in range(len(f["files"])):
        p = {key: f[f"{key}_{k}"] for key in ("lat", "lon", "t", "hour", "edge", "line")}
        hour = float(p["hour"][np.nanmin(thir.distance_bearing(41.3, 89.2, p["lat"], p["lon"])[0], axis=1).argmin()])
        q = test2_hirs.views({key: v[np.abs(p["hour"] - hour) < 0.12] for key, v in p.items()})
        j, i = np.clip(t2.nearest(s["lat"], q["lat"]), 0, len(s["lat"]) - 1), np.clip(t2.nearest(s["lon"], q["lon"]), 0, len(s["lon"]) - 1)
        r = test2_hirs.judge(q, steps, hour, look, clear=s["clear"][j, i])[0]
        old = load("test2_hirs")["passes"][k]
        if r["rules"] != old["rules"]:
            raise SystemExit("the sounder: not the result of the working record")
        con = test2_hirs.surroundings(q) - q["tz"]
        for la, lo, t in r["views"]:
            a = np.unravel_index(np.nanargmin(np.abs(q["lat"] - la) + np.abs(q["lon"] - lo)), q["lat"].shape)
            rows.append(dict(pass_utc=r["pass_time"], lat=f"{la:.3f}", lon=f"{lo:.3f}", kelvin=f"{t:.2f}", colder_than_surroundings_k=f"{con[a]:.2f}",
                             cloud_would_show_k_as_written=f"{r['rules']['as_written']['signal_k']:.3f}", cloud_would_show_k_corrected=f"{r['rules']['corrected']['signal_k']:.1f}",
                             area_seen_as_written=f"{r['rules']['as_written']['seen']:.3f}", area_seen_corrected=f"{r['rules']['corrected']['seen']:.3f}"))
    table(out / "noaa6_sounder.csv", rows)


def trials(out):
    """Every imagined test of Test 3: as the program counted it, and word by word. And the second estimate with other satellites."""
    ours = list(csv.DictReader(open(RES / "test3_trials.csv")))
    # the same trials by the words of the rule, as in plain_areas.test3(True)
    plain_areas.plain()
    ends, plist, own = {}, {}, {}
    for r in list(csv.reader(open(DER / "endpoints.csv")))[1:]:
        ends.setdefault(int(r[0]), {})[r[1]] = [r[2]] + [float(v) for v in r[3:]]
    for r in csv.DictReader(open(DER / "patches.csv")):
        q = {k: float(r[k]) for k in ("x", "y", "depth_k", "area_km2")}
        q.update(isolated=r["isolated"] == "True", isolated_loose=r["isolated_loose"] == "True")
        plist.setdefault(int(r["orbit"]), []).append(q)
    c = np.load(DER / "patch_cells.npz")
    for orbit, strict, a, b in zip(c["orbit"], c["strict"], c["first"][:-1], c["first"][1:]):
        own.setdefault(int(orbit), []).append((bool(strict), c["cells"][a:b]))
    words = {}
    for f in sorted((DER / "passes").glob("*.npz")):
        k = int(f.stem)
        if k in ends:
            for t in plain_areas.by_the_words((str(f), ends[k], plist.get(k, []), own.get(k, []))):
                words[t["orbit"], t["site"]] = t
    plain_areas.winds.predicted_area = plain_areas.SMOOTHED                       # back to the areas of the program, for the slant of the view
    plain_areas.winds.gaussian_filter = gaussian_filter
    slant = {}
    for f in sorted((DER / "passes").glob("*.npz")):
        if int(f.stem) in ends:
            q = {s: np.array(r[1:]) for s, r in ends[int(f.stem)].items()}
            slant.update({key: view for key, view, _ in lookalikes.trial_views((str(f), q))})
    rows = []
    for t in ours:
        w = words[int(t["orbit"]), t["site"]]
        rows.append(dict(orbit=t["orbit"], time_utc=t["time"], place=int(t["site"][1:]), view_deg=f"{slant[int(t['orbit']), t['site']]:.3f}", area_km2=f"{float(t['area_km2']):.0f}", seen=t["seen"], clear=t["clear"], clear_loose=t["clear_loose"],
                         strict_k=f"{float(t['strict']):.2f}", loose_k=f"{float(t['loose']):.2f}", words_seen=f"{w['seen']:.4f}", words_clear=f"{w['clear']:.4f}", words_strict_k=f"{w['strict']:.2f}"))
    table(out / "imagined_tests.csv", rows)
    other = [dict(satellite=r["set"].split("_")[0], node=dict(asc="northward", des="southward")[r["set"].split("_")[1]], **r) for r in csv.DictReader(open(RES / "extra_avhrr.csv"))]
    rows = [dict(satellite=r["satellite"], node=r["node"], time_utc=r["time"], place=int(r["site"][1:]), seen=r["seen"], clear=r["clear"], strict_k=f"{float(r['strict']):.2f}") for r in other]
    table(out / "imagined_tests_other_satellites.csv", rows)
    table(out / "places.csv", [dict(place=int(s[1:]), name=n, lat=la, lon=lo) for s, n, la, lo in placebo.SITES])


def natural(out):
    """All isolated natural patches of the three Octobers, and the humidity at them and on ordinary clear days."""
    rows = []
    for r in csv.DictReader(open(DER / "patches.csv")):
        if r["isolated_loose"] == "True" and r["start"][:10] != placebo.TEST_DAY:
            when = dt.datetime.fromisoformat(r["start"]) + dt.timedelta(seconds=float(r["sec"]))
            rows.append(dict(time_utc=when.isoformat(timespec="seconds"), orbit=r["orbit"], lat=f"{float(r['lat']):.3f}", lon=f"{float(r['lon']):.3f}", colder_k=f"{float(r['depth_k']):.2f}",
                             area_km2=f"{float(r['area_km2']):.0f}", ring_clear=f"{float(r['ring_clear']):.3f}", isolation="strict" if r["isolated"] == "True" else "loose", coldest_k=f"{float(r['t_min']):.2f}", view_deg=f"{float(r['vza']):.1f}"))
    table(out / "natural_patches.csv", rows)
    rows = [dict(kind=dict(patch="natural cloud", clear="clear day")[r["kind"]], hour_utc=r["hour"], lat=r["lat"], lon=r["lon"], colder_k=r["depth_k"], humidity_over_ice=f"{float(r['rh_max']) / 100:.4f}", era5_cloud_cover=r["cloud_max"])
            for r in csv.DictReader(open(DER / "moisture_samples.csv"))]
    table(out / "humidity_samples.csv", rows)
    here = json.load(open(DER / "moisture_cloud.json"))
    rows = [dict(what="cloud", hour_utc=here["hour"], lat=f"{here['place'][0]:.3f}", lon=f"{here['place'][1]:.3f}", humidity_over_ice=f"{here['rh_max'] / 100:.4f}", era5_cloud_cover=f"{here['cloud_max']:.3f}")]
    rows += [dict(what="path", hour_utc=p["hour"], lat=f"{p['lat']:.3f}", lon=f"{p['lon']:.3f}", humidity_over_ice=f"{p['rh_max'] / 100:.4f}", era5_cloud_cover=f"{p['cloud_max']:.3f}") for p in here["path"]]
    table(out / "humidity_at_the_cloud.csv", rows)
    rows = [dict(day=r["day"], lat=r["lat"], lon=r["lon"], colder_k=r["depth_k"], isolation="strict" if r["strict"] == "True" else "loose", minutes_before=r["minutes"], area_km2=f"{float(r['area_km2']):.0f}", seen=r["seen"],
                 seen_clear=r["clear"], cold_patches=r["cold_patches"]) for r in csv.DictReader(open(DER / "earlier_pass.csv"))]
    table(out / "natural_clouds_one_pass_earlier.csv", rows)


def ozone(out):
    """Ozone of October 1980 around the area where the debris should have been on 17 October, with the cells of that area."""
    f, p = np.load(DER / "toms_october_1980.npz"), load("test4_prediction")
    rows = np.array([q for n in ("cloud_8_12_km", "higher_12_18_km") for q in p[n]["mask"]])
    lo, hi = rows.min(0) - 5, rows.max(0) + 5
    j, i = np.where((f["j"] >= lo[0]) & (f["j"] <= hi[0]))[0], np.where((f["i"] >= lo[1]) & (f["i"] <= hi[1]))[0]
    import test4_ozone as t4
    z = dict(lat=t4.TLAT[f["j"][j]], lon=t4.TLON[f["i"][i]], day=f["days"], dobson_units=f["ozone"][:, j][:, :, i].astype(np.int16))
    for key, name in (("area_8_to_12_km", "cloud_8_12_km"), ("area_12_to_18_km", "higher_12_18_km")):
        m = np.zeros((len(j), len(i)), bool)
        for a, b in p[name]["mask"]:
            m[a - f["j"][j[0]], b - f["i"][i[0]]] = True
        z[key] = m
    np.savez_compressed(out / "ozone_october_1980.npz", **z)
    print("ozone_october_1980.npz", z["dobson_units"].shape)


def records(out):
    """Records of the time, places of the other air bursts, balloon winds, the order of events, and numbers of single passes."""
    kinds = {"press of the time": "press of the time", "official note of the time": "official note of the time", "measured": "measured later", "list": "list", "report": "report", "memoir": "memory"}
    rows = [dict(source=r["source"], kind=kinds[r["kind"]], time_utc=r["time_utc"], lat=r["lat"], lon=r["lon"], lowest_km=r["low_km"], highest_km=r["high_km"], what_it_says=r["what_it_says"], link=r["link"])
            for r in csv.DictReader(open(ROOT / "data" / "records" / "test5_records.csv"))]
    table(out / "records.csv", rows)
    table(out / "air_bursts.csv", list(csv.DictReader(open(ROOT / "data" / "records" / "gupta_air_bursts.csv"))))
    rows = [dict(station=r["station"], time_utc=r["time"], hpa=r["hpa"], east_balloon=r["u_balloon"], north_balloon=r["v_balloon"], east_era5=r["u_era5"], north_era5=r["v_era5"]) for r in csv.DictReader(open(DER / "balloons.csv"))]
    table(out / "balloon_winds.csv", rows)
    names = {"1. Wind": "1. The air: wind", "1. Moisture": "1. The air: humidity", "2. NOAA-6, first instrument": "2. Before the test: public record", "2. NOAA-6, second instrument": "2. Before the test: sounder",
             "2. NOAA-6, version 7": "2. Before the test: public record, version 7", "2. NOAA-6, original recording": "2. Before the test: original recording", "3. Look-alikes": "3. Natural clouds",
             "3. Look-alikes, second estimate": "3. Natural clouds: other satellites", "4. Ozone": "4. Ozone", "5. Records of the time": "5. Records of the time"}
    rows = [dict(test=names[r["name"]], rules_on_github=r["on_github"], data_opened=r["opened"], result_committed=r["result"], commit_of_rules=r["rule_commit"], commit_of_result=r["result_commit"]) for r in load("timeline")["rows"]]
    table(out / "timeline.csv", rows)
    # the two Nimbus 7 passes around noon: when each crosses 65 degrees north, and the gap in the first
    rows = []
    for orbit in (9991, 9992):
        o = thir.read(orbit_file(orbit))
        lat = o.lat[:, o.lat.shape[1] // 2]
        at = next(o.when(i) for i in range(1, len(lat)) if lat[i - 1] < 65.0 <= lat[i])
        step = np.diff(o.seconds)
        k = int(step.argmax())
        gap = (o.when(k).strftime("%H:%M:%S"), o.when(k + 1).strftime("%H:%M:%S")) if step[k] > 60 else ("", "")
        rows.append(dict(orbit=orbit, crosses_65_north_utc=at.strftime("%H:%M:%S.%f")[:10], gap_from_utc=gap[0], gap_to_utc=gap[1]))
    table(out / "nimbus7_passes.csv", rows)


def drawing(out):
    """Two tables from which the figures are drawn: where the wind carries air from ground zero, and the outline of the area for the NOAA-6 image."""
    import contourpy
    rows = [dict(start_km=f"{q['release_km']:.1f}", end_km=f"{q['end_km']:.2f}", lat=f"{q['lat']:.4f}", lon=f"{q['lon']:.4f}", east_of_cloud_km=f"{q['miss_east']:.1f}", north_of_cloud_km=f"{q['miss_north']:.1f}",
                 distance_km=f"{q['miss_km']:.1f}", distance_in_expected_errors=f"{q['sigma']:.2f}") for q in load("test1_wind")["heights"]]
    table(out / "drift_by_height.csv", rows)
    cells = next(p for p in load("test2_orbits")["passes"] if p["pass_time"] == "02:57")["areas"]["corrected"]["cells"]
    m = np.zeros(patches.GLAT.shape)
    m[tuple(np.array(cells).T)] = 1
    lines = contourpy.contour_generator(patches.X, patches.Y, m).lines(0.5)
    x, y = max(lines, key=len).T
    r = np.maximum(np.hypot(x, y), 1e-9)                                     # from the grid back to latitude and longitude
    c, p0 = 2 * np.arcsin(r / (2 * thir.R_EARTH)), np.radians(patches.LAT_C)
    lat = np.degrees(np.arcsin(np.cos(c) * np.sin(p0) + y * np.sin(c) * np.cos(p0) / r))
    lon = patches.LON_C + np.degrees(np.arctan2(x * np.sin(c), r * np.cos(p0) * np.cos(c) - y * np.sin(p0) * np.sin(c)))
    print("closed outlines:", len(lines))
    table(out / "search_area.csv", [dict(lon=f"{a:.4f}", lat=f"{b:.4f}") for a, b in zip(lon, lat)])


def recount(out):
    """The second count of Test 3, by a session that wrote its own programs and fixed its own choices before it counted: the main count and
    the same count with one choice changed at a time."""
    r = json.load(open(ROOT / "review" / "recount" / "results.json"))
    row = lambda name, kind, q: dict(choice=name, isolation=kind, tests=q["trials"], hits=q["hits"], hits_from_60_k=q["hits60"], deepest_k=f"{q['deepest']:.1f}")
    rows = [row("main count", "strict", r["main"]["main"]), row("main count", "loose", r["main"]["loose"])]
    rows += [row(name, "strict", q["main"]) for name, q in r["other_choices"].items()]
    table(out / "recount.csv", rows)


def cloud_places(out):
    """The middle of the cloud in the image by every version of the positions, and the readings that give its temperature."""
    o, first, second = load("observation"), load("first/observation"), load("second/observation")
    spot = lambda name, q, note: dict(version=name, lat=f"{q['centre_lat']:.4f}", lon=f"{q['centre_lon']:.4f}", note=note)
    rows = [spot("in the file", o["as_filed"], "positions as NASA's file gives them"), spot("first", first["corrected"], "wrong: timing inside the lines, slanted view of high ground and sunlit slopes left out"),
            spot("second", second["corrected"], "wrong: took positions drawn as straight lines for computed ones"), spot("used", o["corrected"], "all corrections")]
    rows += [spot("other fit", q, name) for name, q in o["registration_variants"].items()]
    b = load("blind_reanalysis")
    ten = o["true_position"]["10"]
    rows.append(dict(version="used, top at 10 km", lat=f"{ten['lat']:.4f}", lon=f"{ten['lon']:.4f}", note="moved toward the satellite for a top at 10 km"))
    rows.append(dict(version="separate session, top at 10 km", lat=f"{b['centre_lat_10_km_top']:.4f}", lon=f"{b['centre_lon_10_km_top']:.4f}", note="own decoder and own corrections"))
    table(out / "cloud_places.csv", rows)
    a = o["two_channel"]["artificial"]
    rows = [dict(true_kelvin=f"{t:.0f}", reading_middle=f"{m:.2f}", reading_low=f"{x:.2f}", reading_high=f"{y:.2f}") for t, m, x, y in zip(a["true"], a["median"], a["low"], a["high"])]
    table(out / "artificial_clouds.csv", rows)


if __name__ == "__main__":
    folder = pathlib.Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    for step in (nimbus7, era5, noaa6, hirs, natural, ozone, records, drawing, recount, cloud_places, trials):
        if len(sys.argv) < 3 or step.__name__ in sys.argv[2:]:
            step(folder)
