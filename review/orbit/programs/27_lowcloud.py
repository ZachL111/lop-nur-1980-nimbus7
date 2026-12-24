"""Low, warm, bright clouds: 10.8 um hardly helps, so use 0.63 um and 3.7-10.8 um. Properties of real clouds of this pass are used for the artificial ones."""
import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import importlib.util, json
from scipy.spatial import cKDTree
def imp(n,f):
    sp=importlib.util.spec_from_file_location(n,W+f); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
j=imp('inj','17_inject.py'); s=j.s; reg=j.reg; cs=np.cos(s['sza']*P); r1=(s['r1']/cs)[reg]; T4=s['t4'][reg]; T3=s['t3'][reg]; Dq=j.D[reg]; nu3=2660.0
C1,C2=j.C1,j.C2; pl=j.pl; ipl=j.ipl
A300=np.load(W+'A300.npy'); d37=s['t3']-s['t4']; R06=s['r1']/cs; La,Lo=ll(j.x+9,j.y+2); Dc=dist_outline(La,Lo)
# real clouds of the pass within 330 km that are not very cold (tops nearest to a low cloud)
w=(A300<=-10)&(A300>-25)&(d37>=18)&(Dc<330); print('real clouds 10-25 K colder than ground: n %d  r0.6 10/50/90%%: %s  3.7-10.8 10/50/90%%: %s  T3.7 median %.1f'%(w.sum(),np.percentile(R06[w],[10,50,90]).round(0),np.percentile(d37[w],[10,50,90]).round(0),np.median(s['t3'][w])))
w2=(A300<=-30)&(Dc<330); print('real clouds >=30 K colder: r0.6 10/50/90%%: %s 3.7-10.8: %s'%(np.percentile(R06[w2],[10,50,90]).round(0),np.percentile(d37[w2],[10,50,90]).round(0)))
ins=Dq<=0; kn=j.kn
def med(V,R,n): V=np.append(V,np.inf)[R]; V.sort(1); return V[np.arange(len(V)),n//2]
def rel(V): return V[kn]-med(V,j.R1,j.Rnum[0])
real_r=rel(r1); real_d=rel(T3-T4); I=Dq[kn]<=0
print('real area: 0.63 um against the 20-60 km ring: max +%.1f %%, 99%% +%.1f ; 3.7-10.8 against the ring: max +%.1f K, 99%% +%.1f'%(real_r[I].max(),np.percentile(real_r[I],99),real_d[I].max(),np.percentile(real_d[I],99)))
big=real_r[I].max(); bigd=real_d[I].max()
# search for co-located signs of cloud in the real area: brighter than ring by >8 % and 3.7-10.8 up by >6 K and colder than ring by >2 K
q=(real_r>8)&(real_d>6)&I; print('real area samples with +8 %% and +6 K together: %d'%q.sum()); an=np.load(W+'anom.npz')['A'][reg][kn]; print('   of these colder than their surroundings by more than 2 K:',int((q&(an<-2)).sum()),' positions',[('%.2fN %.2fE'%tuple(map(float,ll(j.X[kn][k]+9,j.Y[kn][k]+2))),round(float(an[k]),1),round(float(real_r[k]),1),round(float(real_d[k]),1)) for k in np.where(q&(an<-2))[0]][:12])
rng=np.random.default_rng(5); res=[]
for A in (30,50,100,200,500,1000):
    for eps,rc,Tt,Tc3 in ((1.0,55.,280.,308.),(1.0,45.,280.,305.),(.5,55.,280.,308.)):
        n=150; ok=0; okb=0
        for _ in range(n):
            c=rng.integers(len(cells)); px,py=xy(cells[c,0],cells[c,1]); f=j.cloud(px-9+rng.uniform(-5,5),py-2+rng.uniform(-5,5),A,rng.choice([1,3]),rng.uniform(0,np.pi))*eps
            r=r1*(1-f)+rc*f; t4=np.where(f>0,ipl((1-f)*pl(T4)+f*pl(Tt)),T4); t3=np.where(f>0,ipl((1-f)*pl(T3,nu3)+f*pl(Tc3,nu3),nu3),T3); a=rel(r); b=rel(t3-t4); m=f[kn]>0
            ok+=(a[m]>big).any() if m.any() else 0; okb+=((a[m]>big)|(b[m]>bigd)).any() if m.any() else 0
        res.append((A,eps,rc,ok/n,okb/n)); print('low cloud %5d km2, cover %.1f, reflectance %.0f %%, top 280 K: brighter than anything in the real area at %.0f %% of the places, or 3.7-10.8 higher than anything there: %.0f %%'%(A,eps,rc,100*ok/n,100*okb/n),flush=True)
json.dump(res,open(W+'lowcloud.json','w'))
