"""Numbers that the text needs in another form than the tests write them -> results/summary.json. Nothing new is decided here."""
import csv
import datetime as dt
import json
import math
import pathlib

import numpy as np

import patches
import placebo
import test1_wind as t1
import test2_before
import test2_version7
import thir
import thir_files
import winds

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "results"
SHOT = dt.datetime(1980, 10, 16, 4, 30, 29, 670000)
R, H = 6371.0, 955.0                      # km, Earth and orbit
AVERAGE_CLOUD = {"0.6_mt": (8.5, 15.5), "1.15_mt": (10.0, 18.0)}      # km, base and top on the average curve of HASL-328, figure 3, to half a kilometre
IFOV = 0.007                              # radian, 11.5 um channel (THIR guide, page 28)


def load(name):
    p = RES / f"{name}.json"
    return json.load(open(p)) if p.exists() else None


def words(minutes):
    m = int(round(minutes))
    return f"{m // 60} h {m % 60:02d} min" if m >= 60 else f"{m} min"


def view_of_the_trials():
    """How slanted was the view in the second estimate for Test 3? View angle in the middle of the area where each imagined test puts its cloud."""
    sites = {s: (la, lo) for s, _, la, lo in placebo.SITES}
    ends = {(int(r[0]), r[1]): [float(v) for v in r[3:]] for r in list(csv.reader(open(ROOT / "data" / "derived" / "avhrr_endpoints.csv")))[1:]}
    n, passes, angle, hit = len(winds.HEIGHTS), {}, [], []
    for r in csv.DictReader(open(RES / "extra_avhrr.csv")):
        if r["set"] not in ("TIROS-N_asc", "NOAA-07_asc") or float(r["seen"]) < placebo.SEEN or float(r["clear"]) < placebo.CLEAR:
            continue
        k = int(r["orbit"])
        if k not in passes:
            passes[k] = placebo.load_pass(ROOT / "data" / "derived" / "avhrr_passes" / f"{k:05d}.npz")
        p, e = passes[k], ends[(k, r["site"])]
        mask, _ = winds.predicted_area(np.array(e[:n]), np.array(e[n:]), *sites[r["site"]], p["vza"], p["az"])
        angle.append(float(np.nanmean(p["vza"][mask])))
        hit.append(float(r["strict"]) >= patches.PEAK)
    angle, hit = np.array(angle), np.array(hit)
    return dict(trials=len(angle), hits=int(hit.sum()), beyond_60=int((angle > 60).sum()), beyond_65=int((angle > 65).sum()), hits_beyond_60=int(hit[angle > 60].sum()), largest=float(angle.max()), largest_of_a_hit=float(angle[hit].max()))


def main():
    o, w, t2, z, b = load("observation"), load("test1_wind"), load("test2_before"), load("test4_ozone"), load("check_balloons")
    out = {}
    image = dt.datetime.fromisoformat(o["as_filed"]["time"])
    out["image_after_test"] = words((image - SHOT).total_seconds() / 60)
    # footprint of one sample at the cloud
    zen = math.radians(o["corrected"]["view_zenith"])
    nadir = math.asin(R / (R + H) * math.sin(zen))
    reach = R * math.sin(zen - nadir) / math.sin(nadir)
    out["sample_km_along_track"], out["sample_km_along_scan"] = IFOV * reach, IFOV * reach / math.cos(zen)
    out["surroundings_minus_coldest"] = o["as_filed"]["background"] - o["as_filed"]["t_min"]
    height = round(2 * w["height_from_temperature"]["km"]) / 2           # where the air of that day is as cold as the cloud, to half a kilometre
    top = o["true_position"][f"{height:g}"]
    out["height_km"] = height
    out["cloud_km"], out["cloud_bearing"], out["cloud_lat"], out["cloud_lon"] = top["km"], top["bearing"], top["lat"], top["lon"]
    out["cloud_speed_m_s"] = top["km"] * 1000 / (image - SHOT).total_seconds()
    out["patch_across_km"] = 2 * math.sqrt(o["patch"]["area_km2"] / math.pi)
    g = o["orbit_9991_gap"]
    out["gap_start"], out["gap_end"] = g["start"][11:16], g["end"][11:16]
    out["gap_covers_minutes_after"] = (dt.datetime.fromisoformat(g["end"]) - SHOT).total_seconds() / 60
    out["jitter_samples"] = max(abs(k) for k in o["jitter"]["pattern"])
    out["scan_lines"] = o["as_filed"]["last_scan"] - o["as_filed"]["first_scan"] + 1
    out["balloon_stations"] = len({r["station"] for r in csv.DictReader(open(ROOT / "data" / "derived" / "balloons.csv"))})
    # wind
    h = {q["release_km"]: q for q in w["heights"]}
    for name, k in (("9.5", 9.5), ("height_from_temperature", height), ("11", 11.0), ("best_of_all", w["best_height_5_18"])):
        out[f"wind_{name}"] = dict(release_km=k, km=h[k]["km"], bearing=h[k]["bearing"], sigma=h[k]["sigma"], miss_km=h[k]["miss_km"])
    good, runs = [k for k in sorted(h) if h[k]["sigma"] <= 2], []
    for k in good:
        if runs and k - runs[-1][1] <= 0.5:
            runs[-1][1] = k
        else:
            runs.append([k, k])
    out["heights_within_2_sigma"] = runs
    # debris from different heights ends up along a line; its length and direction between 8 and 12 km
    d, b = thir.distance_bearing(h[8.0]["lat"], h[8.0]["lon"], h[12.0]["lat"], h[12.0]["lon"])
    out["debris_line_8_to_12_km"] = dict(length_km=float(d), bearing=float(b) % 360)
    out["largest_other_fit_km"] = max(math.hypot(q["east_km"], q["north_shift_km"]) for q in o["registration_variants"].values())
    low = w["strip"]["low_wind"][0]
    out["lowest_air_km"] = math.hypot(low["east_km"], low["north_km"])
    out["lowest_air_bearing"] = math.degrees(math.atan2(low["east_km"], low["north_km"])) % 360
    out["strip_kelvin"] = -next(q["kelvin"] for q in o["streak"]["bins"] if q["upwind_from_km"] == 20)
    # the first version of the position, and the independent re-analysis
    first, blind = load("first/observation")["corrected"], load("blind_reanalysis")
    c = o["corrected"]
    out["first_version_off_km"] = float(thir.distance_bearing(first["centre_lat"], first["centre_lon"], c["centre_lat"], c["centre_lon"])[0])
    second = load("second/observation")["corrected"]
    out["second_version_off_km"] = float(thir.distance_bearing(second["centre_lat"], second["centre_lon"], c["centre_lat"], c["centre_lon"])[0])
    out["third_farther_from_ground_zero_km"] = c["centre_km"] - first["centre_km"]
    # its cloud temperature, read in the real air of that day instead of a standard atmosphere
    air = t1.SmallAir("19801016")
    height_m, temp = air.temperature(float(top["lat"]), float(top["lon"]), 6.57 * 3600)
    cold = int(np.argmin(np.where(height_m < 16000, temp, 999)))
    out["blind_top_in_air_of_the_day_km"] = float(np.interp(-blind["top_temperature_k"], -temp[:cold + 1], height_m[:cold + 1]) / 1000)
    # debris higher up: how far from the middle of the cloud the image would show it, and how cold the air is there
    up = [k for k in h if 12 <= k <= 18]
    kelvin = [float(np.interp(h[k]["end_km"] * 1000, height_m, temp)) for k in up]
    out["debris_12_to_18_km"] = dict(farthest_km=max(h[k]["miss_km"] for k in up), coldest_air_k=min(kelvin), warmest_air_k=max(kelvin),
                                     all_to_the_east=all(h[k]["miss_east"] > 0 for k in up))
    # a cloud of the average height for such an explosion, with debris spread evenly over it: where would its middle be, and how cold is the air there?
    out["average_cloud"] = {}
    for name, (low_km, high_km) in AVERAGE_CLOUD.items():
        col = [k for k in h if low_km <= k <= high_km]
        east, north = (float(np.mean([h[k][q] for k in col])) for q in ("miss_east", "miss_north"))
        out["average_cloud"][name] = dict(from_km=low_km, to_km=high_km, miss_km=math.hypot(east, north), sigma=math.hypot(east / w["sigma_km"][0], north / w["sigma_km"][1]),
                                          air_k=float(np.mean([np.interp(h[k]["end_km"] * 1000, height_m, temp) for k in col])))
    ten = o["true_position"]["10"]
    out["blind_centre_off_km"] = float(thir.distance_bearing(ten["lat"], ten["lon"], blind["centre_lat_10_km_top"], blind["centre_lon_10_km_top"])[0])
    fw = load("first/test1_wind")
    out["first_version_best_sigma"] = fw["best"]["sigma"]
    # the pass before: when it would have crossed the latitude of the cloud. The time of one orbit is taken at 65 N, which both files hold.
    north = []
    for name in ("Nimbus7-THIRCLDT_1980m1016t034632_o09991_DR6306.TAP", "Nimbus7-THIRCLDT_1980m1016t053044_o09992_DR6306.TAP"):
        q = thir.read(ROOT / "data" / "raw" / name)
        lat = q.lat[:, q.lat.shape[1] // 2]
        north.append([q.when(i) for i in range(1, len(lat)) if lat[i - 1] < 65.0 <= lat[i]][0])
    out["orbit_minutes"] = (north[1] - north[0]).total_seconds() / 60
    out["pass_before_minutes_after_test"] = (image - SHOT).total_seconds() / 60 - out["orbit_minutes"]
    # NOAA-6
    for p, name in zip(t2["passes"], ("first", "second")):
        out[f"noaa6_{name}"] = dict(before=words(p["minutes_before_test"]), unseen=1 - p["seen"])
    out["noaa6_second"]["hours_before_our_image"] = (p["minutes_before_test"] + (image - SHOT).total_seconds() / 60) / 60
    # what the public record of NOAA-6 shows at the place where the cloud was at 06:34 (within 25 km, both versions). For the original file see orbit_details.json
    spot = [[], []]
    for s in (test2_before.read("19801016", "des"), test2_version7.read("19801016")):
        la, lo = (s["lat"], s["lon"]) if np.ndim(s["lat"]) == 2 else np.meshgrid(s["lat"], s["lon"], indexing="ij")
        near = thir.distance_bearing(top["lat"], top["lon"], la, lo)[0] <= 25
        for k, p in enumerate(t2["passes"]):
            hour = int(p["pass_time"][:2]) + int(p["pass_time"][3:]) / 60
            spot[k] += list(s["t"][near & (np.abs(s["hour"] - hour) < test2_before.SAME_PASS) & np.isfinite(s["t"])])
    out["noaa6_at_the_place_of_the_cloud"] = [dict(pass_time=p["pass_time"], cells_seen=len(q), coldest_k=float(min(q)) if q else None, warmest_k=float(max(q)) if q else None) for p, q in zip(t2["passes"], spot)]
    out["noaa6_greatest_contrast"] = max(p["greatest_contrast"] for p in t2["passes"])
    e = load("extra_evening")
    q = [p for p in e["passes"] if p["seen"] > 0.8][0]
    out["evening"] = dict(time=q["pass_time"], hours_after=q["hours_after_image"], km_from_ground_zero=float(thir.distance_bearing(40.719, 89.651, q["centre_lat"], q["centre_lon"])[0]))
    n, whole, part, unseen = thir_files.counts()
    out["thir_files"] = dict(wanted=n, whole=whole, part=part, known=whole + part, never_opened=unseen)
    # the second estimate for Test 3: are its predicted areas as large as the real one?
    areas = [float(r["area_km2"]) for r in csv.DictReader(open(RES / "extra_avhrr.csv"))
             if r["set"] in ("TIROS-N_asc", "NOAA-07_asc") and float(r["seen"]) >= 0.90 and float(r["clear"]) >= 0.80]
    out["trials_in_clear_scenes"], out["trial_area_km2"] = len(areas), float(np.mean(areas))
    out["view_of_the_trials"] = view_of_the_trials()
    own = [v for k, v in load("extra_avhrr")["sharp"]["by_set"].items() if k.startswith("NOAA-06")]              # October 1980, morning and evening (Addendum 4)
    out["noaa6_by_itself"] = dict(trials=sum(v["trials"] for v in own), hits=sum(v["hits"] for v in own))
    s = o["two_channel"]
    out["spot_of_the_guide_reads_warmer_by_k"] = s["reading_with_the_spot_of_the_guide"] - s["reading"]
    out["real_area_km2"] = next(a["area_km2"] for a in load("real_case")["areas"] if a["share"] == 0.9)
    rows = list(csv.DictReader(open(ROOT / "data" / "derived" / "moisture_samples.csv")))
    here = json.load(open(ROOT / "data" / "derived" / "moisture_cloud.json"))
    share = lambda kind: float(np.mean([float(r["cloud_max"]) <= round(here["cloud_max"], 3) for r in rows if r["kind"] == kind]))          # the list has three decimals
    above = sorted((p for p in here["profile"] if p["km"] > 11), key=lambda p: p["km"])[:2]
    out["moisture"] = dict(highest_of_all=max([here["rh_max"]] + [p["rh_max"] for p in here["path"]]), natural_with_no_more_era5_cloud=share("patch"), clear_with_no_more_era5_cloud=share("clear"),
                           next_levels_above=[dict(km=p["km"], rh_ice=p["rh_ice"]) for p in above])
    deep = [float(r["rh_max"]) for r in rows if r["kind"] == "patch" and float(r["depth_k"]) >= 50]     # looked at after the result was known
    out["moisture"].update(natural_50k_deep=len(deep), natural_50k_deep_and_drier=sum(m < here["rh_max"] for m in deep))
    # which of our hits of Test 3 does the independent count have too?
    ours = {(int(r["orbit"]), r["site"]): float(r["strict"]) for r in csv.DictReader(open(RES / "test3_trials.csv"))
            if r["day"] != placebo.TEST_DAY and float(r["seen"]) >= placebo.SEEN and float(r["clear"]) >= placebo.CLEAR and float(r["strict"]) > 0}
    theirs = {(h["orbit"], h["site"]): h for h in load("recount")["hits"]}
    both = [k for k in ours if k in theirs]
    deepest = max(ours, key=ours.get)
    out["recount"] = dict(our_hits=len(ours), found_there_too=len(both), found_and_counted_there=sum(theirs[k]["counted"] for k in both),
                          deep_in_both=sum(theirs[k]["counted"] and ours[k] >= 60 and theirs[k]["depth_k"] >= 60 for k in both), deepest_here_k=ours[deepest],
                          deepest_there_k=theirs[deepest]["depth_k"] if deepest in theirs else None, ours_from_60k=[[*k, round(v, 1)] for k, v in ours.items() if v >= 60],
                          theirs_from_60k=[[*k, h["depth_k"]] for k, h in theirs.items() if h["depth_k"] >= 60 and h["counted"]])
    v = load("verdict")
    out["if_the_main_assumption_is_worse"] = (v.get("provisional") or v)["one_at_a_time"]["chance that such a cloud still shows after two hours"]["probability"]
    json.dump(out, open(RES / "summary.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
