"""Own reader for the THIR CLDT tape files (format: NASA README, tables 3-1-1 to 3-1-4), positions, view angles, response of the 6.7 um channel."""
import os, struct, glob, datetime as dt, functools
import numpy as np
D = 'indep2/input/thir/'; RE = 6371.0; H = 955.0; DTH = 360 / 1062.5
FILES = {int(f.split('_o')[1][:5]): D + f for f in sorted(os.listdir(D)) if f.endswith('.TAP')}

def records(path):
    b = open(path, 'rb').read(); off = 0; out = []
    while off + 4 <= len(b):
        n, = struct.unpack_from('<I', b, off)
        if n == 0: off += 4; continue
        if n == 0xFFFFFFFF: break
        ln = n & 0xFFFFFF; out.append(b[off + 4:off + 4 + ln]); off += 8 + ln + (ln & 1)
    return out

def unit(la, lo):
    a, b = np.radians(la), np.radians(lo); return np.stack([np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)], -1)

@functools.lru_cache(maxsize=2)
def orbit(n):
    R = records(FILES[n]); typ = [(struct.unpack_from('>I', r, 0)[0] >> 8) & 0x3F for r in R]; head = R[typ.index(10)]; W = struct.unpack('>2322i', head); hh = np.frombuffer(head, '>u2')
    S = np.frombuffer(b''.join(r for r, t in zip(R, typ) if t == 11), 'u1').reshape(-1, 9288)[:, 4:4 + 9240].reshape(-1, 924)
    tq = (S[:, 0].astype(int) << 8) | S[:, 1]; B = S[:, 4:].reshape(-1, 92, 10); u2 = lambda i: (B[..., i].astype(int) << 8) | B[..., i + 1]
    la, lo = u2(0), u2(2); ok = (la != 65535) & (lo != 65535) & ((la > 0) | (lo > 0)); la = np.where(ok, la / 128. - 90, np.nan); lo = np.where(ok, lo / 128., np.nan)
    t0 = dt.datetime(W[3], 1, 1) + dt.timedelta(days=W[4] - 1, milliseconds=W[5])
    c11 = B[..., [4, 6, 7, 9]].reshape(-1, 368); c67 = B[..., [5, 8]].reshape(-1, 184); t67, t11 = hh[42:298] / 64., hh[298:554] / 64.
    T11 = np.where((c11 >= 5) & (c11 < 255), t11[c11], np.nan); T67 = np.where((c67 >= 2) & (c67 < 255), t67[c67], np.nan)
    return dict(orbit=W[2], t0=t0, sec=tq * .25, lat=la, lon=lo, T11=T11, T67=T67, c67=c67, c11=c11, tab67=t67, tab11=t11)

def zen_of_eta(eta): return np.degrees(np.arcsin(np.clip((RE + H) / RE * np.sin(np.radians(np.abs(eta))), -1, 1)))
def zen_of_gamma(g):
    """view angle from the vertical at the ground for an angle g (rad) at the Earth's centre"""
    return np.degrees(np.arctan2((RE + H) * np.sin(g), (RE + H) * np.cos(g) - RE))

def positions(o, per):
    """positions of all samples (per = 4 for 11.5 um, 2 for 6.7 um): block position = first sample, straight interpolation to the next block"""
    v = unit(o['lat'], o['lon']); n = v.shape[1]; out = np.full((v.shape[0], n * per, 3), np.nan)
    for j in range(per): f = j / per; out[:, j:(n - 1) * per + j:per] = v[:, :-1] * (1 - f) + v[:, 1:] * f
    out[:, (n - 1) * per] = v[:, -1]; out /= np.linalg.norm(out, axis=-1, keepdims=True)
    return out

RESP = dict(zip(np.round(np.arange(6.20, 7.401, .05), 2), [0, .0071, .0141, .1013, .1884, .5103, .8322, .9135, .9948, .9373, .8799, .9393, .9987, .9993, 1, .9597, .9195, .7165, .5135, .2848, .0562, .0312, .0061, .0031, 0]))   # supplied programs (Users' Guide table 9-2)
def planck_nu(nu, T): return 1.191042972e-8 * nu ** 3 / (np.exp(1.438776877 * nu / T) - 1)      # W m-2 sr-1 / cm-1
def resp_nu(nu): return np.interp(1e4 / nu, sorted(RESP), [RESP[x] for x in sorted(RESP)], left=0, right=0)

if __name__ == '__main__':
    import csv
    o = orbit(9992); print('orbit', o['orbit'], o['t0'], 'scans', len(o['sec']), 'last', o['t0'] + dt.timedelta(seconds=float(o['sec'][-1])))
    nu = np.arange(1340, 1620, .5); f = resp_nu(nu); L = np.array([(planck_nu(nu, T) * f).sum() * .5 for T in range(180, 291, 10)]); c = np.arange(256) / 64.
    print('table in the header against Planck x response: ' + ' '.join('%d K: %.2f' % (T, np.interp(l, c[1:], o['tab67'][1:])) for T, l in zip(range(180, 291, 10), L)))
    # view angle by two ways, and against places.csv
    rows = [r for r in csv.DictReader(open('indep2/input/places.csv')) if r['kind'] == 'cloud'][::12]; rows.append(dict(orbit='9992', time_utc='1980-10-16T06:34:15', lat='40.214', lon='91.693', view_angle='70.46', azimuth_to_satellite='270.8'))
    e = []
    for r in rows:
        o = orbit(int(r['orbit'])); p = positions(o, 4); q = unit(float(r['lat']), float(r['lon'])); s = (dt.datetime.fromisoformat(r['time_utc']) - o['t0']).total_seconds(); near = np.abs(o['sec'] - s) < 25; ii = np.where(near)[0]
        d = np.linalg.norm(p[ii] - q, axis=-1) * RE; a, b = np.unravel_index(np.nanargmin(d), d.shape); i = ii[a]; g = 2 * np.arcsin(np.linalg.norm(p[i, b] - p[i, 184]) / 2); e.append((d[a, b], o['sec'][i] - s, zen_of_gamma(g) - float(r['view_angle']), zen_of_eta((b - 184) * DTH) - float(r['view_angle']), b, o['T11'][i, b], float(r['view_angle'])))
    e = np.array(e); print('nearest sample km, time difference s, view angle (centre) - given, view angle (mirror) - given, sample, T11, given'); print(np.round(e[-1], 2)); print('medians', np.round(np.nanmedian(e, 0), 2), 'largest abs', np.round(np.nanmax(np.abs(e), 0), 2))
