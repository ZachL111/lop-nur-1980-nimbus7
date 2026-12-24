"""why do the 4-neighbour count and the coldest-cell centre differ from the main count? list of the trials that change"""
import sys, pickle; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, run as RN
res, rows, prow, X = pickle.load(open(tape.WORK + 'cache/main.pkl', 'rb')); base = {(r['orbit'], r['site']): r for r in rows if r['count'] and r['strict'] is not None}
import json
for a in sys.argv[1:]:
    name, c = a, json.loads(a)
    _, rr, pp, _ = RN.run(c, detail=True); new = {(r['orbit'], r['site']): r for r in rr if r['count'] and r['strict'] is not None}; print(name, 'lost', [(k, round(base[k]['strict'], 1)) for k in base if k not in new], 'gained', [(k, round(new[k]['strict'], 1)) for k in new if k not in base])
