"""Test 5: do the records of the time allow the match? Applies the rule of PREDICTIONS.md to data/records/test5_records.csv.

    python code/test5_records.py        -> results/test5_records.json
"""
import csv
import json
import pathlib

import thir

ROOT = pathlib.Path(__file__).resolve().parent.parent
GZ, SHOT = (40.719, 89.651), 4 * 3600 + 30 * 60 + 29.67       # the values used in this work, from Gupta (1995)
LAYER = (8.0, 12.0)                                           # km


def main():
    rows = list(csv.DictReader(open(ROOT / "data" / "records" / "test5_records.csv")))
    num = lambda r, k: float(r[k]) if r[k] else None
    good = [r for r in rows if r["kind"] in ("press of the time", "official note of the time", "measured")]
    sec = lambda s: sum(float(a) * b for a, b in zip(s.split(":"), (3600, 60, 1)))
    times = {r["source"]: sec(r["time_utc"]) - SHOT for r in good if r["time_utc"]}
    places = {r["source"]: float(thir.distance_bearing(*GZ, num(r, "lat"), num(r, "lon"))[0]) for r in rows if r["lat"]}
    layers = {r["source"]: (num(r, "low_km"), num(r, "high_km")) for r in good if r["low_km"]}
    match = [s for s, (a, b) in layers.items() if a <= LAYER[1] and b >= LAYER[0]]
    sampled = [layers[r["source"]][0] for r in rows if r["kind"] == "measured" and r["low_km"]]
    time_ok = all(abs(v) <= 300 for v in times.values())
    place_ok = any(0 < v <= 50 for v in places.values())       # at least one other published place than the one used here
    ruled_out = bool(sampled) and min(sampled) > LAYER[1]
    judge = lambda time_ok, place_ok: "FAIL" if ruled_out or not time_ok else "PASS" if match and place_ok else "UNCLEAR"
    result = judge(time_ok, place_ok)
    # the memory of an eyewitness, written down 40 years later, is no record of the time. What if it counted?
    memory = {r["source"]: (sec(r["time_utc"]) - SHOT) / 60 for r in rows if r["kind"] == "memoir" and r["time_utc"]}
    isc = places["ISC Bulletin, event 637150"]
    main_layer = layers["UPI, Washington, 18 October 1980"]
    others = [r for r in csv.DictReader(open(ROOT / "data" / "records" / "gupta_air_bursts.csv")) if r["date"] != "1980-10-16"]
    away = [float(thir.distance_bearing(*GZ, float(r["lat"]), float(r["lon"]))[0]) for r in others]
    from_isc = [float(thir.distance_bearing(41.1012, 90.3414, float(r["lat"]), float(r["lon"]))[0]) for r in others]
    searches = sum(int(r["last"]) - int(r["first"]) + 1 for r in csv.DictReader(open(ROOT / "data" / "records" / "searches.csv")))
    out = dict(result=result, key=f"a news story of 18 October puts the main cloud at {main_layer[0]:.1f} to {main_layer[1]:.1f} km; the lowest aircraft sample is from {min(sampled):.1f} km",
               result_if_the_memoir_counted=judge(all(abs(v) <= 5 for v in memory.values()), place_ok), memoir_minutes_from_the_time_used=memory, result_if_only_the_isc_place_counted=judge(time_ok, isc <= 50),
               main_layer_km=main_layer, lowest_sampled_km=min(sampled), seconds_from_the_time_used=times, km_from_the_place_used=places, layers_km=layers, sources_with_debris_between_8_and_12_km=match, records=len(rows), searches=searches,
               other_air_bursts=dict(source="Gupta 1995, Table 2", count=len(others), farthest_from_the_place_used_km=max(away), nearest_to_the_isc_place_km=min(from_isc)))
    json.dump(out, open(ROOT / "results" / "test5_records.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
