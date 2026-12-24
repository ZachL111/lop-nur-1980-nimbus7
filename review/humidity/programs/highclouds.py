"""The measure with only those clouds that also show a dip in the 6.7 um channel (so probably high ones).  Not planned beforehand."""
import sys, json, math; W='indep2/work/'; sys.path.insert(0, W)
import numpy as np
from part1 import ratio
M0=np.load(W+'M_levels.npy'); t=np.load(W+'tops.npz'); Z=np.load(W+'part2b_final.npz'); F=np.where(np.isfinite(Z['F']),Z['F'],1.); J=json.load(open(W+'part2b_final.json')); P=J['poi_ring']; pts=json.load(open(W+'places_true.json')); orb=np.array([p[1] for p in pts])[:484]; hi,th=68.22195527829832,59.504361115216575; mc,out=M0[484:],{}; rng=np.random.default_rng(3)
assert all(p[0]=='cloud' for p in pts[:484]) and all(p[0]=='clear' for p in pts[484:])
for d in (-2.,-3.,-5.):
    s=t['dip']<=d; m=M0[:484][s]; o=orb[s]; u=np.unique(o); bs=[np.percentile(np.concatenate([m[o==x] for x in rng.choice(u,len(u))]),20) for _ in range(500)]; r=ratio(mc,m,np.percentile(m,20)); row=dict(clouds=int(s.sum()),limits={str(q):float(np.percentile(m,q)) for q in (10,15,20,25,30)},limit_error=float(np.std(bs)),dry_ratio=r['dry']['ratio'],humid_ratio=r['humid']['ratio'],share_as_dry=float((m<=th).mean()),share_highest=float((m<=hi).mean()))
    for k,lab,Jx in ((0,'7-11 km only',P['Ju']),(1,'whole column',P['Ja'])):
        c=M0*F[:,k]; lim=float(np.percentile(c[:484][s],20)); pt=float(hi*np.exp(P['a']/Jx)); x=np.log(lim/hi)*Jx; row[lab]=dict(limit=lim,point=pt,chance=float(1-.5*(1+math.erf((P['a']-x)/J['sigma']/math.sqrt(2)))))
    out['dip %g K'%d]=row; print(d,{k:(round(v,2) if isinstance(v,float) else v) for k,v in row.items()})
print('clouds without a dip of 2 K: n %d, median M %.1f ; with: median M %.1f'%((t['dip']>-2).sum(),np.median(M0[:484][t['dip']>-2]),np.median(M0[:484][t['dip']<=-2])))
json.dump(out,open(W+'highclouds.json','w'),indent=1)
