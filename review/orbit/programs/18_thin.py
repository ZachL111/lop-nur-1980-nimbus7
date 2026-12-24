"""Faint, wide clouds: mean height-corrected 10.8 um temperature of a disc against a ring around it."""
import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import json
from scipy.spatial import cKDTree
C1,C2=1.191042e-5,1.4387769
pl=lambda T,nu=912.0: C1*nu**3/(np.exp(C2*nu/T)-1)
ipl=lambda R_,nu=912.0: C2*nu/np.log(C1*nu**3/R_+1)
s=load(); lat,lon=s['lat'],s['lon']; x,y=xy(lat,lon); an=np.load(W+'anom.npz'); D,Zf,G=an['D'],an['z'],float(an['G'])
cell=np.abs(np.gradient(x,axis=1)*np.gradient(y,axis=0)-np.gradient(y,axis=1)*np.gradient(x,axis=0))
reg=np.isfinite(Zf)&(D<150); X,Y,T,H,Cw=x[reg]+9,y[reg]+2,s['t4'][reg],G*(Zf[reg]-1000)/1000,cell[reg]
sim=np.load(W+'similar.npz')
tree=cKDTree(np.c_[X,Y]); px,py=xy(cells[:,0],cells[:,1])
def discs(Th,A):
    r=np.sqrt(A/np.pi); out=[]
    for a,b in zip(px,py):
        i=tree.query_ball_point((a,b),r); o=np.setdiff1d(tree.query_ball_point((a,b),r+50),tree.query_ball_point((a,b),r+8)); out.append(np.average(Th[i],weights=Cw[i])-np.median(Th[o]))
    return np.array(out)
def drop(e,Tt,Tg=285.0): return Tg-ipl((1-e)*pl(Tg)+e*pl(Tt))
res={}
print('emissivity 0.02..0.5 along the line of sight -> 10.8 um drop over 285 K ground')
for Tt in (220,240,260): print('  top %d K:'%Tt,' '.join('%.2f:%.1fK'%(e,drop(e,Tt)) for e in (.02,.05,.1,.15,.2,.3,.5)))
for A in (1000,3000,6500):
    v=discs(T+H,A); lo,hi=v.min(),v.max(); i=np.argmin(v)
    print('discs of %d km2, 575 places: mean minus ring: min %.2f (at %.2fN %.2fE) 5%% %.2f median %.2f max %.2f sd %.2f'%(A,lo,cells[i,0],cells[i,1],np.percentile(v,5),np.median(v),hi,v.std()))
    row={}
    for Tt in (220,240,260):
        es=np.arange(.01,1.0,.01); dr=np.array([drop(e,Tt) for e in es])
        # certain: at every place the disc would be colder than any disc of the real scene ; likely : at 95 % of the places
        c=es[np.argmax(dr>hi-lo)]; l=es[np.argmax(dr>np.percentile(v,95)-lo)]; row[Tt]=(float(c),float(l))
        print('    top %d K: certain from emissivity %.2f, at 95%% of the places from %.2f ; hidden for sure below about %.2f'%(Tt,c,l,es[np.argmax(dr>np.median(v)-np.percentile(v,16))]))
    res[A]=dict(min=float(lo),max=float(hi),median=float(np.median(v)),sd=float(v.std()),emiss_certain_likely=row)
# veil over the whole area: median of the area against other clear regions of similar height
f=np.load(W+'anom.npz'); Th=T+H; Dr=D[reg]; la,lo=ll(X,Y)
ref=np.median(Th[Dr<=0]); print('median height-corrected T10.8 of the area %.2f K'%ref)
for nme,m in {'ring 10-60 km':(Dr>10)&(Dr<60),'ring 60-140 km':(Dr>60)&(Dr<140),'west (lon<87.5)':(Dr>10)&(lo<87.5)&(la<42.0),'southwest desert':(Dr>10)&(la<40.8)&(lo<89.5),'south/southeast':(Dr>10)&(la<40.3)&(lo>89.8),'east':(Dr>10)&(lo>91.6)&(la>40.3)&(la<42.3),'north (Turpan-Hami, <900 m)':(Dr>10)&(la>42.3)&(Zf[reg]<900)}.items():
    m=m&(Th>270); print('   %-28s n %4d median %.2f  -> area minus this %.2f K'%(nme,m.sum(),np.median(Th[m]),ref-np.median(Th[m])))
json.dump(res,open(W+'thin.json','w'),indent=1)
