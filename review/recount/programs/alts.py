"""Other choices, one at a time. usage: alts.py name=json ... or no argument for the standard list"""
import sys, json, os; sys.path.insert(0, 'indep/work/')
import tape, run as RN
L = [('main', {}), ('usual clear: 75th percentile', dict(upct=75.)), ('usual clear: 95th percentile', dict(upct=95.)), ('4 neighbours', dict(conn=4)), ('centre = coldest cell', dict(centre='cold')), ('ring: unobserved cells left out', dict(nodata='ignore')), ('height shift h x tan without ground height', dict(area='area_plain')), ('only trials with all wind files', dict(wind='ok')), ('only strict patches set aside', dict(aside='strict')), ('damaged orbit 9923 included', dict(damaged=True)), ('average of samples in a cell', dict(field='mean'))]
FN = sys.argv.pop(1) if len(sys.argv) > 1 and sys.argv[1].endswith('.json') else 'alts.json'
if len(sys.argv) > 1: L = [(a.split('=', 1)[0], json.loads(a.split('=', 1)[1])) for a in sys.argv[1:]]
p = tape.WORK + 'cache/' + FN; out = json.load(open(p)) if os.path.exists(p) else {}
for name, c in L:
    r = RN.run(c); out[name] = r; json.dump(out, open(p, 'w'), indent=1, default=float); g = lambda d: '%4d %3d %.2f%% <%.2f%% deepest %s >=60: %s' % (d['trials'], d['hits'], 100 * d['rate'], 100 * d['upper95'], None if d['deepest'] is None else round(d['deepest'], 1), d['hits60']); print('%-45s strict %s | loose %s | any sky %s | patches %s' % (name, g(r['main']), g(r['loose']), g(r['anysky']), r['patches']), flush=True)
