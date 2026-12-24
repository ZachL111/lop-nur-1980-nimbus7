import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
s=load(); lat,lon=s['lat'],s['lon']; L=s['line']
track=gc(lat[:-1],lon[:-1],lat[1:],lon[1:])
az=azim(lat[:-1],lon[:-1],lat[1:],lon[1:])
for c in (0,100,204,300,350,374,390,408):
    v=track[300:700,c]; print('col',c,'line spacing: min',v.min().round(2),'p5',np.percentile(v,5).round(2),'med',np.median(v).round(2),'p95',np.percentile(v,95).round(2),'max',v.max().round(2))
print('lines 440..520, col 204 & 374 spacing')
print(np.round(track[440:520,204],2)); print(np.round(track[440:520,374],2)); print(np.round(az[440:520,374],1))
# all lines of the whole file at nadir column and at 374
d=netCDF4.Dataset(B+'orbit.nc'); la=np.ma.filled(d['latitude'][:].astype(float),np.nan); lo=np.ma.filled(d['longitude'][:].astype(float),np.nan)
T=gc(la[:-1],lo[:-1],la[1:],lo[1:])
fig,ax=plt.subplots(3,1,figsize=(16,11))
ax[0].plot(T[:,204],lw=.4,label='col 204'); ax[0].plot(T[:,374],lw=.4,label='col 374'); ax[0].set_ylim(0,8); ax[0].legend(); ax[0].set_title('spacing between lines (km), whole file')
ax[1].plot(np.arange(3700,4060),T[3700:4060,204],label='204'); ax[1].plot(np.arange(3700,4060),T[3700:4060,374],label='374'); ax[1].plot(np.arange(3700,4060),T[3700:4060,30],label='30'); ax[1].legend(); ax[1].set_title('lines 3700-4060'); ax[1].axvspan(3846,3913,alpha=.2)
sp=gc(la[:,:-1],lo[:,:-1],la[:,1:],lo[:,1:]); ax[2].plot(sp[3880]); ax[2].plot(sp[3846]); ax[2].set_title('spacing along the scan, line 3880 and 3846')
plt.tight_layout(); plt.savefig(W+'fig_linespacing.png',dpi=70)
