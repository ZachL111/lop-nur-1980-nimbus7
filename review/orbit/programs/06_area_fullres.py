import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
s=load(); lat,lon=s['lat'],s['lon']; x,y=xy(lat,lon)
def corners(a):
    a=np.pad(a,1,mode='reflect',reflect_type='odd'); return (a[:-1,:-1]+a[1:,:-1]+a[:-1,1:]+a[1:,1:])/4
X,Y=corners(x),corners(y)
c=np.cos(s['sza']*P)
def one(v,vmin,vmax,cmap,title,fn,lim=(-230,230,-200,190),lab='',contour=True):
    fig,ax=plt.subplots(figsize=(15,12))
    m=ax.pcolormesh(X[400:560,300:],Y[400:560,300:],v[400:559,300:],vmin=vmin,vmax=vmax,cmap=cmap,shading='flat')
    ax.plot(np.r_[AX,AX[0]],np.r_[AY,AY[0]],'-',color='lime',lw=2)
    if contour:
        gx,gy=np.meshgrid(np.arange(-240,241,2.),np.arange(-220,221,2.)); g=ll(gx,gy); z=ground(GZ,*g)
        cs=ax.contour(gx,gy,z,[600,900,1200,1500,1800,2400,3000],colors='cyan',linewidths=.5,alpha=.7); ax.clabel(cs,fontsize=7)
        ax.contour(gx,gy,ground(GLK,*g),[.5],colors='yellow',linewidths=1.2)
    for a in np.arange(39.5,43.6,.5):
        q=xy(np.full(60,a),np.linspace(86,93,60)); ax.plot(*q,'w',lw=.4,alpha=.6); k=xy(a,LO0-2.6); ax.text(lim[0]+3,k[1],f'{a}N',color='orange',fontsize=9)
    for o in np.arange(87,93,.5):
        q=xy(np.linspace(39,43.6,60),np.full(60,o)); ax.plot(*q,'w',lw=.4,alpha=.6); k=xy(39.6,o); ax.text(k[0],lim[2]+3,f'{o}E',color='orange',fontsize=9)
    ax.set_xlim(lim[0],lim[1]);ax.set_ylim(lim[2],lim[3]);ax.set_aspect('equal');ax.set_title(title)
    plt.colorbar(m,ax=ax,shrink=.8,label=lab); plt.tight_layout(); plt.savefig(W+fn,dpi=72); plt.close()
one(s['t4'],272,293,'gray_r','10.8 um BT, every original sample drawn as its own cell; outline green; ground height contours cyan','fig_area_t108.png',lab='K (white = cold)')
one(s['r1']/c,10,40,'gray','0.63 um reflectance / cos(sza)','fig_area_r063.png',lab='%')
one(s['r2']/c,10,45,'gray','0.86 um reflectance / cos(sza)','fig_area_r086.png',lab='%')
one(s['t3'],285,310,'gray_r','3.7 um BT','fig_area_t37.png',lab='K')
one(s['t3']-s['t4'],8,24,'viridis','3.7-10.8 um BT difference','fig_area_diff.png',lab='K')
one(s['r2']/s['r1'],.95,1.25,'viridis','0.86 / 0.63 ratio','fig_area_ratio.png',lab='')
