"""trials.csv, patches.csv, results.json from the main count and the other choices"""
import sys, json, pickle, csv, os, collections; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, grid as G
res, rows, prow, X = pickle.load(open(tape.WORK + 'cache/main.pkl', 'rb')); A = [a for q in range(5) for a in pickle.load(open(tape.WORK + 'cache/terrain/areas_%d.pkl' % q, 'rb')) if a['trial']]; f1 = lambda v, n=1: '' if v is None else ('%.' + str(n) + 'f') % v
have = {(r['orbit'], r['site']) for r in rows}
for a in A:
    if (a['orbit'], a['site']) not in have: rows.append(dict(orbit=a['orbit'], site=a['site'], time=a['time'], zen=a['zen'], cells=len(a['area']) if a.get('area') is not None else 0, observed=None, clear=None, strict=None, loose=None, count=False, any=False, why='damaged file (calibration)', wind='ok' if all(v == 'ok' for v in a['wind'].values()) else 'filled', n_strict=0, n_loose=0))
rows.sort(key=lambda r: (r['time'], r['site']))
with open(tape.WORK + 'trials.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['orbit', 'site', 'image_time_utc', 'angle_from_vertical_deg', 'area_km2', 'share_observed', 'share_clear', 'deepest_strict_patch_K', 'deepest_loose_patch_K', 'counted', 'counted_any_sky', 'reason_if_not_counted', 'wind_files'])
    for r in rows:
        nowind = r['cells'] == 0; w.writerow([r['orbit'], r['site'], r['time'].strftime('%Y-%m-%d %H:%M:%S'), f1(r['zen']), '' if nowind else r['cells'] * 100, '' if nowind else f1(r['observed'], 3), '' if nowind else f1(r['clear'], 3), f1(r['strict']), f1(r['loose']), 'yes' if r['count'] else 'no', 'yes' if r['any'] else 'no', 'left out by rule (16 October 1980)' if r['orbit'] in (9991, 9992) else r['why'], 'none' if nowind else 'complete' if r['wind'] == 'ok' else 'height field of one hour interpolated'])
prow.sort(key=lambda p: p['time'])
with open(tape.WORK + 'patches.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['isolation', 'time_utc', 'orbit', 'lat', 'lon', 'area_km2', 'depth_K_below_surroundings', 'K_below_usual_clear', 'coldest_temperature_K', 'share_of_ring_clear', 'share_of_ring_observed', 'angle_from_vertical_deg', 'scan_lines', 'ground_height_km', 'orbit_in_count'])
    for p in prow: w.writerow(['strict' if p['strict'] else 'loose', p['time'].strftime('%Y-%m-%d %H:%M:%S'), p['orbit'], f1(p['lat'], 2), f1(p['lon'], 2), int(p['area']), f1(p['depth']), f1(p['dusual']), f1(p['coldest']), f1(p['share'], 3), f1(p['ring_seen'], 3), f1(p['zen']), p['nlines'], f1(float(G.H[p['ry'], p['rx']]), 2), 'no (16 October 1980)' if p['orbit'] in (9991, 9992) else 'yes'])
LOOK = json.load(open(tape.WORK + 'look.json')) if os.path.exists(tape.WORK + 'look.json') else {}
S = {(a['orbit'], a['site']): set(map(tuple, a['area'].tolist())) for a in A if a.get('area') is not None}; hits = []
for r in rows:
    if r['any'] and r['strict'] is not None:
        for p in prow:
            if p['orbit'] == r['orbit'] and p['strict'] and (p['ry'], p['rx']) in S[r['orbit'], r['site']]: hits.append(dict(orbit=r['orbit'], site=r['site'], time=p['time'].strftime('%Y-%m-%d %H:%M:%S'), counted_in_main=r['count'], lat=round(p['lat'], 2), lon=round(p['lon'], 2), area_km2=int(p['area']), depth_K=round(p['depth'], 1), below_usual_K=round(p['dusual'], 1), coldest_K=round(p['coldest'], 1), ring_clear=round(p['share'], 3), angle=round(p['zen'], 1), scan_lines=p['nlines'], scene_clear=round(r['clear'], 3)))
for n, h in enumerate(hits, 1): h['number'] = n; h['look'] = LOOK.get(str(n), '')
alts = {}
for f in ('alts.json', 'a1.json', 'a2.json', 'a3.json', 'a4.json', 'a5.json'):
    p = tape.WORK + 'cache/' + f
    if os.path.exists(p): alts.update(json.load(open(p)))
R = [json.loads(l) for p in range(5) for l in open(tape.WORK + 'cache/reg/part%d.jsonl' % p)]; ok = [r for r in R if r['status'] == 'ok']; c = np.array([r['corr'] for r in ok]); e = np.array([r['err'] for r in ok])
out = dict(main=res, hits=hits, other_choices={k: {q: v[q] for q in ('config', 'main', 'loose', 'anysky', 'patches')} for k, v in alts.items() if k != 'main'}, weak=json.load(open(tape.WORK + 'cache/weak.json')), stability_of_hits=json.load(open(tape.WORK + 'cache/stable.json')), behind_single_sentences=json.load(open(tape.WORK + 'cache/extra.json')),
    calibration=dict(note='counts of a pass divided by the usual clear counts, at count 130 (gain.py)', orbit_9923=0.63, all_other_passes=[0.85, 1.15]), position_against_monthly_map_km=dict(note='16-84 % range of the single passes (regcheck.py)', terrain_fit=dict(east_west=[-1.3, 1.0], north_south=[-0.7, 0.6], largest=2.9), without_terrain_fit=dict(east_west=[-2.2, 1.8], north_south=[-1.6, 1.0], largest=4.9)),
    checks=dict(surroundings_brute_force_largest_difference_K=0.10, random_puffs_inside_area=[0.897, 0.909, 0.908, 0.908, 0.903, 0.912], ring_share_with_true_distances_largest_difference=0.01, largest_displacement_of_a_pass_against_monthly_map_km=2.9),
    strict_patches_by_year=dict(collections.Counter(str(p['time'].year) for p in prow if p['strict'])), strict_patches_in_9992=sum(p['strict'] and p['orbit'] == 9992 for p in prow), rate_by_angle=dict(note='trials, strict hits', a0_30=[561, 7], a30_50=[422, 3], a50_72=[566, 3]),
    files=dict(total=len(R), with_daylight_pass_over_region=len(ok), no_daylight_scans_over_region=[4740, 4961, 5031, 5086, 9991, 15050], left_out_by_rule=[9991, 9992], damaged_calibration=[9923], passes_in_count=len(ok) - 2, passes_with_counted_trials=len(set(r['orbit'] for r in rows if r['count'])), days_with_counted_trials=len(set(r['time'].date() for r in rows if r['count']))),
    trials=dict(rows=len(rows), reasons=dict(collections.Counter(('left out by rule' if r['orbit'] in (9991, 9992) else r['why']) or 'counted' for r in rows)), wind=dict(collections.Counter(r['wind'] for r in rows if r['count'])), median_area_km2=float(np.median([r['cells'] for r in rows if r['count']]) * 100)),
    registration=dict(median_roll_pitch_yaw_deg=np.median(c, 0)[:3].round(3).tolist(), scatter_deg=(1.4826 * np.median(np.abs(c - np.median(c, 0)), 0))[:3].round(3).tolist(), typical_error_deg=np.median(e, 0)[:3].round(3).tolist(), angle_step_correction=-0.0017, pass_to_pass_scatter_km=dict(terrain=[1.1, 0.7], without_terrain_fit=[2.0, 1.3])),
    pass_shift_K={str(k): round(float(v), 1) for k, v in X['shift'].items()})
json.dump(out, open(tape.WORK + 'results.json', 'w'), indent=1, default=float); print(len(rows), 'trial rows', len(prow), 'patch rows', len(hits), 'hit rows', out['files'], out['trials'])
