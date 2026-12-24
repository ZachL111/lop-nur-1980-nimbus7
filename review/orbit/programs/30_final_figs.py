import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import importlib.util
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def imp(n,f):
    sp=importlib.util.spec_from_file_location(n,W+f); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
j=imp('inj','17_inject.py'); s=j.s; an=np.load(W+'anom.npz'); cs=np.cos(s['sza']*P); x,y=j.x+9,j.y+2; T=s['t4']
def corners(a):
    a=np.pad(a,1,mode='reflect',reflect_type='odd'); return (a[:-1,:-1]+a[1:,:-1]+a[:-1,1:]+a[1:,1:])/4
X,Y=corners(x),corners(y); g=np.arange(-260,261,2.); GX,GY=np.meshgrid(g,g); z=ground(GZ,*ll(GX,GY)); lk_=ground(GLK,*ll(GX,GY))
def base(a,v,lo,hi,cm,t,lim=(-205,205,-175,160),dash=True,col='#00c853',lab=''):
    m=a.pcolormesh(X[380:581,320:],Y[380:581,320:],v[380:580,320:],vmin=lo,vmax=hi,cmap=cm,shading='flat',rasterized=True)
    a.plot(np.r_[AX,AX[0]],np.r_[AY,AY[0]],color=col,lw=2.4)
    if dash: a.plot(np.r_[AX,AX[0]]+9,np.r_[AY,AY[0]]+2,color=col,lw=1,ls='--')
    a.contour(GX,GY,lk_,[.5],colors='yellow',linewidths=1.3)
    for A_ in np.arange(39.5,43.1,.5):
        q=xy(np.full(60,A_),np.linspace(86.5,92.5,60)); a.plot(*q,color='w',lw=.35,alpha=.6)
        k=np.interp(lim[0],q[0],q[1]); 
        if lim[2]<k<lim[3]: a.text(lim[0]-3,k,f'{A_:.1f}°N',ha='right',va='center',fontsize=9)
    for o in np.arange(87.5,92.1,.5):
        q=xy(np.linspace(39,43.5,60),np.full(60,o)); a.plot(*q,color='w',lw=.35,alpha=.6); k=np.interp(lim[2],q[1],q[0])
        if lim[0]<k<lim[1]: a.text(k,lim[2]-4,f'{o:.1f}°E',ha='center',va='top',fontsize=9,rotation=35)
    a.set_xlim(lim[0],lim[1]);a.set_ylim(lim[2],lim[3]);a.set_aspect('equal');a.set_xticks([]);a.set_yticks([]);a.set_title(t,fontsize=13); cb=plt.colorbar(m,ax=a,shrink=.8,pad=.01); cb.set_label(lab)
    a.plot([lim[1]-115,lim[1]-15],[lim[2]+12]*2,color='w',lw=4); a.text(lim[1]-65,lim[2]+16,'100 km',color='w',ha='center')
fig,ax=plt.subplots(2,2,figsize=(23,19)); ax=ax.ravel()
base(ax[0],T,272,293,'gray_r','10.8 µm brightness temperature (white = cold)',lab='K')
base(ax[1],s['r1']/cs,10,45,'gray','0.63 µm reflectance / cos(sun zenith)',lab='%')
base(ax[2],s['t3']-T,6,32,'viridis','3.7 minus 10.8 µm (cold clouds near by: mostly 34 to 51 K)',col='red',lab='K')
base(ax[3],an['A'],-12,12,'RdBu_r','10.8 µm against surroundings 20–60 km away, height corrected (blue = colder)',col='k',lab='K')
fig.suptitle('NOAA-6 AVHRR, 16 Oct 1980, 02:57:22 to 02:57:57 UTC. Every original sample is drawn as its own cell (positions moved 9 km E, 2 km N).\nSolid line: outline of the area. Dashed: where it would lie on the samples if the positions in the file were right. Yellow: lake shore.',fontsize=14)
plt.tight_layout(rect=(0.01,0,1,.96)); plt.savefig(W+'picture_area.png',dpi=95); plt.close()
# real scene against the same scene with artificial clouds
clouds=[('A',42.05,89.75,1000,220,.5),('B',41.55,88.35,1000,260,1.),('C',41.30,90.55,500,240,1.),('D',40.55,90.55,3000,240,.13),('E',41.25,89.30,200,240,1.),('F',41.95,88.75,100,240,.5),('G',40.95,88.75,1000,260,.5)]
Tn=T.copy(); f_=j.reg
for n,a_,o_,A_,Tt,e in clouds:
    px,py=xy(a_,o_); f=j.cloud(px-9,py-2,A_,1,0.); cur=Tn[f_]; Tn[f_]=np.where(f>0,j.ipl((1-f*e)*j.pl(cur)+f*e*j.pl(Tt)),cur)
fig,ax=plt.subplots(1,2,figsize=(26,11)); base(ax[0],T,255,293,'gray_r','real 10.8 µm samples',dash=False,lab='K'); base(ax[1],Tn,255,293,'gray_r','the same samples with seven artificial clouds',dash=False,lab='K')
for n,a_,o_,A_,Tt,e in clouds:
    px,py=xy(a_,o_); r=np.sqrt(A_/np.pi); th=np.linspace(0,2*np.pi,80); ax[1].plot(px+(r+4)*np.cos(th),py+(r+4)*np.sin(th),color='orange',lw=1); ax[1].text(px+r+6,py+4,n,color='orange',fontsize=15,weight='bold')
fig.text(.5,.02,'   '.join(f'{n}: {A_} km², top {Tt} K, emissivity {e:g}' for n,a_,o_,A_,Tt,e in clouds),ha='center',fontsize=12)
plt.tight_layout(rect=(0,.04,1,1)); plt.savefig(W+'picture_artificial_clouds.png',dpi=75); plt.close()
