"""Numbers that the text needs in another form than the tests write them -> results/summary.json. Nothing new is decided here."""
import datetime as dt
import json
import math
import pathlib

import numpy as np

import test1_wind as t1
import thir

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "results"
SHOT = dt.datetime(1980, 10, 16, 4, 30, 29, 670000)
R, H = 6371.0, 955.0                      # km, Earth and orbit
IFOV = 0.007                              # radian, 11.5 um channel (THIR guide, page 28)


def load(name):
    p = RES / f"{name}.json"
    return json.load(open(p)) if p.exists() else None


def words(minutes):
    m = int(round(minutes))
    return f"{m // 60} h {m % 60:02d} min" if m >= 60 else f"{m} min"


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
    top = o["true_position"]["9.5"]
    out["cloud_km"], out["cloud_bearing"], out["cloud_lat"], out["cloud_lon"] = top["km"], top["bearing"], top["lat"], top["lon"]
    out["cloud_speed_m_s"] = top["km"] * 1000 / (image - SHOT).total_seconds()
    out["patch_across_km"] = 2 * math.sqrt(o["patch"]["area_km2"] / math.pi)
    g = o["orbit_9991_gap"]
    out["gap_start"], out["gap_end"] = g["start"][11:16], g["end"][11:16]
    out["gap_covers_minutes_after"] = (dt.datetime.fromisoformat(g["end"]) - SHOT).total_seconds() / 60
    out["jitter_samples"] = max(abs(k) for k in o["jitter"]["pattern"])
    out["scan_lines"] = o["as_filed"]["last_scan"] - o["as_filed"]["first_scan"] + 1
    import csv
    out["balloon_stations"] = len({r["station"] for r in csv.DictReader(open(ROOT / "data" / "derived" / "balloons.csv"))})
    # wind
    h = {q["release_km"]: q for q in w["heights"]}
    for k in (9.5, 11.0):
        out[f"wind_{k:g}"] = dict(km=h[k]["km"], bearing=h[k]["bearing"], sigma=h[k]["sigma"], miss_km=h[k]["miss_km"])
    out["within_2_sigma_from"], out["within_2_sigma_to"] = min(k for k in h if h[k]["sigma"] <= 2 and 8 <= k <= 14), max(k for k in h if h[k]["sigma"] <= 2 and 8 <= k <= 14)
    # debris from different heights ends up along a line; its length and direction between 8 and 12 km
    d, b = thir.distance_bearing(h[8.0]["lat"], h[8.0]["lon"], h[12.0]["lat"], h[12.0]["lon"])
    out["debris_line_8_to_12_km"] = dict(length_km=float(d), bearing=float(b) % 360)
    out["wind_10"] = dict(sigma=h[10.0]["sigma"], miss_km=h[10.0]["miss_km"])
    out["wind_minus_temperature_km"] = w["best"]["release_km"] - w["height_from_temperature"]["km"]
    out["largest_other_fit_km"] = max(math.hypot(q["east_km"], q["north_shift_km"]) for q in o["registration_variants"].values())
    low = w["strip"]["low_wind"][0]
    out["lowest_air_km"] = math.hypot(low["east_km"], low["north_km"])
    out["lowest_air_bearing"] = math.degrees(math.atan2(low["east_km"], low["north_km"])) % 360
    out["strip_kelvin"] = -next(q["kelvin"] for q in o["streak"]["bins"] if q["upwind_from_km"] == 20)
    # the first version of the position, and the independent re-analysis
    first, blind = load("first/observation")["corrected"], load("blind_reanalysis")
    c = o["corrected"]
    out["first_version_off_km"] = float(thir.distance_bearing(first["centre_lat"], first["centre_lon"], c["centre_lat"], c["centre_lon"])[0])
    # its cloud temperature, read in the real air of that day instead of a standard atmosphere
    air = t1.SmallAir("19801016")
    height, temp = air.temperature(float(top["lat"]), float(top["lon"]), 6.57 * 3600)
    cold = int(np.argmin(np.where(height < 16000, temp, 999)))
    out["blind_top_in_air_of_the_day_km"] = float(np.interp(-blind["top_temperature_k"], -temp[:cold + 1], height[:cold + 1]) / 1000)
    # debris higher up: how far from the middle of the cloud the image would show it, and how cold the air is there
    up = [k for k in h if 12 <= k <= 18]
    kelvin = [float(np.interp(h[k]["end_km"] * 1000, height, temp)) for k in up]
    out["debris_12_to_18_km"] = dict(farthest_km=max(h[k]["miss_km"] for k in up), coldest_air_k=min(kelvin), warmest_air_k=max(kelvin),
                                     all_to_the_east=all(h[k]["miss_east"] > 0 for k in up))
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
    out["noaa6_greatest_contrast"] = max(p["greatest_contrast"] for p in t2["passes"])
    e = load("extra_evening")
    q = [p for p in e["passes"] if p["seen"] > 0.8][0]
    out["evening"] = dict(time=q["pass_time"], hours_after=q["hours_after_image"], km_from_ground_zero=float(thir.distance_bearing(40.719, 89.651, q["centre_lat"], q["centre_lon"])[0]))
    # Test 3 needs these files; the two of 16 October are here
    wanted = {line.split("\t")[2] for line in (ROOT / "data" / "manifest" / "thir_files.tsv").read_text().splitlines() if line.count("\t") >= 2 and not line.startswith("#")}
    out["thir_files_wanted"] = len(wanted)
    out["thir_files_beside_ours"] = len(wanted - {p.name for p in (ROOT / "data" / "raw").iterdir()})
    # the second estimate for Test 3: are its predicted areas as large as the real one?
    areas = [float(r["area_km2"]) for r in csv.DictReader(open(RES / "extra_avhrr.csv"))
             if r["set"] in ("TIROS-N_asc", "NOAA-07_asc") and float(r["seen"]) >= 0.90 and float(r["clear"]) >= 0.80]
    out["trials_in_clear_scenes"], out["trial_area_km2"] = len(areas), float(np.mean(areas))
    out["real_area_km2"] = next(a["area_km2"] for a in load("real_case")["areas"] if a["share"] == 0.9)
    v = load("verdict")
    if v.get("provisional"):
        q = v["provisional"]
        out["if_the_main_assumption_is_worse"] = q["one_at_a_time"][q["moves_it_most"]]["probability"]
    json.dump(out, open(RES / "summary.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
