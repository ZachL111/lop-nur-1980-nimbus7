import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import importlib.util
from scipy.interpolate import LinearNDInterpolator
s=load(); lat,lon=s['lat'],s['lon']; x,y=xy(lat,lon); cs=np.cos(s['sza']*P); R=s['r1']/cs; T=s['t4']; d37=s['t3']-T; a0=s['line'][0]
la,lo=ll(x+9,y+2); D=dist_outline(la,lo); A3=np.load(W+'A300.npy'); z=ground(GZ,la,lo)
H=np.array([0.5,1,2,3,4,5,6,8,10.])
def line(i,c):
    vz,sz,va,sa=s['vza'][i,c]*P,s['sza'][i,c]*P,s['vaa'][i,c]*P,s['saa'][i,c]*P; dx=H*(-np.tan(sz)*np.sin(sa)+np.tan(vz)*np.sin(va)); dy=H*(-np.tan(sz)*np.cos(sa)+np.tan(vz)*np.cos(va)); r=np.hypot(x-x[i,c],y-y[i,c])
    w=r<70; f=LinearNDInterpolator(np.c_[x[w],y[w]],R[w]); clear=(r>12)&(r<60)&(A3>-6)&(d37<24)      # clear ground only
    return f(x[i,c]+dx,y[i,c]+dy)-np.median(R[clear]), clear.sum()
print('brightness along the shadow line minus the median of CLEAR ground 12-60 km away (reflectance points)'); print('height above ground km:',H)
print('real clouds over low ground north-east of the area:'); w=np.where((A3<-18)&(D<230)&(lat>42)&(R>38)&(z<1500)); Z=[]
for i,c in zip(*w):
    v,n=line(i,c); Z.append(v)
Z=np.array(Z); print('   n',len(Z),'median',np.round(np.median(Z,0),1)); print('   darkest value on the line: median %.1f, share darker than -4: %.2f'%(np.median(Z.min(1)),(Z.min(1)<-4).mean()))
print('weak cold spots of the area:'); 
for l,c in ((3892,373),(3889,372),(3890,372),(3893,370),(3866,372),(3865,369),(3865,370),(3865,371),(3865,373),(3866,373),(3877,386),(3863,363)): v,n=line(l-a0,c); print('   line %d col %d:'%(l,c),np.round(v,1),' darkest %.1f'%v.min())
rng=np.random.default_rng(2); I=np.argwhere(D<=0); q=np.array([line(i,c)[0] for i,c in I[rng.choice(len(I),150,replace=False)]]); print('150 random samples of the area: darkest value on the line: median %.1f, 10 %% value %.1f, share darker than -4: %.2f'%(np.median(q.min(1)),np.percentile(q.min(1),10),(q.min(1)<-4).mean()))
# lakes with and without the displacement by ground height: does one pointing model fit?
src=open(W+'10_parallax_lakes.py').read().split("L=[(41.94")[0].split("print('Is the parallax")[0]+"\nlab=None\n"
code=open(W+'10_parallax_lakes.py').read(); body=code[code.index("lab=q.lk.lab"):code.index("L=[(41.94")]; head=code[:code.index("wins=")]
ns={}; exec(compile(head,'h','exec'),ns); exec(compile(body.replace("par=zz/1000*np.tan","par=FAC*zz/1000*np.tan"),'b','exec'),ns)
L=np.load(W+'lakes_all.npy',allow_pickle=True); seen=set(); use=[]
for r in L:
    k=(round(r['la'],2),round(r['lo'],2))
    if k in seen or r['R']<.45 or r['R']-r['R0']<.02 or r['A']>15000: continue
    seen.add(k); use.append((r['la'],r['lo'],r['z'],r['col'],r['A']))
STEP=5*110.8/2047*P; Hs=819.3
def K(col): th=(np.asarray(col,float)-204)*STEP; t=np.abs(th)+1e-9; zz=np.arcsin((6371+Hs)/6371*np.sin(t)); return 6371*np.sin(zz-t)/np.sin(t)/np.cos(zz)
for F in (0.,1.):
    ns['FAC']=F; rows=[]
    for la_,lo_,zz,col,A_ in use:
        r=ns['lake'](la_,lo_,win=45 if A_<700 else (60 if A_<2500 else 110)); rows.append((col,r['asc'],zz))
    rows=np.array(rows); k=K(rows[:,0]); w=np.ones(len(k))
    for _ in range(20): c=(w*k*rows[:,1]).sum()/(w*k*k).sum(); e=rows[:,1]-c*k; sg=1.48*np.median(abs(e)); w=np.minimum(1,1.5*sg/np.maximum(abs(e),1e-6))
    right=rows[:,0]>335; hi=right&(rows[:,2]>2500); lw=right&(rows[:,2]<2000); print('height displacement %s: roll %.2f mrad, scatter along the scan %.1f km; right side: high lakes (n %d) mean residual %+.1f km, low lakes (n %d) %+.1f km'%('on ' if F else 'off',c*1e3,e.std(),hi.sum(),e[hi].mean(),lw.sum(),e[lw].mean()),flush=True)
