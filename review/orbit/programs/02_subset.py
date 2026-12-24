import sys; sys.path.insert(0,'orbit_check/work')
from common import *
d=netCDF4.Dataset(B+'orbit.nc')
t=np.ma.filled(d['acq_time'][:],np.nan); q=np.ma.filled(d['qual_flags'][:],-32767)
sl=q[:,0]
print('scan line numbers: first,last',sl[0],sl[-1],'; steps != 1:')
for i in np.where(np.diff(sl)!=1)[0]: print('   between file line',i,'and',i+1,': number',sl[i],'->',sl[i+1],' time',ts(t[i]),'->',ts(t[i+1]))
for i in np.where(np.abs(np.diff(t)-0.5)>1e-3)[0]: print('   time step at',i,np.diff(t)[i],ts(t[i]))
print('lines flagged',[(int(i),q[i].tolist(),ts(t[i])) for i in np.where(q[:,1:].any(1))[0]])
a,b=3400,4400
out=dict(line=np.arange(a,b),t=t[a:b],sl=sl[a:b],q=q[a:b])
for k,n in [('lat','latitude'),('lon','longitude'),('t3','brightness_temperature_channel_3'),('t4','brightness_temperature_channel_4'),('r1','reflectance_channel_1'),('r2','reflectance_channel_2'),('vza','sensor_zenith_angle'),('sza','solar_zenith_angle'),('vaa','sensor_azimuth_angle'),('saa','solar_azimuth_angle'),('raa','sun_sensor_azimuth_difference_angle')]:
    v=d[n][a:b]
    out[k]=np.ma.filled(v.astype(float),np.nan)
    print(k,'masked in subset',int(np.isnan(out[k]).sum()),'range',np.nanmin(out[k]),np.nanmax(out[k]))
np.savez_compressed(W+'sub.npz',**out)
D=dist_outline(out['lat'],out['lon'])
np.save(W+'dist.npy',D)
ins=D<=0
print('samples inside the outline',ins.sum(),' valid 10.8:',np.isfinite(out['t4'][ins]).sum())
yy,xx=np.where(ins)
print('area lines',a+yy.min(),a+yy.max(),ts(t[a+yy.min()]),ts(t[a+yy.max()]),'scan line numbers',sl[a+yy.min()],sl[a+yy.max()],'columns',xx.min(),xx.max())
w=D<=300
yy,xx=np.where(w)
print('300 km lines',a+yy.min(),a+yy.max(),ts(t[a+yy.min()]),ts(t[a+yy.max()]),'columns',xx.min(),xx.max())
s=slice(a+yy.min(),a+yy.max()+1)
print('  steps in scan line number',np.unique(np.diff(sl[s])),'steps in time',np.unique(np.round(np.diff(t[s]),4)),'flags',q[s][:,1:].sum(0))
# identical neighbouring lines?
v=out['t4'][yy.min():yy.max()+1]; r=out['r1'][yy.min():yy.max()+1]
same=[i for i in range(len(v)-1) if np.array_equal(v[i],v[i+1],equal_nan=True)]
print('  repeated lines (identical 10.8)',same,' missing samples 10.8 in these lines',int(np.isnan(v).sum()),'0.6',int(np.isnan(r).sum()))
# are there other passes in this file over the area?
la=np.ma.filled(d['latitude'][:].astype(float),np.nan); lo=np.ma.filled(d['longitude'][:].astype(float),np.nan)
bb=(la>39.9)&(la<42.5)&(lo>87.4)&(lo<91.6)
ll_=np.where(bb.any(1))[0]; print('lines of the whole file that touch the box of the area',ll_.min(),ll_.max(),'all consecutive',np.all(np.diff(ll_)==1),len(ll_))
print('lat/lon missing lines',np.unique(np.where(np.isnan(la))[0]))
