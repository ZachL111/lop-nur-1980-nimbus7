"""Values that the text quotes from the independent sessions, copied from their own result files.

    python code/blind.py

    review/blind/results.json      the raw file analysed again         -> results/blind_reanalysis.json
    review/humidity/results.json   the humidity worked out again       -> results/humidity_check.json
    review/recount/results.json    the count of Test 3 done again      -> results/recount.json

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


def main():
    blind = theirs("blind")
    value = lambda x: float(x.split("°")[0]) if isinstance(x, str) else x
    save("blind_reanalysis.json", {k: value(blind[v]["value"]) for k, v in NAMES.items()})
    save("humidity_check.json", humidity())
    save("recount.json", recount())


if __name__ == "__main__":
    main()
