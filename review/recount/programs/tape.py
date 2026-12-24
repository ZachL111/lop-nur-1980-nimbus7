"""Reader for one Nimbus 7 THIR CLDT orbit file (SIMH .TAP container), from tables 3-1-1 to 3-1-5 of the NASA README."""
import os, struct, glob
import numpy as np
INP = 'indep/input/'
WORK = 'indep/work/'


def files():
    return sorted(glob.glob(INP + 'thir/*.TAP'))


def records(path):
    b = open(path, 'rb').read(); off = 0; out = []; marks = 0; bad = 0
    while off + 4 <= len(b):
        n, = struct.unpack_from('<I', b, off)
        if n == 0: marks += 1; off += 4; continue
        if n == 0xFFFFFFFF: break
        ln = n & 0xFFFFFF; d = b[off + 4:off + 4 + ln]; pad = ln & 1
        if len(d) < ln: bad += 1; break
        t = struct.unpack_from('<I', b, off + 4 + ln + pad)[0] if off + 8 + ln + pad <= len(b) else None
        if t != n: bad += 1
        out.append((n >> 24, d)); off += 8 + ln + pad
    return out, marks, bad, len(b)


def read(path):
    recs, marks, bad, size = records(path)
    typ = np.array([(struct.unpack_from('>I', d, 0)[0] >> 8) & 0x3F for _, d in recs])
    rno = np.array([struct.unpack_from('>I', d, 0)[0] >> 20 for _, d in recs])
    err = np.array([e for e, _ in recs])
    ih = np.where(typ == 10)[0]
    head = recs[ih[0]][1]; W = struct.unpack('>%di' % (len(head) // 4), head[:len(head) // 4 * 4]); H = np.frombuffer(head, '>u2')
    o = dict(path=os.path.basename(path), n_rec=len(recs), marks=marks, bad=bad, size=size, types=dict(zip(*[x.tolist() for x in np.unique(typ, return_counts=True)])), taperr=int((err != 0).sum()),
             lens=sorted(set(len(d) for _, d in recs)), n_head=len(ih), orbit=W[2], year=W[3], doy=W[4], start_ms=W[5], stop_ms=W[8], doy_stop=W[7], nterm_ms=W[14], sterm_ms=W[11],
             lon_desc=W[15] / 10, lon_asc=W[16] / 10, ascnode_ms=W[19], ascnode_doy=W[18], soldec=W[20] / 1000 - 90)
    o['tab67'] = H[42:298] / 64.0; o['tab115'] = H[298:554] / 64.0
    data = [d for (e, d), t in zip(recs, typ) if t == 11 and len(d) == 9288]
    o['rno'] = rno[typ == 11]
    D = np.frombuffer(b''.join(data), 'u1').reshape(len(data), 9288)
    S = D[:, 4:9244].reshape(-1, 924)
    u2 = lambda a, i: (a[..., i].astype(int) << 8) | a[..., i + 1]
    o['tq'] = u2(S, 0); o['flags'] = u2(S, 2)
    B = S[:, 4:].reshape(-1, 92, 10); la, lo = u2(B, 0), u2(B, 2); ok = (la != 65535) & (lo != 65535)
    o['glat'] = np.where(ok, la / 128.0 - 90.0, np.nan); o['glon'] = np.where(ok, lo / 128.0, np.nan)
    o['c115'] = B[..., [4, 6, 7, 9]].reshape(-1, 368); o['c67'] = B[..., [5, 8]].reshape(-1, 184)
    o['hk'] = D[:, 9244:9255].astype(int)
    o['t_ms'] = o['start_ms'] + 250.0 * o['tq']
    return o
