"""What the original NOAA-6 file shows beyond what the rule of Test 2 asks for. For information: nothing here enters the result or the odds.

    python code/orbit_details.py        uses only the small files -> results/orbit_details.json

The rule itself is in test2_orbits.py. That program was on GitHub before the file was opened and has not been changed since. This one was
written afterward, to look for weak points: every single sample instead of the grid, lower limits, the nearest cold clouds outside the
search area and where the wind would have carried them, other heights, and the fit of the positions to version 7 of the public record.
An independent session found that the positions in the file lie some km too far west (review/orbit/). So the search is also done with moved
positions, over the whole range of its error.
"""
import datetime as dt
import json

import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt, label

import patches
import scene
import test1_wind as t1
import test2_before as t2
import test2_orbits as orbits
import test2_version7 as t7
import thir
import winds

DAY, IMAGE = dt.datetime(1980, 10, 16), dt.datetime(1980, 10, 16, 6, 34, 15)
NEAR = 25.0                             # km around the place where the cloud was later


def cells_of(q):
    m = np.zeros(patches.GLAT.shape, bool)
    m[tuple(np.array(q["cells"]).T)] = True
    return m


def raw(s, mask):
    """Every sample of the file whose place lies in the mask."""
    x, y = patches.to_xy(s["lat"], s["lon"])
    j, i = np.round((y - patches.Y[0]) / patches.CELL), np.round((x - patches.X[0]) / patches.CELL)
    ok = np.isfinite(j) & np.isfinite(i) & (j >= 0) & (j < mask.shape[0]) & (i >= 0) & (i < mask.shape[1])
    t = s["t"][ok][mask[j[ok].astype(int), i[ok].astype(int)]]
    return dict(samples=int(t.size), missing=int(np.isnan(t).sum()), coldest_k=float(np.nanmin(t)), one_percent_k=float(np.nanpercentile(t, 1)), median_k=float(np.nanmedian(t)))


def cold_clouds_outside(g, area, air, obs, when, count=5):
    """The nearest groups outside the area that would count as a cold patch, and how close the wind could have brought them to our cloud."""
    con = patches.surroundings(g["tz"]) - g["tz"]
    lab, n = label(np.nan_to_num(con, nan=-99) >= patches.EDGE, structure=np.ones((3, 3)))
    away, (jn, i_n) = distance_transform_edt(~area, return_indices=True)
    heights, out = np.arange(7.0, 12.01, 0.5), []
    for k in range(1, n + 1):
        m = lab == k
        depth, size = float(np.nanmax(con[m])), float(m.sum() * patches.CELL ** 2)
        if depth < t2.WEAK_K or size < t2.LEAST:
            continue
        w = np.where(m, con, 0)
        la, lo = float((patches.GLAT * w).sum() / w.sum()), float((patches.GLON * w).sum() / w.sum())
        near = np.unravel_index(np.argmin(np.where(m, away, np.inf)), m.shape)
        edge = jn[near], i_n[near]
        j, i = t2.cell(np.array([la]), np.array([lo]))
        # true place for each height, then forward with the wind to the time of our image
        a, b = thir.destination(la, lo, float(g["az"][j, i][0]), heights * np.tan(np.radians(float(g["vza"][j, i][0]))))
        a, b, _, _ = winds.paths(air, a, b, heights, when, (IMAGE - when).total_seconds(), vertical=True)
        ca, cb = t1.observed(heights, obs)
        miss = thir.distance_bearing(ca, cb, a, b)[0]
        out.append(dict(km_from_the_area=float(away[near] * patches.CELL), bearing=float(thir.distance_bearing(patches.GLAT[edge], patches.GLON[edge], patches.GLAT[near], patches.GLON[near])[1]) % 360,
                        area_km2=size, depth_k=depth, coldest_k=float(np.nanmin(g["t"][m])), lat=la, lon=lo, closest_to_our_cloud_later_km=float(miss.min())))
    return sorted(out, key=lambda q: q["km_from_the_area"])[:count]


def paths_seen(g, obs, air, hour, low, high, n=40000, seed=290):
    """Share of the ways along which a natural cloud between two heights could have come that this pass saw clear."""
    rng = np.random.default_rng(seed)
    h = rng.uniform(low, high, n)
    la, lo = t1.observed(h, obs)
    e, m = rng.normal(0, np.hypot(25.0, 8.0), n), rng.normal(0, np.hypot(25.0, 5.0), n)
    la, lo = thir.destination(la, lo, np.degrees(np.arctan2(e, m)), np.hypot(e, m))
    du, dv = rng.normal(0, winds.SD_WIND, n), rng.normal(0, winds.SD_WIND, n)
    when = DAY + dt.timedelta(hours=hour)
    la, lo, top, _ = winds.paths(air, la, lo, h, IMAGE, (when - IMAGE).total_seconds(), step=900.0, vertical=True, du=du, dv=dv)
    la, lo = t2.seen_from(g, la, lo, top)
    j, i = t2.cell(la, lo)
    con = patches.surroundings(g["tz"]) - g["tz"]
    clear = np.isfinite(g["t"]) & ~((con >= t2.HIDDEN) | (g["clear"] - g["t"] >= t2.HIDDEN))
    return float(clear[j, i].mean())


def shifts(g, daily, hour, reach=3):
    """Correlation with version 7 of the public record when the orbit image is moved by whole cells. The best place should be the stored one."""
    own = np.isfinite(daily["t"]) & (np.abs(daily["sec"] / 3600 - hour) < t2.SAME_PASS) & (patches.GLAT > 33) & (patches.GLAT < 49) & (patches.GLON > 74) & (patches.GLON < 104)
    out = {}
    for dj in range(-reach, reach + 1):
        for di in range(-reach, reach + 1):
            a = np.roll(np.roll(g["t"], dj, 0), di, 1)
            k = own & np.isfinite(a)
            out[(int(dj * patches.CELL), int(di * patches.CELL))] = float(np.corrcoef(a[k], daily["t"][k])[0, 1])
    best = sorted(out, key=out.get, reverse=True)
    return dict(not_moved=out[(0, 0)], best_shift_north_km=best[0][0], best_shift_east_km=best[0][1], best=out[best[0]], second_best=out[best[1]])


def moved(s, area, usual, terrain):
    """The same search with the positions put right, as the independent session found them. The worst value over its range of error."""
    q = json.load(open(scene.RESULTS / "orbit_check.json"))["positions_too_far"]
    contrast, count, clear = [], [], []
    for east in (q["west_km"] - q["error_km"], q["west_km"], q["west_km"] + q["error_km"]):
        for north in (q["south_km"] - q["error_km"], q["south_km"], q["south_km"] + q["error_km"]):
            la, lo = thir.destination(s["lat"], s["lon"], np.degrees(np.arctan2(east, north)), np.hypot(east, north))
            g = orbits.to_grid({**s, "lat": la, "lon": lo}, usual, terrain)
            own = np.isfinite(g["t"])
            found, con = t2.groups(g, area, own)
            hidden = own & ((con >= t2.HIDDEN) | (g["clear"] - g["t"] >= t2.HIDDEN))
            contrast, count, clear = contrast + [float(np.nanmax(con[area]))], count + [len(found)], clear + [float((own & ~hidden)[area].mean())]
    return dict(tried=len(count), cold_patches=max(count), greatest_contrast_k=max(contrast), least_seen_clear=min(clear))


def first_pass_where_hirs_counts_as_cold(first, daily, reach=35.0):
    """The rule for HIRS as first written also fails in the pass of 01:17 UTC, of which we have no original. What does the public record show at those places?"""
    p = next(p for p in json.load(open(scene.RESULTS / "test2_hirs.json"))["passes"] if p["pass_time"] == "01:17")
    out = []
    for v in p["rules"]["as_written"]["cold_views"]:
        near = thir.distance_bearing(v["lat"], v["lon"], patches.GLAT, patches.GLON)[0] < reach
        t = [g["t"][near & np.isfinite(g["t"]) & (np.abs(g["sec"] / 3600 - 1.28) < t2.SAME_PASS)] for g in (first, daily)]
        t = np.concatenate(t)
        out.append(dict(lat=v["lat"], lon=v["lon"], similar_by_the_rule=v["similar"], contrast_k=v["contrast_k"], hirs_k=v["t"], cells=int(t.size), coldest_k=float(t.min()), median_k=float(np.median(t))))
    similar = [q for q in out if q["similar_by_the_rule"]]
    return dict(places=out, similar=len(similar), coldest_at_the_similar_ones_k=min(q["coldest_k"] for q in similar))


def main():
    res, public = json.load(open(scene.RESULTS / "test2_orbits.json")), json.load(open(scene.RESULTS / "test2_version7.json"))
    obs = json.load(open(scene.RESULTS / "observation.json"))
    height = round(2 * json.load(open(scene.RESULTS / "test1_wind.json"))["height_from_temperature"]["km"]) / 2
    place = obs["true_position"][f"{height:g}"]
    air = t1.SmallAir("19801016")
    daily, first = t2.to_grid(t7.read("19801016")), t2.to_grid(t2.read("19801016", "des"))
    usual, terrain, out = np.where(np.isfinite(daily["clear"]), daily["clear"], first["clear"]), scene.Terrain(), {}
    for p in res["passes"]:
        if "against_patmosx" not in p:                          # this pass is known from the public record only
            continue
        name = p["pass_time"].replace(":", "")
        s = orbits.read(orbits.small(name))
        g = orbits.to_grid(s, usual, terrain)
        hour = t2.pass_times(g)[0]
        area = cells_of(p["areas"]["corrected"])
        earlier = cells_of(next(q for q in public["passes"] if q["pass_time"] == p["pass_time"])["areas"]["corrected"])      # the area as it was used with the public record
        con, own = patches.surroundings(g["tz"]) - g["tz"], np.abs(daily["sec"] / 3600 - hour) < t2.SAME_PASS
        near = thir.distance_bearing(place["lat"], place["lon"], s["lat"], s["lon"])[0] <= NEAR
        out[name] = dict(
            pass_time=p["pass_time"], area_km2=float(area.sum() * patches.CELL ** 2), area_cells=int(area.sum()), area_cells_also_used_with_version_7=int((area & earlier).sum()),
            in_the_area=raw(s, area), with_50_km_around=raw(s, binary_dilation(area, iterations=5)), with_100_km_around=raw(s, binary_dilation(area, iterations=10)),
            greatest_contrast_k=float(np.nanmax(con[area])), greatest_contrast_with_100_km_around_k=float(np.nanmax(con[binary_dilation(area, iterations=10)])),
            most_below_the_usual_clear_sky_k=float(np.nanmax((usual - g["t"])[area])), usual_clear_sky_from_this_pass=float(own[area].mean()),
            usual_clear_sky_minus_seen_k=dict(where_it_is_from_this_pass=float(np.nanmedian((usual - g["t"])[area & own])), where_it_is_from_the_other_pass=float(np.nanmedian((usual - g["t"])[area & ~own]))),
            greatest_contrast_for_the_older_positions_k=[p["areas"][k]["greatest_contrast"] for k in ("second", "first")],
            cold_clouds_outside=cold_clouds_outside(g, area, air, obs, DAY + dt.timedelta(hours=hour)),
            paths_seen_clear={"7_to_12_km": paths_seen(g, obs, air, hour, 7.0, 12.0), "5_to_18_km": paths_seen(g, obs, air, hour, 5.0, 18.0)},
            place_of_the_cloud=dict(samples=int(np.isfinite(s["t"][near]).sum()), coldest_k=float(np.nanmin(s["t"][near])), warmest_k=float(np.nanmax(s["t"][near]))) if np.isfinite(s["t"][near]).any() else None,
            against_version_7=shifts(g, daily, hour), with_moved_positions=moved(s, area, usual, terrain))
    out["0117_where_hirs_counts_as_cold"] = first_pass_where_hirs_counts_as_cold(first, daily)
    json.dump(out, open(scene.RESULTS / "orbit_details.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
