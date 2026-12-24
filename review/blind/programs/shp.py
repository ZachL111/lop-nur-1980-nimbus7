"""Minimal reader for ESRI polygon shapefiles (no GIS packages needed) and a fast point-in-polygon raster."""
import io, struct, zipfile
import numpy as np


def read_polys(zip_path, shp_name):
    z = zipfile.ZipFile(zip_path); b = z.read(shp_name)
    off, polys = 100, []
    while off < len(b):
        n, = struct.unpack_from('>i', b, off + 4); rec = b[off + 8:off + 8 + 2 * n]; off += 8 + 2 * n
        t, = struct.unpack_from('<i', rec, 0)
        if t not in (5, 15, 25):
            continue
        nparts, npts = struct.unpack_from('<2i', rec, 36)
        parts = list(struct.unpack_from('<%di' % nparts, rec, 44)) + [npts]
        xy = np.frombuffer(rec, '<f8', 2 * npts, 44 + 4 * nparts).reshape(-1, 2)
        polys.append([xy[parts[i]:parts[i + 1]] for i in range(nparts)])
    return polys
