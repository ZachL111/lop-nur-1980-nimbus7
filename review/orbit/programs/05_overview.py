import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
s=load(); lat,lon=s['lat'],s['lon']; x,y=xy(lat,lon); D=dist_outline(lat,lon)
def corners(a):
    a=np.pad(a,1,mode='reflect',reflect_type='odd'); return (a[:-1,:-1]+a[1:,:-1]+a[:-1,1:]+a[1:,1:])/4
X,Y=corners(x),corners(y)
rr=slice(300,700)
def panel(ax,v,vmin,vmax,cmap,title,lim=450):
    m=ax.pcolormesh(X[300:701],Y[300:701],v[rr],vmin=vmin,vmax=vmax,cmap=cmap,shading='flat',rasterized=True)
    ax.plot(np.r_[AX,AX[0]],np.r_[AY,AY[0]],'-',color='lime',lw=1.4)
    ax.set_xlim(-lim,lim);ax.set_ylim(-lim,lim);ax.set_aspect('equal');ax.set_title(title)
    for a in range(34,50,2):
        q=xy(np.full(60,a),np.linspace(78,102,60)); ax.plot(*q,'w',lw=.3,alpha=.6)
        k=xy(a,LO0-5.2); 
        if abs(k[1])<lim: ax.text(-lim+5,k[1],f'{a}N',color='yellow',fontsize=8)
    for o in range(80,100,2):
        q=xy(np.linspace(34,49,60),np.full(60,o)); ax.plot(*q,'w',lw=.3,alpha=.6)
        k=xy(37.4,o)
        if abs(k[0])<lim: ax.text(k[0],-lim+8,f'{o}E',color='yellow',fontsize=8)
    plt.colorbar(m,ax=ax,shrink=.7)
if __name__=='__main__':
    fig,ax=plt.subplots(2,3,figsize=(27,18)); ax=ax.ravel()
    panel(ax[0],s['t4'],235,295,'gray_r','10.8 um BT (K), white = cold')
    panel(ax[1],s['r1']/np.cos(s['sza']*P),5,60,'gray','0.63 um reflectance / cos(sza) (%)')
    panel(ax[2],s['r2']/np.cos(s['sza']*P),5,60,'gray','0.86 um reflectance / cos(sza) (%)')
    panel(ax[3],s['t3'],250,310,'gray_r','3.7 um BT (K)')
    panel(ax[4],s['t3']-s['t4'],0,30,'viridis','3.7 - 10.8 um BT difference (K)')
    gx,gy=np.meshgrid(np.arange(-450,451,3.),np.arange(-450,451,3.)); gla,glo=ll(gx,gy); z=ground(GZ,gla,glo); lk=ground(GLK,gla,glo)
    m=ax[5].pcolormesh(gx,gy,z,vmin=0,vmax=5500,cmap='terrain'); ax[5].contour(gx,gy,lk,[.5],colors='b',linewidths=.8); ax[5].plot(np.r_[AX,AX[0]],np.r_[AY,AY[0]],'r'); ax[5].set_aspect('equal'); ax[5].set_title('ground height (m), lakes blue'); plt.colorbar(m,ax=ax[5],shrink=.7)
    plt.tight_layout(); plt.savefig(W+'fig_overview.png',dpi=60)
