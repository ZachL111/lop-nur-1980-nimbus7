"""Scorecard of the five tests, the odds and the verdict, from the files in results/ and nothing else.

    python code/scorecard.py        -> results/verdict.json, results/scorecard.csv

The rules are those of PREDICTIONS.md. As long as Test 3 has no data the odds cannot be worked out by the rules. The verdict is then
UNDETERMINED, and the odds with the look-alike rate of other satellites (Addendum 4) are shown as provisional.
"""
import csv
import itertools
import json
import math
import pathlib

import thir_files
import verdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES, DER = ROOT / "results", ROOT / "data" / "derived"
VISIBLE = dict(central=0.3, least=0.1)
INSIDE = 0.9
T2 = {"PASS": 0.95 / 0.50, "FAIL": 0.01 / 0.50, "UNCLEAR": 1.0, "NO DATA": 1.0}
CLOSE = 0.003 / 0.50
DEEP_IF_TEST = 0.4


def load(name):
    p = RES / name
    return json.load(open(p)) if p.exists() else None


def rate(q):
    """Hit rate for the central case: the measured one, or half a hit if there was none."""
    return q["hits"] / q["trials"] if q["hits"] else 0.5 / (q["trials"] + 1)


def close_match(passes):
    return any(g.get("close_match") for p in passes for g in p["groups"])


def version_7(v):
    """The result with version 7 (Addendum 5) in the form of the first one: area of the corrected position, cold patches of either area."""
    if v is None or not v["versions_agree"]:
        return None
    return dict(result=v["result"], passes=[dict(p["areas"]["corrected"], groups=[g for a in p["areas"].values() for g in a["groups"]]) for p in v["passes"]])


def tests(with_orbit=True):
    """Result of every test: dict number -> dict(result, key, file, ratio parts). with_orbit=False: as if the original NOAA-6 file had not come."""
    wind, moist, daily, orbit = load("test1_wind.json"), load("test1_moisture.json"), load("test2_before.json"), load("test2_orbits.json") if with_orbit else None
    placebo, ozone, records, hirs = load("test3_placebo.json"), load("test4_ozone.json"), load("test5_records.json"), load("test2_hirs.json")
    if orbit and orbit["result"] == "NOT USED":                 # the file does not agree with version 7 (Addendum 6): as if it were not there
        orbit = None
    out = {}
    b = wind["best"]
    key = f"of the heights from 8 to 11 km, {b['release_km']:g} km fits best: its air ends {b['miss_km']:.0f} km ({b['sigma']:.1f} sigma) from the cloud"
    if not wind["wind_fits"]:
        out[1] = dict(result="FAIL", key=key, file="results/test1_wind.json")
    elif moist is None:
        out[1] = dict(result="UNCLEAR", key=key + "; no data yet on the moisture", file="results/test1_wind.json", waiting=True)
    else:
        out[1] = dict(result="PASS" if moist["result"] == "dry" else "UNCLEAR", key=f"{key}; at most {max([moist['rh_max_at_cloud']] + moist['along_path']):.0f} % humidity over ice, limit {moist['threshold']:.0f} %",
                      file="results/test1_wind.json, results/test1_moisture.json")
    seven = version_7(load("test2_version7.json"))
    t = orbit or seven or daily
    if t is None:
        out[2] = dict(result="NO DATA", key="", file="", waiting=True)
    else:
        last = max(t["passes"], key=lambda p: p["pass_time"]) if t["passes"] else None
        r = t["result"]
        key = "no image" if last is None else f"{100 * last['visible']:.0f} % of the search area seen at {last['pass_time']} UTC, {sum(len(p['groups']) for p in t['passes'])} cold patches"
        written = None
        file = "results/test2_orbits.json" if orbit else "results/test2_version7.json" if seven else "results/test2_before.json"
        if hirs and last["visible"] < 0.80:   # AVHRR shows too little, even in its original file (Addendum 7): the worse of the two instruments counts (Addendum 3), HIRS with the corrected limit
            h = hirs["result_corrected"]
            r = "FAIL" if "FAIL" in (r, h) else "PASS" if "PASS" in (r, h) else r
            file += ", results/test2_hirs.json"
            if hirs["result_as_written"] != h:
                key += "; a second instrument could not decide"
                written = hirs["result_as_written"]
        out[2] = dict(result=r, key=key, file=file, **(dict(as_first_written=written) if written else {}))
    if placebo is None:
        n, _, _, unseen = thir_files.counts()
        out[3] = dict(result="NO DATA", key=f"needs {n} image files that NASA gives out after a free login; {unseen} of them have never been opened", file="data/manifest/thir_files.tsv", waiting=True)
    else:
        p = placebo["primary"]
        deep = f"; {p['hits_60K']} of the hits are 60 K deep or more, and the rule allows none" if p["hits_60K"] else ""
        out[3] = dict(result=placebo["result"], key=f"{p['hits']} hits in {p['trials']} trials, {100 * p['rate']:.1f} % (95 % limit {100 * p['upper95']:.1f} %){deep}", file="results/test3_placebo.json")
    z = ozone["cloud_8_12_km"]
    out[4] = dict(result=ozone["result"], key=f"{z['difference_17']:+.1f} DU against a noise of {z['noise']:.1f} DU ({z['sigma_17']:.1f} sigma)", file="results/test4_ozone.json")
    out[5] = dict(result="NO DATA", key="", file="", waiting=True) if records is None else dict(result=records["result"], key=records["key"], file="results/test5_records.json")
    gap = hirs is not None and t is not None and last["visible"] < 0.80          # does HIRS have a say?
    return out, dict(wind=wind, moist=moist, before=t, orbit=orbit is not None, placebo=placebo, ozone=ozone, hirs=hirs if gap else None,
                     capped=gap and hirs["result_corrected"] == "PASS", other=load("extra_avhrr.json"))


def ratios(res, d, moist=None):
    """The factors after the starting odds, by name."""
    f = {}
    if res[2]["result"] != "FAIL" and not any(p["groups"] for p in d["before"]["passes"]):          # any cold patch before the test, also a weak one
        m = d["moist"]["ratio"] if d["moist"] else moist
        if m is not None:
            f["moisture of the air (Test 1)"] = m
    f["strip upwind of ground zero (Test 1)"] = d["wind"]["strip"]["ratio"]
    r2 = T2.get(res[2]["result"], 1.0)
    f["image before the test (Test 2)"] = CLOSE if res[2]["result"] == "FAIL" and close_match(d["before"]["passes"]) else r2
    if res[4]["result"] != "NEUTRAL":
        f["ozone (Test 4)"] = d["ozone"]["ratio"]
    return f


def both(f, central_rate, upper_rate):
    c = verdict.step(VISIBLE["central"], INSIDE, central_rate, list(f.items()))
    w = verdict.step(VISIBLE["least"], INSIDE, upper_rate, [(k, verdict.careful(v)) for k, v in f.items()])
    return c, w


def seen_less(f, hit):
    """The central probability with the least favourable chance that such a cloud still shows after two hours, nothing else changed (Addendum 7)."""
    return verdict.step(VISIBLE["least"], INSIDE, hit["central"], list(f.items()))[0]


def with_seen_less(p):
    """The same for a probability that is worked out already: the start odds of 0.3 are exchanged for those of 0.1."""
    start = lambda x: x / (1 - x)
    o = p / (1 - p) * start(VISIBLE["least"]) / start(VISIBLE["central"])
    return o / (1 + o)


def one_at_a_time(f, hit):
    """Which input moves the central figure most when it alone takes its least favourable value?"""
    co = verdict.step(VISIBLE["central"], INSIDE, hit["central"], list(f.items()))[1]
    moves = {"chance that such a cloud still shows after two hours": verdict.step(VISIBLE["least"], INSIDE, hit["central"], list(f.items())),
             "how often nature makes such a patch (Test 3)": verdict.step(VISIBLE["central"], INSIDE, hit["least"], list(f.items()))}
    for k, r in f.items():
        moves[k] = verdict.step(VISIBLE["central"], INSIDE, hit["central"], [(q, verdict.careful(x) if q == k else x) for q, x in f.items()])
    return dict(one_at_a_time={k: dict(probability=a, odds_divided_by=co / b) for k, (a, b) in moves.items()}, moves_it_most=max(moves, key=lambda k: co / moves[k][1]))


def place_at_the_height_of_its_temperature(wind, cloud, area_km2):
    """How much better or worse does the test explain the exact place of the cloud than nature does, if the top is where its
    temperature says? Heights are even from 5 to 18 km, as in Test 3. Each counts by how often a cloud with the temperature of the air
    at that height gave the same reading as the real one (artificial clouds, cloud_temperature.py). Nature is taken to be even over
    the predicted area. 1 would leave the odds as they are."""
    column, trial = wind["height_from_temperature"]["column"], cloud["artificial"]

    def between(x, xs, ys):
        k = min(max(sum(v <= x for v in xs) - 1, 0), len(xs) - 2)
        return ys[k] + (ys[k + 1] - ys[k]) * (x - xs[k]) / (xs[k + 1] - xs[k])

    total = place = 0.0
    for n in range(261):
        h = 5.0 + 0.05 * n
        kelvin = between(h, [q[0] for q in column], [q[1] for q in column])
        if kelvin > cloud["coldest_sample"] + 1:        # the top cannot be warmer than the coldest sample
            continue
        kelvin = min(max(kelvin, trial["true"][0]), trial["true"][-1])
        middle, low, high = (between(kelvin, trial["true"], trial[k]) for k in ("median", "low", "high"))
        sd = high - middle if cloud["reading"] > middle else middle - low
        weight = math.exp(-((cloud["reading"] - middle) / sd) ** 2 / 2) / (high - low)
        ends = [q["end_km"] for q in wind["heights"]]
        e, m = (between(h, ends, [q[k] for q in wind["heights"]]) / s for k, s in zip(("miss_east", "miss_north"), wind["sigma_km"]))
        total, place = total + weight, place + weight * math.exp(-(e * e + m * m) / 2)
    return place / total / (2 * math.pi * wind["sigma_km"][0] * wind["sigma_km"][1]) * area_km2 / INSIDE


def side_views(f, hit, loose, depths, wind, density=None, blurred=None):
    """Reported next to the verdict, but not able to change it (PREDICTIONS.md). depths: K below the surroundings, isolated natural patches.
    density: natural patches per area in the passes of Nimbus 7 itself, against the satellites that stand in for it (other_days.py).
    blurred: hit rate of the stand-in after its images were blurred to the sharpness of Nimbus 7."""
    (_, co), (_, wo) = both(f, hit["central"], hit["least"])
    out = dict(loose_isolation=dict(central=both(f, rate(loose), loose["upper95"])[0][0], least=both(f, rate(loose), loose["upper95"])[1][0]))
    k = sum(x >= 60 for x in depths)
    ratio = DEEP_IF_TEST / ((k + 1) / (len(depths) + 1))
    out["depth_counted"] = dict(natural_patches=len(depths), as_deep_as_60K=k, ratio=ratio, central=co * ratio / (1 + co * ratio), least=(lambda o: o / (1 + o))(wo * verdict.careful(ratio)))
    out["four_tests_looked_at"] = dict(central=co / 4 / (1 + co / 4), least=wo / 4 / (1 + wo / 4))
    area = next(a["area_km2"] for a in json.load(open(RES / "real_case.json"))["areas"] if a["share"] == INSIDE)
    seen = json.load(open(RES / "observation.json"))
    q = place_at_the_height_of_its_temperature(wind, {**seen["two_channel"], "coldest_sample": seen["as_filed"]["t_min"]}, area)
    (c, _), (w, _) = both({**f, "place at the height of the temperature": q}, hit["central"], hit["least"])
    out["place_at_the_height_of_its_temperature"] = dict(ratio=q, central=c, least=w)
    no_strip = {a: b for a, b in f.items() if "strip" not in a}
    out["strip_left_out"] = dict(central=both(no_strip, hit["central"], hit["least"])[0][0])
    if density:
        k = density["nimbus_7"]["strict_per_million_km2"] / density["second_estimate"]["strict_per_million_km2"]
        (c, _), (w, _) = both(f, k * hit["central"], k * hit["least"])
        out["rate_scaled_to_nimbus_7"] = dict(times=k, rate=k * hit["central"], central=c, least=w)
        k = density["nimbus_7"]["strict_per_million_km2"] / density["second_estimate_blurred"]["strict_per_million_km2"]      # the same at equal sharpness
        (c, _), (w, _) = both(f, k * rate(blurred), k * blurred["upper95"])
        out["rate_scaled_at_equal_sharpness"] = dict(times=k, rate=k * rate(blurred), upper95=k * blurred["upper95"], central=c, least=w)
    return out


def lowest_and_highest(v):
    a, b = min(v, key=v.get), max(v, key=v.get)
    return dict(low=v[a], low_is=a, high=v[b], high_is=b, choices=len(v))


def range_of(p):
    """Lowest and highest probability if one of the choices that can be defended is changed: the moisture of the air, one input of the odds,
    or one of the views beside them. Once from the central value and once from the least favourable one."""
    out = {}
    for k in ("central", "least"):
        v = {"nothing changed": p[k], **{f"air {r['air']}": r[k] for r in p["rows"] if r["air"] != "not counted"}}
        v.update({a: q[k] for a, q in p["reported_only"].items() if k in q})
        if k == "central":
            v.update({f"{a}, at its least favourable": q["probability"] for a, q in p["one_at_a_time"].items()})
        out[k] = lowest_and_highest(v)
    return out


def two_choices_at_once(p):
    """The same if two of the choices hold together. Each of them multiplies the odds. Two choices about the same input are never combined."""
    def odds(x):
        return x / (1 - x)
    views = {f"air {r['air']}": ("air", r) for r in p["rows"] if r["air"] != "not counted"}
    views.update({k: ("rate" if "rate" in k or "isolation" in k else "air" if "moist" in k else k, q) for k, q in p["reported_only"].items()})
    views["chance to be seen 0.1"] = ("seen", dict(central=p["one_at_a_time"]["chance that such a cloud still shows after two hours"]["probability"]))   # the other column has it anyway
    out = {}
    for k in ("central", "least"):
        v = {}
        for (a, (i, q)), (b, (j, r)) in itertools.combinations(views.items(), 2):
            if i != j and k in q and k in r:
                o = odds(q[k]) * odds(r[k]) / odds(p[k])
                v[f"{a} and {b}"] = o / (1 + o)
        out[k] = lowest_and_highest(v)
        if k == "central":
            low = sorted((n for n, x in v.items() if x < 0.9), key=v.get)
            out["pairs_below_90_percent"] = dict(count=len(low), of=len(v), names=low)
    return out


def work_out(res, d):
    out = dict(tests={str(k): v for k, v in res.items()}, visible=VISIBLE, inside=INSIDE)
    waiting = [k for k, v in res.items() if v.get("waiting")]
    if waiting:
        out["verdict"] = "UNDETERMINED"
        out["waiting_for_tests"] = waiting
        # what the missing data could still do: the central probability for a range of hit rates
        table = []
        for dry in (True, False):
            for t2 in ("PASS", "UNCLEAR"):
                f = ratios({**res, 2: {**res[2], "result": t2}}, d, moist=0.70 / 0.15 if dry else 0.30 / 0.85)
                row = dict(air="dry" if dry else "moist", image_before=t2)
                for h in (0.001, 0.003, 0.01, 0.03, 0.10):
                    row[f"hit_rate_{h}"] = both(f, h, h)[0][0]
                # highest hit rate that still gives 90 % and 99 %
                base = both(f, 1.0, 1.0)[0][1]
                row["hit_rate_for_90"], row["hit_rate_for_99"] = base / 9, base / 99
                table.append(row)
        out["what_if"] = table
        if d["other"]:                              # Addendum 4: the look-alike rate of another instrument, as long as Test 3 has no data
            q = d["other"]["sharp"]["afternoon"]
            if not json.load(open(RES / "real_case.json"))["hit"]:
                raise SystemExit("the real cloud is not a hit by the rules of Test 3: PREDICTIONS.md asks for the 99 % area here")
            rows = []
            for name, moist in (("dry", 0.70 / 0.15), ("moist", 0.30 / 0.85), ("not counted", 1.0)):
                (c, co), (w, wo) = both(ratios(res, d, moist), rate(q), q["upper95"])
                rows.append(dict(air=name, central=c, least=w, central_odds=co, least_odds=wo))
            hit, f = dict(central=rate(q), least=q["upper95"]), ratios(res, d)
            depths = [float(x["depth_k"]) for x in csv.DictReader(open(DER / "avhrr_patches.csv")) if x["isolated"] == "True" and x["blurred"] == "0" and x["set"] in ("TIROS-N_asc", "NOAA-07_asc")]
            out["provisional"] = dict(hit_rate=hit, factors=f, central=rows[2]["central"], least=rows[2]["least"], rows=rows, **one_at_a_time(f, hit),
                                      reported_only=side_views(f, hit, d["other"]["sharp"]["afternoon_loose"], depths, d["wind"], load("other_days.json")["density"], d["other"]["blurred"]["afternoon"]))
            out["provisional"]["range"], out["provisional"]["two_at_once"] = range_of(out["provisional"]), two_choices_at_once(out["provisional"])
            if d["hirs"] and d["hirs"]["result_as_written"] == "FAIL":
                alt = {**res, 2: {**res[2], "result": "FAIL"}}
                (c, _), (w, _) = both(ratios(alt, d), rate(q), q["upper95"])
                out["provisional"]["hirs_rule_as_written"] = dict(central=c, least=w)
    else:
        p = d["placebo"]["primary"]
        f = ratios(res, d)
        real = d["placebo"]["real"][0]
        if not real["strict"] > 0:
            raise SystemExit("the cloud is outside its own 90 % area: PREDICTIONS.md asks for the 99 % area here")
        hit = dict(central=rate(p), least=p["upper95"])
        (c, co), (w, wo) = both(f, hit["central"], hit["least"])
        out.update(hit_rate=hit, factors=f, factors_least={k: verdict.careful(v) for k, v in f.items()}, central=c, central_odds=co, least=w, least_odds=wo)
        marks = {k: v["result"] for k, v in res.items()}
        v = verdict.scale(c, w, marks)
        if v == "CONFIRMED" and (res[2]["result"] == "NO DATA" or d["capped"]):
            v = "SUPPORTED"
        out["verdict"] = v
        if d["hirs"] and d["hirs"]["result_as_written"] != d["hirs"]["result_corrected"]:
            # the HIRS rule exactly as written in Addendum 3
            alt = {**res, 2: {**res[2], "result": d["hirs"]["result_as_written"]}}
            g = ratios(alt, d)
            (c2, _), (w2, _) = both(g, hit["central"], hit["least"])
            v2 = verdict.scale(c2, w2, {k: x["result"] for k, x in alt.items()})
            out["hirs_rule_as_written"] = dict(test_2=alt[2]["result"], central=c2, least=w2, central_if_seen_less=seen_less(g, hit), verdict=v2)
            out["verdict_with_the_corrected_rule_alone"], out["verdict"] = v, verdict.under_both(v, v2)
        exact = load("plain_areas.json")
        if exact:                                   # Test 3 counted word by word (code/plain_areas.py). For information, the verdict does not use it
            q = exact["test3_word_by_word"]["primary"]
            (c5, _), (w5, _) = both(f, rate(q), q["upper95"])
            out["test_3_word_by_word"] = dict(central=c5, least=w5)
        if not d["orbit"]:                          # what the original NOAA-6 file can still do. If it shows enough, HIRS has no say any more
            out["if_the_noaa6_file_shows"] = {}
            for name, r2, change in (("no_cold_cloud", "PASS", {}), ("a_weaker_cloud", "UNCLEAR", {"moisture of the air (Test 1)": 1.0}), ("a_similar_cloud", "FAIL", {}),
                                     ("a_cloud_that_closely_matches", "FAIL", {"image before the test (Test 2)": CLOSE})):
                alt = {**res, 2: {**res[2], "result": r2}}
                g = {**ratios(alt, d), **change}
                (c3, _), (w3, _) = both(g, hit["central"], hit["least"])
                out["if_the_noaa6_file_shows"][name] = dict(test_2=r2, central=c3, least=w3, central_if_seen_less=seen_less(g, hit), verdict=verdict.scale(c3, w3, {k: x["result"] for k, x in alt.items()}))
        out.update(one_at_a_time(f, hit))
        depths = [float(x["depth_k"]) for x in csv.DictReader(open(DER / "patches.csv")) if x["isolated"] == "True" and x["start"][:10] != "1980-10-16"]
        out["reported_only"] = side_views(f, hit, d["placebo"]["loose"], depths, d["wind"])
        air, rule = "moisture of the air (Test 1)", load("test1_moisture_rule.json")          # for readers who do not trust ERA5's humidity
        views = {"moisture_left_out": {k: r for k, r in f.items() if k != air}, "air_moist_after_all": {**f, air: rule["moist"]["ratio"]}}
        before = "image before the test (Test 2)"
        if f[before] > 1:                           # for readers who do not trust our guess that nature passes Test 2 in one case of two
            views["image_before_left_out"] = {k: r for k, r in f.items() if k != before}
        for name, g in views.items():
            (c4, _), (w4, _) = both(g, hit["central"], hit["least"])
            out["reported_only"][name] = dict(central=c4, least=w4)
        for q in out["reported_only"].values():     # the promise of Addendum 7: next to every central value the one with a chance of 0.1
            q["central_if_seen_less"] = with_seen_less(q["central"])
        out["range"], out["two_at_once"] = (g({**out, "rows": []}) for g in (range_of, two_choices_at_once))      # reported wherever the central value is given (Addendum 7)
        out["central_if_seen_less"] = seen_less(f, hit)
        assert abs(out["central_if_seen_less"] - with_seen_less(c)) < 1e-9
        out["times_as_many_look_alikes_for_90_percent"] = co / 9          # how much more often nature would have to make such a cloud on that day
    return out


def main():
    res, d = tests()
    out = work_out(res, d)
    if d["orbit"]:                                  # what we had to say before the original file came, with what it could have shown
        old = work_out(*tests(with_orbit=False))
        keep = ("central", "least", "central_if_seen_less", "verdict", "hirs_rule_as_written", "verdict_with_the_corrected_rule_alone", "if_the_noaa6_file_shows")
        out["before_the_orbit_file"] = dict(test_2=old["tests"]["2"], **{k: old[k] for k in keep if k in old})
    json.dump(out, open(RES / "verdict.json", "w"), indent=1)
    names = {1: "Air: wind and moisture", 2: "Image before the test (NOAA-6)", 3: "How often nature fools us", 4: "Ozone downwind", 5: "Records of the time"}
    with open(RES / "scorecard.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["test", "name", "result", "result with the rule exactly as first written, if it differs", "key number", "file"])
        for k in range(1, 6):
            w.writerow([k, names[k], res[k]["result"], res[k].get("as_first_written", ""), res[k]["key"], res[k]["file"]])
    print(open(RES / "scorecard.csv").read())
    print(json.dumps({k: v for k, v in out.items() if k != "tests"}, indent=1))


if __name__ == "__main__":
    main()
