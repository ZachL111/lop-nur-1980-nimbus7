"""How high are the clouds of places.csv at least?  Coldest 11.5 um sample within 1 scan / 1 sample of the given place, height where ERA5 has that temperature (as if opaque: a lower limit), and the 6.7 um dip."""
import sys, json, csv, datetime as dt; W='indep2/work/'; sys.path.insert(0, W)
import numpy as np
from era import *; from thir import *
from obsmap import KJ
rows=[r for r in csv.DictReader(open('indep2/input/places.csv')) if r['kind']=='cloud']; pts=[p for p in json.load(open(W+'places_true.json')) if p[0]=='cloud']; M0=np.load(W+'M_levels.npy')[:484]; H=[]; dip=[]; TT=[]
for r,p in zip(rows,pts):
    o=orbit(int(r['orbit'])); q=unit(float(r['lat']),float(r['lon'])); s=(dt.datetime.fromisoformat(r['time_utc'])-o['t0']).total_seconds(); ii=np.where(np.abs(o['sec']-s)<15)[0]
    P4=positions(dict(lat=o['lat'][ii],lon=o['lon'][ii]),4); d=np.linalg.norm(P4-q,axis=-1); a,b=np.unravel_index(np.nanargmin(d),d.shape); i=ii[a]; T=np.nanmin(o['T11'][max(i-1,0):i+2,max(b-1,0):b+2]); t=nearest_hour(dt.datetime.fromisoformat(p[2])); tc,zc=column(load('t',t),p[6],p[7]),column(height(t),p[6],p[7])/1e3
    z=np.linspace(0,16,1601); tz=np.interp(z,zc[::-1],tc[::-1]); k=np.where(tz>=T)[0]; H.append(z[k[-1]] if len(k) and k[-1]<1600 else np.nan); j=int(np.argmin(np.abs(KJ-b))); w=o['T67']; here=np.nanmin(w[max(i-2,0):i+3,j]); ring=np.nanmedian(np.r_[w[max(i-22,0):i-9,j],w[i+10:i+23,j]]); dip.append(here-ring); TT.append(T)
H,dip,TT=map(np.array,(H,dip,TT)); th,lim=59.504361115216575,73.76349993898634; out={}
for lab,m in (('as dry as the point',M0<=th),('below the limit',M0<lim),('at or above the limit',M0>=lim)):
    out[lab]=dict(n=int(m.sum()),top_median=float(np.nanmedian(H[m])),top_quart=np.nanpercentile(H[m],(25,75)).tolist(),share_top_at_least_8=float((H[m]>=8).mean()),share_top_below_7=float((H[m]<7).mean()),T11_median=float(np.median(TT[m])),dip67_median=float(np.nanmedian(dip[m])),share_dip_3K=float((dip[m]<-3).mean())); print(lab,{k:(np.round(v,2) if not isinstance(v,int) else v) for k,v in out[lab].items()})
out['dry_and_top_8']=int(((M0<=th)&(H>=8)).sum()); out['top8_all']=int((H>=8).sum()); out['share_of_top8_clouds_as_dry']=float((M0[H>=8]<=th).mean()); out['share_of_top8_clouds_le_highest']=float((M0[H>=8]<=68.22195527829832).mean()); print(out['dry_and_top_8'],'of',out['top8_all'],'clouds with a top of at least 8 km are as dry: %.3f, at or below the highest value: %.3f'%(out['share_of_top8_clouds_as_dry'],out['share_of_top8_clouds_le_highest'])); json.dump(out,open(W+'tops.json','w'),indent=1); np.savez(W+'tops.npz',H=H,dip=dip,T=TT)
