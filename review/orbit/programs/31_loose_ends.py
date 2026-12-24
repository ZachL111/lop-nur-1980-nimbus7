import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import importlib.util
def imp(n,f):
    sp=importlib.util.spec_from_file_location(n,W+f); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
an_=imp('an','14_anomaly.py'); s=an_.s; lat,lon=s['lat'],s['lon']; x,y=an_.x,an_.y; T=s['t4']; a0=s['line'][0]
print('minimum anomaly in the area for other definitions of the surroundings')
for r1,r2,st in ((10,30,'median'),(20,60,'median'),(60,150,'median'),(20,60,75),(20,60,90)):
    f=an_.field(9,2,6.3,r1,r2,near=5,stat=st); v=f['A'][f['D']<=0]; print('   ring %d-%d km, %s: min %.1f, second %.1f, samples <= -10 K: %d, <= -15 K: %d'%(r1,r2,st if st=='median' else '%d %% value'%st,np.sort(v)[0],np.sort(v)[1],(v<=-10).sum(),(v<=-15).sum()),flush=True)
sim=np.load(W+'similar.npz')['e4']; v=sim[np.isfinite(sim)]; o=np.argsort(np.where(np.isfinite(sim),sim,9).ravel())[:5]; print('against similar clear ground outside (height, sun, brightness, colour): min %.1f; <= -10 K: %d;'%(v.min(),(v<=-10).sum()),[('line %d col %d'%(a0+k//409,k%409),round(float(sim.ravel()[k]),1)) for k in o])
base=np.load(W+'anom.npz'); A=base['A']; k=np.unravel_index(np.argmin(np.where(base['D']<=0,T,999)),T.shape); print('coldest sample 10.8 um: %.2f K line %d col %d, mean ground height in its footprint %.0f m, anomaly %.1f K, sun term %.3f'%(T[k],a0+k[0],k[1],base['z'][k],A[k],base['c'][k]))
# position step at line 3935
D=dist_outline(*ll(x+9,y+2)); print('position steps between lines (km) minus the mean of neighbours, along the flight direction, lines 3756-4005:')
fx=np.diff(x,axis=0); fy=np.diff(y,axis=0); L=np.hypot(fx,fy)
for l in range(3757,4004):
    i=l-a0; m=np.median(L[i,150:260]); 
    if m<2.3 or m>4.3: j=np.argmin(np.where(np.ones(409,bool),D[i],9)); print('   between line %d and %d (%s): %.2f km instead of 3.3 (nadir columns); columns 350-395: %.2f ; distance of this line to the outline %.0f km'%(l,l+1,ts(s['t'][i]),m,np.median(L[i,350:395]),D[i].min()))
# elongated 500 km2 shapes: total signal caught
j=imp('inj','17_inject.py'); rng=np.random.default_rng(11); px,py=xy(cells[:,0],cells[:,1]); cw=j.cell[j.reg]
for asp in (1,4,8,16):
    tot=[];n25=[];mx=[]
    for _ in range(1200):
        k=rng.integers(len(px)); b=np.sqrt(500/np.pi/asp); aa=b*asp; ang=rng.uniform(0,np.pi); f=j.cloud(px[k]-9+rng.uniform(-5,5),py[k]-2+rng.uniform(-5,5),500,asp,ang); tot.append((f*cw).sum()); n25.append((f>=.25).sum()); mx.append(f.max())
    print('500 km2 %d:1 (%.0f x %.0f km): caught area %.0f-%.0f km2 (min-max), samples at least a quarter filled: min %d, fullest sample at worst %.2f'%(asp,2*aa,2*b,min(tot),max(tot),min(n25),min(mx)))
