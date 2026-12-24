"""Values that the text quotes from the independent re-analysis: review/blind/results.json -> results/blind_reanalysis.json

    python code/blind.py

A separate Claude session made them with its own programs (review/blind/). Here they are only copied, under names that say what they are.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAMES = dict(coldest_k="top1.tmin", centre_lat_10_km_top="best1c.lat", centre_lon_10_km_top="best1c.lon", top_km="top1.h", top_low_km="top1.h_lo", top_high_km="top1.h_hi",
             top_low_all_atmospheres_km="top1.h_all_lo", top_high_all_atmospheres_km="top1.h_all_hi", patches_found="v2.accepted", clear_land_million_km2="area.searched",
             nearest_other_cloud_km="sur1.nearest", top_temperature_k="top1.T_october", top_temperature_without_vapour_k="top1.T_nowater", vapour_times="top1.water",
             length_km="shape1.long", width_km="shape1.short", bearing_deg="shape1.bearing")


def main():
    theirs = json.load(open(ROOT / "review" / "blind" / "results.json"))
    value = lambda x: float(x.split("°")[0]) if isinstance(x, str) else x
    out = {k: value(theirs[v]["value"]) for k, v in NAMES.items()}
    json.dump(out, open(ROOT / "results" / "blind_reanalysis.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
