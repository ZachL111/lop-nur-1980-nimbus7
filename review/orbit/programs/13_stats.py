import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import json
s=load(); lat,lon=s['lat'],s['lon']; x,y=xy(lat,lon)
ex=np.gradient(x,axis=1);ey=np.gradient(y,axis=1);fx=np.gradient(x,axis=0);fy=np.gradient(y,axis=0); cell=np.abs(ex*fy-ey*fx)
def D_shift(e,n): return dist_outline(*ll(x+e,y+n))
def q_(v): return dict(n=int(v.size),coldest=float(v.min()),p1=float(np.percentile(v,1)),p5=float(np.percentile(v,5)),median=float(np.median(v)),p95=float(np.percentile(v,95)),warmest=float(v.max()))
res={}
for nme,(e,n) in {'file position':(0,0),'corrected +9E +2N':(9,2)}.items():
    D=D_shift(e,n); i=D<=0; r=q_(s['t4'][i]); res[nme]=r; print(nme,r)
    o=np.argsort(np.where(i,s['t4'],1e9).ravel())[:25]
    for k in o:
        a,b=np.unravel_index(k,lat.shape); la,lo=ll(x[a,b]+e,y[a,b]+n)
        print('   T10.8 %.2f T3.7 %.2f r0.6 %.1f r0.9 %.1f (%% /cos)  line %d col %d  true pos %.2fN %.2fE  ground %.0f m'%(s['t4'][a,b],s['t3'][a,b],s['r1'][a,b]/np.cos(s['sza'][a,b]*P),s['r2'][a,b]/np.cos(s['sza'][a,b]*P),s['line'][a],b,la,lo,ground(GZ,la,lo)))
print('\nany shift: coldest / 1% / median / warmest in the outline for shifts -20..+30 km E, -20..+20 km N')
best=[]
for e in range(-20,31,5):
    row=[]
    for n in range(-20,21,5):
        i=D_shift(e,n)<=0; v=s['t4'][i]; row.append(v.min()); best.append((v.min(),np.percentile(v,1),np.median(v),v.max(),e,n))
    print('  E %+3d:'%e,' '.join('%.1f'%r for r in row))
best=np.array(best); print('coldest over all shifts',best[best[:,0].argmin()],'lowest 1%',best[:,1].min(),'median range',best[:,2].min(),best[:,2].max())
res['coldest_over_shifts']=float(best[:,0].min())
json.dump(res,open(W+'stats.json','w'),indent=1)
D=D_shift(9,2)
print('\nrings around the outline (corrected positions): n, coldest, 1 %, 5 %, median')
for a,b in ((-200,0),(0,25),(25,50),(50,100),(100,150),(150,200),(200,250),(250,300)):
    i=(D>a)&(D<=b); v=s['t4'][i]; print('  %4d..%3d km n=%5d  %.1f %.1f %.1f %.1f   share <270 K %.3f <260 K %.3f <250 K %.3f <240 K %.3f'%(a,b,i.sum(),v.min(),np.percentile(v,1),np.percentile(v,5),np.median(v),(v<270).mean(),(v<260).mean(),(v<250).mean(),(v<240).mean()))
