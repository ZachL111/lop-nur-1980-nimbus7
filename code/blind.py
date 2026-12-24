"""Values that the text quotes from the independent sessions, copied from their own result files.

    python code/blind.py

    review/blind/results.json      the raw file analysed again         -> results/blind_reanalysis.json
    review/humidity/results.json   the humidity worked out again       -> results/humidity_check.json
    review/recount/results.json    the count of Test 3 done again      -> results/recount.json
    review/orbit/results.json      the NOAA-6 orbit file read again    -> results/orbit_check.json

Separate Claude sessions made them with their own programs (review/). Here they are only copied, under names that say what they are.
"""
import csv
import json
import pathlib
import statistics

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAMES = dict(coldest_k="top1.tmin", centre_lat_10_km_top="best1c.lat", centre_lon_10_km_top="best1c.lon", top_km="top1.h", top_low_km="top1.h_lo", top_high_km="top1.h_hi",
             top_low_all_atmospheres_km="top1.h_all_lo", top_high_all_atmospheres_km="top1.h_all_hi", patches_found="v2.accepted", clear_land_million_km2="area.searched",
             nearest_other_cloud_km="sur1.nearest", top_temperature_k="top1.T_october", top_temperature_without_vapour_k="top1.T_nowater", vapour_times="top1.water",
             length_km="shape1.long", width_km="shape1.short", bearing_deg="shape1.bearing")


def theirs(name):
    return json.load(open(ROOT / "review" / name / "results.json"))


def save(name, out):
    json.dump(out, open(ROOT / "results" / name, "w"), indent=1)
    print(name, json.dumps(out, indent=1))


def humidity():
    r = theirs("humidity")
    base, high = r["part1"]["levels_only"], r["only_clouds_with_67_dip"]["dip -3 K"]
    changes = [q for q in r["part2a"]["rows"] if q["name"] != "base"]
    sat, key = r["part2b"]["main"], "7-11 km only"
    best, low, up, low95, up95 = sat["factor " + key]
    all_clouds, column = sat["corrected"][key + " | all"], sat["corrected"]["whole column | all"]
    return dict(limit=base["limit"], ratio_dry=base["ratios"]["dry"]["ratio"], ratio_moist=base["ratios"]["humid"]["ratio"], at_the_cloud=base["M_there"], highest_on_the_path=r["part2c"]["highest"],
                other_ways=len(changes), other_ways_that_call_the_air_moist=sum(q["cls"] != "dry" for q in changes),
                satellite=dict(colder_than_era5_says_k=-sat["anomaly"], uncertainty_k=sat["sigma"], times_as_moist=best, times_as_moist_low=low, times_as_moist_high=up,
                               times_as_moist_low90=low95, times_as_moist_high90=up95, limit=all_clouds["limit"], highest_on_the_path=all_clouds["point"],
                               times_as_moist_by_its_first_version=r["part2b"]["original_rule_both_edges"]["factor"][key]["factor"], chance_moist=all_clouds["prob_at_or_above"], chance_moist_whole_column=column["prob_at_or_above"]),
                clouds_that_are_surely_high=dict(clouds=high["clouds"], limit=high["limits"]["20"], share_as_dry=high["share_as_dry"], limit_after_the_satellite=high[key]["limit"],
                                                 highest_on_the_path=high[key]["point"], chance_moist=high[key]["chance"], chance_moist_whole_column=high["whole column"]["chance"]),
                natural_clouds_as_dry=r["part2c"]["share_there"], natural_clouds_as_dry_low=r["part2c"]["ci_there"][0], natural_clouds_as_dry_high=r["part2c"]["ci_there"][1])


def recount():
    r = theirs("recount")
    ways = r["other_choices"]
    one = lambda q: dict(trials=q["trials"], hits=q["hits"], rate=q["rate"], upper95=q["upper95"], hits_60K=q["hits60"], deepest=q["deepest"])
    main_count = [w["main"] for w in ways.values()]
    P = list(csv.DictReader(open(ROOT / "review" / "recount" / "patches.csv")))
    strict = [p for p in P if p["isolation"] == "strict"]
    natural = [float(p["depth_K_below_surroundings"]) for p in strict if p["orbit_in_count"] == "yes"]
    ours = [p for p in strict if p["time_utc"][:10] == "1980-10-16"]
    assert len(ours) == 1                              # the only strictly isolated patch of that day is the cloud of this paper
    counted = [float(t["area_km2"]) for t in csv.DictReader(open(ROOT / "review" / "recount" / "trials.csv")) if t["counted"] == "yes"]
    return dict(primary=one(r["main"]["main"]), loose=one(r["main"]["loose"]), any_sky=one(r["main"]["anysky"]), natural_patches=len(natural), deepest_natural_patch_k=max(natural),
                our_cloud=dict(depth_k=float(ours[0]["depth_K_below_surroundings"]), area_km2=float(ours[0]["area_km2"]), ring_clear=float(ours[0]["share_of_ring_clear"])),
                median_area_km2=float(statistics.median(counted)),
                damaged_files=r["files"]["damaged_calibration"], hits=[dict(orbit=h["orbit"], site=h["site"], depth_k=h["depth_K"], counted=h["counted_in_main"]) for h in r["hits"]],
                other_ways=len(ways), other_ways_lowest_rate=min(w["rate"] for w in main_count), other_ways_highest_rate=max(w["rate"] for w in main_count),
                other_ways_highest_upper95=max(w["upper95"] for w in main_count), other_ways_without_a_deep_hit=sum(w["hits60"] == 0 for w in main_count),
                names_of_those_without_a_deep_hit=[k for k, w in ways.items() if w["main"]["hits60"] == 0])


def orbit():
    r = theirs("orbit")
    own, hidden, cold = r["q4_content"]["statistics_K"]["file position"], r["q5_hidden"], r["q6_nearest_cold_groups"]

    def always(solid, top):
        """Smallest artificial cloud with at least this top that was found at every place, also in every larger size that was tried."""
        q = {}
        for a in hidden["artificial_clouds"]:
            if a["emissivity"] == solid and a["top_K"] <= top:
                q.setdefault(a["size_km2"], []).append(a["found_share"])
        good = [size for size in q if all(min(q[other]) == 1.0 for other in q if other >= size)]
        return min(good)
    thin = hidden["thin_wide_clouds"]["1000"]["emiss_certain_likely"]
    away, small = cold["local_surroundings_20_100km"][0], cold["nearest_25K_500km2"]
    return dict(samples=own["n"], coldest_k=own["coldest"], one_percent_k=own["p1"], median_k=own["median"], greatest_contrast_k=-r["q4_content"]["deepest_K"],
                samples_10_k_colder=r["q4_content"]["samples_colder_by"]["10"], ground_really_seen=r["q2_coverage"]["ground_really_seen_share"],
                positions_too_far=dict(west_km=r["q3_position"]["best_shift_km"]["east"], south_km=r["q3_position"]["best_shift_km"]["north"], error_km=r["q3_position"]["error_km"]["east"]),
                coldest_for_all_moves_k=r["q3_position"]["tested_shifts_km"]["coldest_in_outline_K"], nearest_cloud_km=r["q4_content"]["nearest_cloud"]["distance_km"],
                always_found=dict(solid_from_km2=always(1.0, 260), solid_top_k=260, half_transparent_from_km2=always(0.5, 240), half_transparent_top_k=240),
                needed_share_of_a_solid_cloud={f"top_{k}": v[0] for k, v in thin.items()},
                nearest_30_k_colder=dict(km=away["distance_km"], area_km2=away["size_km2"]), nearest_25_k_colder=dict(km=small["distance_km"], area_km2=small["size_km2"]))


def main():
    blind = theirs("blind")
    value = lambda x: float(x.split("°")[0]) if isinstance(x, str) else x
    save("blind_reanalysis.json", {k: value(blind[v]["value"]) for k, v in NAMES.items()})
    save("humidity_check.json", humidity())
    save("recount.json", recount())
    save("orbit_check.json", orbit())


if __name__ == "__main__":
    main()
