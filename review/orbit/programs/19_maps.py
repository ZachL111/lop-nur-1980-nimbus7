import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
s=load(); lat,lon=s['lat'],s['lon']; x,y=xy(lat,lon); x=x+9; y=y+2; an=np.load(W+'anom.npz'); sim=np.load(W+'similar.npz'); c=np.cos(s['sza']*P)
def corners(a):
    a=np.pad(a,1,mode='reflect',reflect_type='odd'); return (a[:-1,:-1]+a[1:,:-1]+a[:-1,1:]+a[1:,1:])/4
X,Y=corners(x),corners(y)
fig,ax=plt.subplots(2,3,figsize=(30,21)); ax=ax.ravel()
g=np.arange(-240,241,2.); GX,GY=np.meshgrid(g,g); z=ground(GZ,*ll(GX,GY))
F=[('height-corrected 10.8 anomaly against ring 20-60 km (K)',an['A'],'RdBu_r',-8,8),('height-corrected 10.8 BT (K), ref 1000 m',an['Th'],'gray_r',276,294),('0.63 refl (%)',s['r1']/c,'gray',12,40),('10.8 minus similar clear ground outside (K)',sim['e4'],'RdBu_r',-8,8),('(3.7-10.8) minus similar clear ground outside (K)',sim['e3'],'PuOr_r',-8,8),('ground height (m)',None,'terrain',500,2800)]
for a,(t,v,cm,lo,hi) in zip(ax,F):
    if v is None: m=a.pcolormesh(GX,GY,z,cmap=cm,vmin=lo,vmax=hi); a.contour(GX,GY,z,[800,1000,1200,1500,2000],colors='k',linewidths=.4)
    else: m=a.pcolormesh(X[400:561,330:],Y[400:561,330:],v[400:560,330:],vmin=lo,vmax=hi,cmap=cm)
    a.plot(np.r_[AX,AX[0]],np.r_[AY,AY[0]],color='lime' if cm!='terrain' else 'red',lw=2); a.set_xlim(-200,200);a.set_ylim(-180,165);a.set_aspect('equal');a.set_title(t,fontsize=15); plt.colorbar(m,ax=a,shrink=.75)
    for A_ in np.arange(40,43): q=xy(np.full(50,A_),np.linspace(87,92,50)); a.plot(*q,color='gray',lw=.5); a.text(-198,xy(A_,87.3)[1],f'{A_}N')
    for o in np.arange(88,92): q=xy(np.linspace(39.7,42.8,50),np.full(50,o)); a.plot(*q,color='gray',lw=.5); a.text(xy(39.75,o)[0],-178,f'{o}E')
plt.tight_layout(); plt.savefig(W+'fig_anomaly.png',dpi=45)
