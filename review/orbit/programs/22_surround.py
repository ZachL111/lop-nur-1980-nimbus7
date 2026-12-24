import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import importlib.util, json
from scipy import ndimage as ni
from scipy.spatial import cKDTree
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sp=importlib.util.spec_from_file_location('cl',W+'21_clouds.py'); cl=importlib.util.module_from_spec(sp); sp.loader.exec_module(cl)
s=cl.s; lat,lon=s['lat'],s['lon']; T=s['t4']; d37=s['t3']-T; r1=s['r1']/np.cos(s['sza']*P); r2=s['r2']/np.cos(s['sza']*P)
x,y=xy(lat,lon); X,Y=x+9,y+2; la,lo=ll(X,Y); D=dist_outline(la,lo); cell=np.abs(np.gradient(x,axis=1)*np.gradient(y,axis=0)-np.gradient(y,axis=1)*np.gradient(x,axis=0))
o,A,lab,_,Th,S0,reg,clear=cl.run()
# anomaly for every sample within 320 km, same definition
XY=np.c_[X[reg],Y[reg]]; V=Th[reg]; idx=np.where(reg); tree=cKDTree(XY); A=np.full(T.shape,np.nan); near=np.where(D[reg]<330)[0]
for c in near:
    for R2 in (100,200):
        i=np.array(tree.query_ball_point(XY[c],R2)); dd=np.hypot(*(XY[i]-XY[c]).T); i=i[(dd>20)&clear[i]]
        if len(i)>=40: break
    A[idx[0][c],idx[1][c]]=V[c]-np.median(V[i])
np.save(W+'A300.npy',A)
z=ground(GZ,la,lo)
# classes. snow/ice on high ground: cold but no raised 3.7 um signal
thick=(A<=-30); cloudy=((A<=-10)&(d37>=18))|(d37>=26); thin=cloudy&~thick; coldground=(A<=-10)&~cloudy&~thick; clr=~(thick|thin|coldground)
m300=(D>0)&(D<=300)
print('classes by ground area share, 0-300 km ring: clear %.3f, cloud less than 30 K cold %.3f, cloud >=30 K cold %.3f, cold ground/snow (>=10 K cold, no 3.7 signal) %.3f'%tuple(cell[m300&q].sum()/cell[m300].sum() for q in (clr,thin,thick,coldground)))
print('inside the area: clear %.4f, other %d samples'%(cell[(D<=0)&clr].sum()/cell[D<=0].sum(),((D<=0)&~clr).sum()))
cxm,cym=np.mean(AX),np.mean(AY); az=np.degrees(np.arctan2(X-cxm,Y-cym))%360
sec=['N','NE','E','SE','S','SW','W','NW']; tab={}
print('sector by ring: clear / cloud <30 K / cloud >=30 K / cold ground (share of area)')
for k,n in enumerate(sec):
    w=((az-k*45+22.5)%360<45); row=[]
    for a,b in ((0,50),(50,100),(100,200),(200,300)):
        q=w&(D>a)&(D<=b); t=cell[q].sum(); row.append([round(float(cell[q&c].sum()/t),3) for c in (clr,thin,thick,coldground)] if t>0 else None)
    tab[n]=row; print('  %-2s'%n,' | '.join('%d-%d: '%ab+' '.join('%.2f'%v for v in r) for ab,r in zip(((0,50),(50,100),(100,200),(200,300)),row)))
cd=cloudy|thick; 
for nme,q in (('any cloud sample',cd),('cloud group >=100 km2',None),('cloud sample >=20 K cold',cd&(A<=-20)),('cloud sample >=30 K cold',thick)):
    if q is None:
        l,n=ni.label(cd,structure=np.ones((3,3))); sz=ni.sum(cell,l,np.arange(1,n+1)); q=np.isin(l,1+np.where(sz>=100)[0])&(l>0)
    q=q&(D>0); j=np.unravel_index(np.argmin(np.where(q,D,1e9)),D.shape); print('nearest %-26s %.0f km from the outline at %.2fN %.2fE, A %.1f T10.8 %.1f d37 %.1f r0.6 %.1f, direction %.0f deg, ground %.0f m'%(nme,D[j],la[j],lo[j],A[j],T[j],d37[j],r1[j],az[j],z[j]))
# all groups >= 30 K cold, any size, within 330 km
l,n=ni.label(thick,structure=np.ones((3,3))); L=[]
for k in range(1,n+1):
    m=l==k; j=np.unravel_index(np.argmin(np.where(m,D,1e9)),D.shape); L.append((D[j],cell[m].sum(),m.sum(),np.average(la[m]),np.average(lo[m]),T[m].min(),A[m].min(),np.median(d37[m]),np.median(r1[m]),az[j],m[:,408].any()))
L.sort(); print('all groups >= 30 K colder within 330 km:')
for g in L: print('   %.0f km (from the area centre toward %.0f deg) %6.0f km2 (%d) centre %.2fN %.2fE coldest %.1f K (%.0f K below) 3.7-10.8 %.0f r0.6 %.0f %s'%(g[0],g[9],g[1],g[2],g[3],g[4],g[5],-g[6],g[7],g[8],'swath edge' if g[10] else ''))
json.dump(dict(sectors=tab,small_groups=[[float(v) for v in g[:10]] for g in L]),open(W+'surround.json','w'),indent=1)
def corners(a):
    a=np.pad(a,1,mode='reflect',reflect_type='odd'); return (a[:-1,:-1]+a[1:,:-1]+a[:-1,1:]+a[1:,1:])/4
XX,YY=corners(X),corners(Y)
fig,ax=plt.subplots(1,3,figsize=(33,12)); C=np.select([thick,thin,coldground],[3,2,1],0).astype(float); C[~(D<330)]=np.nan
from matplotlib.colors import ListedColormap
for a,(t,v,cm,lo_,hi_) in zip(ax,[('10.8 um BT (K), white = cold',T,'gray_r',235,293),('10.8 um anomaly, height corrected, against cloud-free surroundings (K)',A,'RdBu_r',-40,40),('class: 0 clear, 1 cold ground/snow, 2 cloud <30 K colder, 3 cloud >=30 K colder',C,ListedColormap(['#d9c9a0','#7fb3d5','#f39c12','#c0392b']),-.5,3.5)]):
    m=a.pcolormesh(XX[300:701,200:],YY[300:701,200:],v[300:700,200:],cmap=cm,vmin=lo_,vmax=hi_); plt.colorbar(m,ax=a,shrink=.75); a.plot(np.r_[AX,AX[0]],np.r_[AY,AY[0]],color='lime',lw=2); a.set_xlim(-520,460);a.set_ylim(-460,460);a.set_aspect('equal');a.set_title(t,fontsize=14)
    gx,gy=np.meshgrid(np.arange(-520,461,8.),np.arange(-460,461,8.)); dd=dist_outline(*ll(gx,gy)); a.contour(gx,gy,dd,[100,200,300],colors='lime',linewidths=.8,linestyles='--')
    for A_ in range(38,46,2): q=xy(np.full(50,A_),np.linspace(82,97,50)); a.plot(*q,color='gray',lw=.5); a.text(-515,xy(A_,83.5)[1],f'{A_}N',color='k')
    for o_ in range(84,97,2): q=xy(np.linspace(36,46,50),np.full(50,o_)); a.plot(*q,color='gray',lw=.5); a.text(xy(37.3,o_)[0],-455,f'{o_}E',color='k')
plt.tight_layout(); plt.savefig(W+'fig_surroundings.png',dpi=45)
