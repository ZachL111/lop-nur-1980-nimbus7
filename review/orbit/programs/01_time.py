import netCDF4, numpy as np, datetime as dt
B='orbit_check/'
d=netCDF4.Dataset(B+'orbit.nc')
d.set_auto_maskandscale(True)
def ts(t): return (dt.datetime(1970,1,1)+dt.timedelta(seconds=float(t))).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
print('global quality flag',d['global_quality_flag'][...],'overlap',d['overlap_free_start'][...],d['overlap_free_end'][...],'midnight',d['midnight_line'][...])
print('eq cross lon',d['equator_crossing_longitude'][:],[ts(t) for t in d['equator_crossing_time'][:] if t is not np.ma.masked])
fl=netCDF4.chartostring(d['num_flags'][:]); print('flags',fl)
q=np.ma.filled(d['qual_flags'][:],-32767)
print('flag sums over the file',[(str(fl[i]).strip(),int((q[:,i]!=0).sum())) for i in range(7)])
print(q[:3])
t=np.ma.filled(d['acq_time'][:],np.nan)
print('time',ts(t[0]),ts(t[-1]),'nan',np.isnan(t).sum())
dts=np.diff(t); print('dt min/med/max',np.nanmin(dts),np.nanmedian(dts),np.nanmax(dts))
u,c=np.unique(np.round(dts,3),return_counts=True); print(list(zip(u,c))[:40])
y=np.ma.filled(d['y'][:],-1); print('y',y[:5],y[-5:],'diff uniq',np.unique(np.diff(y)))
g=d['gac_header']
for k,v in g.variables.items():
    a=v[...]
    print('hdr',k, a if a.size<50 and a.dtype.kind!='S' else b''.join(np.ma.filled(a,b' ').ravel()))
lat=np.ma.filled(d['latitude'][:].astype(float),np.nan); lon=np.ma.filled(d['longitude'][:].astype(float),np.nan)
print('lat nan',np.isnan(lat).sum(),'lon nan',np.isnan(lon).sum())
ar=np.loadtxt(B+'area.csv',delimiter=',',skiprows=1); ce=np.loadtxt(B+'cells.csv',delimiter=',',skiprows=1)
print('area lat',ar[:,0].min(),ar[:,0].max(),'lon',ar[:,1].min(),ar[:,1].max(),ar.shape)
print(ar)
print('cells lat',ce[:,0].min(),ce[:,0].max(),'lon',ce[:,1].min(),ce[:,1].max(),ce.shape, 'mean',ce.mean(0))
z=np.load(B+'ground.npz')
for k in z.files:
    a=z[k]; print(k,a.dtype,a.shape, (np.nanmin(a),np.nanmax(a)) , a.ravel()[:3])
la0,lo0=ce.mean(0)
R=6371.0
def gc(la1,lo1,la2,lo2):
    p=np.pi/180
    a=np.sin((la2-la1)*p/2)**2+np.cos(la1*p)*np.cos(la2*p)*np.sin((lo2-lo1)*p/2)**2
    return 2*R*np.arcsin(np.sqrt(a))
D=gc(la0,lo0,lat,lon)
m=D<700
ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]
print('lines within 700 km of the area centre',ys.min(),ys.max(),len(ys),'consecutive',np.all(np.diff(ys)==1),'x',xs.min(),xs.max())
i=np.unravel_index(np.nanargmin(D),D.shape); print('closest sample',i,D[i],ts(t[i[0]]),lat[i],lon[i])
