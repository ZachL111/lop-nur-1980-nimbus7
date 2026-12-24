import sys; sys.path.insert(0,'orbit_check/work')
from common import *
from scipy import ndimage as ni
from scipy.spatial import cKDTree
s=load(); lat,lon=s['lat'],s['lon']; L0=s['line'][0]
lab,n=ni.label(GLK>0.5,structure=np.ones((3,3)))
la2,lo2=np.meshgrid(GLA,GLO,indexing='ij')
pix=(0.04*111.19)**2*np.cos(la2*P)
A=ni.sum(pix,lab,np.arange(1,n+1))
tree=cKDTree(np.c_[lat.ravel(),lon.ravel()*np.cos(43*P)])
print('lakes',n)
for k in np.argsort(-A):
    if A[k]<120: break
    m=lab==k+1; cla,clo=la2[m].mean(),lo2[m].mean()
    dd,ii=tree.query([cla,clo*np.cos(43*P)])
    if dd>0.15: continue
    r,c=np.unravel_index(ii,lat.shape)
    if r<3 or r>996: continue
    ww=s['t4'][max(0,r-6):r+7,max(0,c-4):c+5]; 
    # samples whose file position falls in the lake mask
    near=(gc(cla,clo,lat,lon)<120); inl=np.zeros(lat.shape,bool); inl[near]=ground((lab==k+1).astype(float),lat[near],lon[near])>0.99
    print(f'{cla:6.2f}N {clo:6.2f}E {A[k]:7.0f} km2 z={np.median(GZ[m]):5.0f} line {L0+r} col {c} vza {s["vza"][r,c]:4.1f} dist to outline {float(dist_outline(cla,clo)):6.0f} km n={inl.sum()}', 'in lake: T10.8 %.1f T3.7 %.1f r1 %.1f r2 %.1f'%tuple(np.median(s[q][inl]) if inl.any() else np.nan for q in ('t4','t3','r1','r2')),'| around: T10.8 %.1f T3.7 %.1f r1 %.1f r2 %.1f'%tuple(np.median(s[q][near&~inl]) for q in ('t4','t3','r1','r2')))
