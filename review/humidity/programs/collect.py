import json, os, math
W='indep2/work/'; L=lambda f: json.load(open(W+f)) if os.path.exists(W+f) else None
def clean(x):
    if isinstance(x,dict): return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)): return [clean(v) for v in x]
    return None if isinstance(x,float) and not math.isfinite(x) else x
R=dict(part1=L('part1.json'),part1_second_calculation=L('verify1.json'),part2a=L('part2a.json'),part2b=dict(main=L('part2b_final.json'),original_rule_both_edges=L('part2b.json'),stricter_clear_test_0K=L('part2b_final_d0.json'),looser_clear_test_minus10K=L('part2b_final_dm10.json'),first_line_strengths=L('part2b_final_v0.json'),checks=L('checks.json'),extra=L('extra.json')),part2c=L('part2c.json'),cloud_tops=L('tops.json'),only_clouds_with_67_dip=L('highclouds.json'),
 notes=dict(M='percent over ice; levels_only is the main result, with_layer_edges adds values interpolated to 8 and 11 km',anomaly='K, measured minus computed after removing the general error; negative = moister than ERA5',factor='on ERA5 specific humidity: best, 1 sigma low, high, 5-95 % low, high (order as in the programs: 0, +1, -1, +1.645, -1.645 sigma)'))
json.dump(clean(R),open(W+'results.json','w'),indent=1); print('missing parts:',[k for k,v in R['part2b'].items() if v is None], os.path.getsize(W+'results.json'))
