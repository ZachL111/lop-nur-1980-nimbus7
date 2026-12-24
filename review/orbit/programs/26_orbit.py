"""Independent check of time and position with the orbital elements in the file header (near-Earth SGP4 equations written out, drag only as the quadratic term)."""
import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import json
s=load(); lat,lon,t=s['lat'],s['lon'],s['t']; a0=s['line'][0]
J2,J3,J4=1.082616e-3,-2.53881e-6,-1.65597e-6; Re=6378.135; ke=60/np.sqrt(Re**3/398600.8)
inc,raan,e,argp,M0,nk=98.7032*P,321.2709*P,.0012227,342.4549*P,17.6215*P,14.22954006*2*np.pi/1440
ndot2=.00000996*2*np.pi/1440**2          # rad/min^2
ep=dt.datetime(1980,1,1)+dt.timedelta(days=292.06571944-1)
c,si=np.cos(inc),np.sin(inc); c2=c*c; om=1-e*e; rt=np.sqrt(om); con41=3*c2-1; con42=1-5*c2
ak=(ke/nk)**(2/3); d1=.75*J2*con41/(rt*om); del_=d1/ak**2; ad=ak*(1-del_**2-del_*(1/3+134*del_**2/81)); del_=d1/ad**2; no=nk/(1+del_); ao=(ke/no)**(2/3); pv=1/(ao*om)**2
t1=1.5*J2*pv*no; t2=.5*t1*J2*pv; t3=-.46875*J4*pv**2*no
mdot=no+.5*t1*rt*con41+.0625*t2*rt*(13-78*c2+137*c2**2); adot=-.5*t1*con42+.0625*t2*(7-114*c2+395*c2**2)+t3*(3-36*c2+49*c2**2); ndot=-t1*c+(.5*t2*(4-19*c2)+2*t3*(3-7*c2))*c
def sub(tm):
    m=((dt.datetime(1970,1,1)+dt.timedelta(seconds=float(tm)))-ep).total_seconds()/60
    M=M0+mdot*m+ndot2*m*m; w=argp+adot*m; O=raan+ndot*m; am=ao
    ax=e*np.cos(w); tp=1/(am*(1-e*e)); ay=e*np.sin(w)+tp*(-.5*J3/J2*si); xl=M+w+O+tp*(-.25*J3/J2*si*(3+5*c)/(1+c))*ax; u=(xl-O)%(2*np.pi); E=u
    for _ in range(12): E=E+(u-ay*np.cos(E)+ax*np.sin(E)-E)/(1-np.cos(E)*ax-np.sin(E)*ay)
    ec=ax*np.cos(E)+ay*np.sin(E); es=ax*np.sin(E)-ay*np.cos(E); el2=ax*ax+ay*ay; pl=am*(1-el2); rl=am*(1-ec); b=np.sqrt(1-el2); tq=es/(1+b)
    su=np.arctan2(am/rl*(np.sin(E)-ay-ax*tq),am/rl*(np.cos(E)-ax+ay*tq)); s2,c2u=np.sin(2*su),np.cos(2*su); q1=.5*J2/pl; q2=q1/pl
    r=rl*(1-1.5*q2*b*con41)+.5*q1*(1-c2)*c2u; su=su-.25*q2*(7*c2-1)*s2; On=O+1.5*q2*c*s2; I=inc+1.5*q2*c*si*c2u; r*=Re
    X=r*(np.cos(On)*np.cos(su)-np.sin(On)*np.sin(su)*np.cos(I)); Y=r*(np.sin(On)*np.cos(su)+np.cos(On)*np.sin(su)*np.cos(I)); Z=r*np.sin(su)*np.sin(I)
    dd=((dt.datetime(1970,1,1)+dt.timedelta(seconds=float(tm)))-dt.datetime(2000,1,1,12)).total_seconds()/86400; g=(280.46061837+360.98564736629*dd)%360
    lo=(np.degrees(np.arctan2(Y,X))-g+180)%360-180; la=np.degrees(np.arcsin(Z/r)); e2=.00669438
    for _ in range(8): N=6378.137/np.sqrt(1-e2*np.sin(la*P)**2); h=np.hypot(X,Y)/np.cos(la*P)-N; la=np.degrees(np.arctan2(Z,np.hypot(X,Y)*(1-e2*N/(N+h))))
    return la,lo,h
# self test: equator crossing given in the file
d=netCDF4.Dataset(B+'orbit.nc'); 
for tt,lo_ in zip(np.ma.filled(d['equator_crossing_time'][:],np.nan),np.ma.filled(d['equator_crossing_longitude'][:],np.nan)): la,lo,h=sub(tt); print('ascending node in the file %s %.3fE ; orbit at that time: lat %.3f lon %.3f height %.0f'%(ts(tt),lo_,la,lo,h))
R_=[]
for ln in (3450,3600,3750,3846,3880,3913,4000,4100,4200,4350):
    i=ln-a0; la,lo,h=sub(t[i]); nla,nlo=lat[i,204],lon[i,204]; az=azim(lat[i-20,204],lon[i-20,204],lat[i+20,204],lon[i+20,204]); de=(la-nla)*111.13; dx=(lo-nlo)*111.32*np.cos(nla*P); at=dx*np.sin(az*P)+de*np.cos(az*P); left=-(dx*np.cos(az*P)-de*np.sin(az*P)); R_.append((ln,at,left,h))
    print('   line %d %s orbit %.3fN %.3fE h %.0f | file nadir %.3fN %.3fE | orbit minus file: along track %.1f km (%.2f s), toward larger columns (east) %.1f km'%(ln,ts(t[i]),la,lo,h,nla,nlo,at,at/6.6,left))
json.dump([[float(v) for v in r] for r in R_],open(W+'orbit.json','w'))
