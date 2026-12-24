import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import importlib.util
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sp=importlib.util.spec_from_file_location('cl',W+'21_clouds.py'); cl=importlib.util.module_from_spec(sp); sp.loader.exec_module(cl)
s=cl.s; lat,lon=s['lat'],s['lon']; T=s['t4']; x,y=xy(lat,lon); X,Y=x+9,y+2
o,A,lab,D,Th,S0,reg,clear=cl.run()
def corners(a):
    a=np.pad(a,1,mode='reflect',reflect_type='odd'); return (a[:-1,:-1]+a[1:,:-1]+a[:-1,1:]+a[1:,1:])/4
XX,YY=corners(X),corners(Y)
fig,ax=plt.subplots(1,2,figsize=(30,15))
for a,(t,v,cm,lo,hi) in zip(ax,[('10.8 um BT, white = cold; red = groups >=30 K colder and >=500 km2',T,'gray_r',220,293),('0.63 um reflectance / cos(sza) (%)',s['r1']/np.maximum(np.cos(s['sza']*P),.1),'gray',3,70)]):
    m=a.pcolormesh(XX[150:901],YY[150:901],v[150:900],cmap=cm,vmin=lo,vmax=hi); plt.colorbar(m,ax=a,shrink=.7); a.plot(np.r_[AX,AX[0]],np.r_[AY,AY[0]],color='lime',lw=2)
    big=np.zeros(T.shape)
    for d in o: 
        k=lab[np.unravel_index(np.argmin(np.hypot(X-0,Y-0)*0+gc(d['coldest_at'][0],d['coldest_at'][1],*ll(X,Y))),T.shape)]; big[lab==k]=1
        cx,cy=xy(*d['centre']); a.annotate('%d km'%d['dist'],(cx,cy),(cx+30,cy+60),color='red',fontsize=14,arrowprops=dict(arrowstyle='-',color='red'))
    a.contour(X[150:900],Y[150:900],big[150:900],[.5],colors='red',linewidths=1.2)
    gx,gy=np.meshgrid(np.arange(-1000,900,20.),np.arange(-900,900,20.)); a.contour(gx,gy,dist_outline(*ll(gx,gy)),[300,600,800],colors='lime',linewidths=.8,linestyles='--')
    for A_ in range(34,52,2): q=xy(np.full(60,A_),np.linspace(76,100,60)); a.plot(*q,color='c',lw=.4)
    for o_ in range(76,101,4): q=xy(np.linspace(33,51,60),np.full(60,o_)); a.plot(*q,color='c',lw=.4)
    a.set_xlim(-1000,800);a.set_ylim(-900,900);a.set_aspect('equal');a.set_title(t,fontsize=15)
plt.tight_layout(); plt.savefig(W+'fig_wide.png',dpi=50)
