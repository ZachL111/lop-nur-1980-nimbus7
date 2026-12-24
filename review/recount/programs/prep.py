"""Stage 3a: surroundings and deficit of every pass.  usage: prep.py part nparts tag field"""
import sys, os, time; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, grid as G, patches as P
part, n, tag, fld = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
for o in P.orbits(tag)[part::n]:
    t0 = time.time(); z = np.load(tape.WORK + 'cache/%s/g_%05d.npz' % (tag, o)); T = z[fld]; Tc = T + P.LAPSE * G.H.astype('f4'); S = P.surroundings(Tc); np.savez(tape.WORK + 'cache/%s/d_%s_%05d.npz' % (tag, fld, o), D=(S - Tc).astype('f4'), S=S); print(o, '%.1fs' % (time.time() - t0), flush=True)
