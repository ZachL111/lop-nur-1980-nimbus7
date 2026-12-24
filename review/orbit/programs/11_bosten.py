import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
s=load(); lat,lon=s['lat'],s['lon']
def corners(a):
    a=np.pad(a,1,mode='reflect',reflect_type='odd'); return (a[:-1,:-1]+a[1:,:-1]+a[:-1,1:]+a[1:,1:])/4
def show(a0,o0,half,fn,shifts,zlake):
    kx=111.19*np.cos(a0*P)
    X,Y=corners((lon-o0)*kx),corners((lat-a0)*111.19)
    fig,ax=plt.subplots(2,3,figsize=(24,15)); ax=ax.ravel()
    i,j=np.unravel_index(np.argmin(gc(a0,o0,lat,lon)),lat.shape)
    par=zlake/1000*np.tan(s['vza'][i,j]*P); va=s['vaa'][i,j]*P; px,py=par*np.sin(va),par*np.cos(va)
    sel=gc(a0,o0,lat,lon)<half
    fields=[('10.8 BT',s['t4'],'gray_r'),('3.7 BT',s['t3'],'gray_r'),('3.7-10.8',s['t3']-s['t4'],'viridis'),('0.63 refl',s['r1'],'gray'),('0.86 refl',s['r2'],'gray'),('0.86/0.63',s['r2']/s['r1'],'viridis')]
    g=np.arange(-half,half+.1,1.0); GX,GY=np.meshgrid(g,g); m=ground(GLK,a0+GY/111.19,o0+GX/kx); z=ground(GZ,a0+GY/111.19,o0+GX/kx)
    for k,(t,v,c) in enumerate(fields):
        lo,hi=np.percentile(v[sel],[2,98]); w=slice(max(0,i-60),i+60)
        ax[k].pcolormesh(X[max(0,i-60):i+61,max(0,j-30):j+31],Y[max(0,i-60):i+61,max(0,j-30):j+31],v[w,max(0,j-30):j+30],vmin=lo,vmax=hi,cmap=c)
        for (e,n),col in shifts: ax[k].contour(GX-e-px,GY-n-py,m,[.5],colors=col,linewidths=2)   # where the lake must appear in file coordinates
        ax[k].contour(GX-shifts[-1][0][0]-px,GY-shifts[-1][0][1]-py,z,6,colors='cyan',linewidths=.5)
        ax[k].set_xlim(-half,half);ax[k].set_ylim(-half,half);ax[k].set_aspect('equal');ax[k].set_title(t)
    fig.suptitle(f'{a0}N {o0}E: lake shore of the ground file drawn at the file position with no correction (red) and with shift {shifts[-1][0]} km (yellow)')
    plt.tight_layout(); plt.savefig(W+fn,dpi=50); plt.close()
show(41.94,87.01,70,'fig_lake_bosten.png',[((0,0),'red'),((9,3),'yellow')],1050)
show(37.3,88.95,75,'fig_lake_ayakkum.png',[((0,0),'red'),((10,1),'yellow')],3950)
show(48.0,92.7,90,'fig_lake_kharus.png',[((0,0),'red'),((9.5,1),'yellow')],1150)
