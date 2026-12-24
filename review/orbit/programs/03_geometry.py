import sys; sys.path.insert(0,'orbit_check/work')
from common import *
s=load(); lat,lon=s['lat'],s['lon']; D=dist_outline(lat,lon); ins=D<=0; a0=s['line'][0]
print('area km2 (575 cells)',len(cells)*100,' polygon area km2',0.5*abs(np.dot(AX,np.roll(AY,-1))-np.dot(AY,np.roll(AX,-1))))
for k in ('vza','sza','vaa','saa','raa'): print(k,'in area min/median/max',np.nanmin(s[k][ins]),np.nanmedian(s[k][ins]),np.nanmax(s[k][ins]))
# spacing
along=gc(lat[:,:-1],lon[:,:-1],lat[:,1:],lon[:,1:]); track=gc(lat[:-1],lon[:-1],lat[1:],lon[1:])
i=ins[:,:-1]; j=ins[:-1]
print('spacing along the scan km min/med/max',along[i].min(),np.median(along[i]),along[i].max())
print('spacing between the lines km min/med/max',track[j].min(),np.median(track[j]),track[j].max())
x,y=xy(lat,lon)
# cell area per sample by cross product
ex=np.gradient(x,axis=1);ey=np.gradient(y,axis=1);fx=np.gradient(x,axis=0);fy=np.gradient(y,axis=0)
cell=np.abs(ex*fy-ey*fx); print('ground area per sample km2 min/med/max',cell[ins].min(),np.median(cell[ins]),cell[ins].max(),' sum over samples in area',cell[ins].sum())
sc=np.degrees(np.arctan2(ey,ex)); print('direction of the scan in the area (deg from east, counterclockwise)',np.median(sc[ins])); tr=np.degrees(np.arctan2(fx,fy))%360; print('direction of flight (azimuth)',np.median(tr[ins]))
# footprint. NOAA-6 height from the scan geometry: sin(vza)=(R+h)/R sin(scan angle)
scan=np.abs(np.arange(409)-204)*5*110.8/2047  # deg, GAC sample centre: (n-1024) steps of 0.05413 deg, 5 LAC steps per GAC sample
row=int(np.median(np.where(ins)[0])); vz=s['vza'][row]
good=scan>20
Re=6371.0; h=np.median(Re*np.sin(vz[good]*P)/np.sin(scan[good]*P)-Re); print('satellite height from the angles km',h)
def rng(c):
    th=scan[c]*P; z=vz[c]*P
    return Re*np.sin(z-th)/np.sin(th)
for c in (358,374,390):
    r=rng(c); ifov=1.40e-3 # rad, nominal channel 4 (1.41 mrad); vis 1.39 mrad
    step=110.8/2047*P
    al=(3*step+ifov)*r/np.cos(vz[c]*P); at=ifov*r
    print('col',c,'scan angle',round(scan[c],2),'vza',vz[c],'slant range',round(r,1),'one LAC spot: along scan',round(ifov*r/np.cos(vz[c]*P),2),'along track',round(at,2),' GAC sample (4 spots) along scan',round(al,2),' GAC step along scan',round(5*step*r/np.cos(vz[c]*P),2),' LAC step',round(step*r/np.cos(vz[c]*P),2),' line spacing',round(float(track[row,c]),2),' share of ground seen',round(at/float(track[row,c])*min(1,al/(5*step*r/np.cos(vz[c]*P))),2))
# largest hole between samples: distance from any point in area to the nearest sample
from scipy.spatial import cKDTree
near=D<40
tree=cKDTree(np.c_[x[near],y[near]])
gx,gy=np.meshgrid(np.arange(AX.min(),AX.max(),1.0),np.arange(AY.min(),AY.max(),1.0)); gl=ll(gx,gy); gi=inside(*gl)
dd,_=tree.query(np.c_[gx[gi],gy[gi]]); print('largest distance from a point of the area to the nearest sample centre km',dd.max(),'median',np.median(dd))
# each of the 575 cells: number of samples whose centre is within
cx,cy=xy(cells[:,0],cells[:,1]); dd,_=tree.query(np.c_[cx,cy]); print('575 cell centres: nearest sample max km',dd.max())
# samples per 500 km2 disk
r500=np.sqrt(500/np.pi); n=[len(tree.query_ball_point((X,Y),r500)) for X,Y in zip(cx,cy)]; print('samples in a 500 km2 disk centred on each cell: min/median/max',min(n),np.median(n),max(n))
# long thin shapes: 500 km2 strip between two lines would have to be narrower than the gap
print('gap between the seen strips of two lines km',np.median(track[j])-1.40e-3*rng(374))
# how far does the swath reach around the area
edge=np.abs(D[:,408]); print('nearest swath edge (last column) distance to the outline km',D[:,408].min(),'at',lat[np.argmin(D[:,408]),408],lon[np.argmin(D[:,408]),408])
az=np.arange(0,360,10)
bx,by=xy(lat[:,408],lon[:,408])
g=np.meshgrid(np.arange(-650,650,5.0),np.arange(-650,650,5.0)); gl=ll(*g); gd=dist_outline(*gl); ring=(gd>0)&(gd<=300)
tr2=cKDTree(np.c_[x.ravel(),y.ravel()]); q,_=tr2.query(np.c_[g[0].ravel(),g[1].ravel()]); q=q.reshape(gd.shape)
cov=q<8
print('share of the 0-300 km ring that the swath covers',(cov&ring).sum()/ring.sum()); 
for a,b in ((0,50),(50,100),(100,150),(150,200),(200,250),(250,300)):
    m=(gd>a)&(gd<=b); print('  ring',a,b,'covered',round((cov&m).sum()/m.sum(),3))
print('share of area covered',(cov&(gd<=0)).sum()/(gd<=0).sum())
