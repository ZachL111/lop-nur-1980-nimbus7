"""The main count, once over all passes, with the choices of choices.md"""
import sys, json, pickle; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, run as RN
res, rows, prow, X = RN.run(detail=True); json.dump(res, open(tape.WORK + 'cache/main.json', 'w'), indent=1, default=float); pickle.dump((res, rows, prow, dict(U=X['U'], shift=X['shift'])), open(tape.WORK + 'cache/main.pkl', 'wb'))
f = lambda d: 'trials %d hits %d rate %.2f %% upper95 %.2f %% (days %.2f, half binomial %.2f) deepest %s hits>=60K %s' % (d['trials'], d['hits'], 100 * d.get('rate', 0), 100 * d.get('upper95', 1), 100 * d.get('upper_days', 1), 100 * d.get('upper_binomial_half', 1), None if d.get('deepest') is None else round(d['deepest'], 1), d.get('hits60'))
print('pass-site pairs seen at <= 72 deg', res['seen']); 
for k in ('main', 'loose', 'anysky', 'anysky_loose'): print('%-13s' % k, f(res[k]))
for y in res['years']:
    for k in res['years'][y]: print(y, '%-8s' % k, f(res['years'][y][k]))
print('patches', res['patches']); import collections; print(collections.Counter(r['why'] for r in rows)); print(X['shift'])
