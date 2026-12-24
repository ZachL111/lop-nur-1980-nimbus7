import netCDF4, numpy as np
f='orbit_check/orbit.nc'
d=netCDF4.Dataset(f)
print(d.data_model)
def show(g,ind=''):
    print(ind+'GROUP',g.path)
    for k in g.dimensions: print(ind+' dim',k,len(g.dimensions[k]))
    for a in g.ncattrs(): print(ind+' attr',a,':',str(getattr(g,a))[:400])
    for k,v in g.variables.items():
        print(ind+' var',k,v.dtype,v.dimensions,v.shape)
        for a in v.ncattrs(): print(ind+'     ',a,':',str(getattr(v,a))[:300])
    for k,s in g.groups.items(): show(s,ind+'  ')
show(d)
