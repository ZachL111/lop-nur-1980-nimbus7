"""hits (orbit, site) of the strict clear-scene count under one choice -> cache/hits_<name>.json"""
import sys, json; sys.path.insert(0, 'indep/work/')
import tape, run as RN
name, c = sys.argv[1], json.loads(sys.argv[2]); res, rows, prow, X = RN.run(c, detail=True); json.dump([[r['orbit'], r['site'], r['strict']] for r in rows if r['count'] and r['strict'] is not None], open(tape.WORK + 'cache/hits_%s.json' % name, 'w')); print(name, res['main']['hits'])
