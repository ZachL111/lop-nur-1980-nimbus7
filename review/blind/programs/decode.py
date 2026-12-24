"""Independent decoder for one Nimbus 7 THIR CLDT orbit file (SIMH .TAP container).

Written from the official format description only:
  README.THIRN7L1CLDT.001.pdf (GES DISC, tables 3-1-1 to 3-1-5) and the Nimbus 7 Users' Guide, section 9.

Run:  <venv>/bin/python -I decode.py
Out:  decoded.npz (all arrays used by the other scripts)

Array indices in the code are 0-based. In the report, scan and sample numbers are 1-based (index + 1).
"""
import os, struct
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TAP = os.path.join(HERE, '..', 'input', 'Nimbus7-THIRCLDT_1980m1016t053044_o09992_DR6306.TAP')


def read_tap(path):
    """SIMH .TAP: little-endian 32-bit length, data, (pad byte if odd), same length again. 0 = tape mark."""
    b = open(path, 'rb').read()
    off, recs, marks = 0, [], 0
    while off < len(b):
        n, = struct.unpack_from('<I', b, off)
        if n == 0:
            marks += 1; off += 4; continue
        if n == 0xFFFFFFFF:
            break
        ln = n & 0xFFFFFF
        d = b[off + 4:off + 4 + ln]
        t, = struct.unpack_from('<I', b, off + 4 + ln + (ln & 1))
        assert t == n, 'leading and trailing record length differ'
        recs.append(d); off += 8 + ln + (ln & 1)
    return recs, marks, len(b)


def decode(path=TAP):
    recs, marks, size = read_tap(path)
    w1 = [struct.unpack_from('>I', r, 0)[0] for r in recs]
    recno = np.array([w >> 20 for w in w1]); rtype = np.array([(w >> 8) & 0x3F for w in w1])
    head = recs[int(np.where(rtype == 10)[0][0])]
    data = [r for r, t in zip(recs, rtype) if t == 11]
    W = struct.unpack('>2322i', head)
    H = np.frombuffer(head, '>u2')
    out = {}
    out['n_records'] = len(recs); out['record_bytes'] = np.array(sorted(set(map(len, recs)))); out['tape_marks'] = marks; out['file_bytes'] = size
    out['recno'] = recno; out['rtype'] = rtype
    out['orbit'] = W[2]; out['year'] = W[3]; out['doy'] = W[4]; out['start_ms'] = W[5]; out['stop_ms'] = W[8]
    out['sterm_ms'] = W[11]; out['nterm_ms'] = W[14]; out['lon_desc'] = W[15] / 10; out['lon_asc'] = W[16] / 10
    out['ascnode_ms'] = W[19]; out['soldec'] = W[20] / 1000 - 90.0       # stored from the south pole like the latitudes
    out['tab67'] = H[42:298] / 64.0; out['tab115'] = H[298:554] / 64.0    # index = count (count 0 = 0 K)
    D = np.frombuffer(b''.join(data), 'u1').reshape(len(data), 9288)
    S = D[:, 4:4 + 9240].reshape(-1, 924)
    u2 = lambda a, i: (a[..., i].astype(int) << 8) | a[..., i + 1]
    out['tq'] = u2(S, 0)                       # quarter seconds after the header start time
    out['flags'] = u2(S, 2)
    B = S[:, 4:].reshape(-1, 92, 10)
    la, lo = u2(B, 0), u2(B, 2)
    ok = (la != 65535) & (lo != 65535)
    out['glat'] = np.where(ok, la / 128.0 - 90.0, np.nan); out['glon'] = np.where(ok, lo / 128.0, np.nan)
    out['c115'] = B[..., [4, 6, 7, 9]].reshape(-1, 368)      # order inside the 10-byte block: 11.5, 6.7, 11.5, 11.5, 6.7, 11.5
    out['c67'] = B[..., [5, 8]].reshape(-1, 184)
    out['hk'] = D[:, 9244:9255].astype(int)                  # 3 housing T, motor T, electronics T, 2 bolometer T, 2 space, 2 housing
    out['spare_nonzero'] = int(np.count_nonzero(D[:, 9255:]))
    return out


def repeat_phase(c115):
    """One 11.5 um sample in every 34 is a copy of the one before it. Returns q (0..33): c[k+1]==c[k] for k = q mod 34."""
    c = c115.astype(int); eq = c[:, 1:] == c[:, :-1]
    fr = np.stack([eq[:, [k for k in range(q, 367, 34) if 9 <= k <= 355]].mean(1) for q in range(34)], 1)
    q = fr.argmax(1)
    amb = (fr == 1).sum(1) > 1
    return q, fr.max(1), amb


def frame_phase(q, tq):
    """Start-of-scan slip relative to a perfectly regular mirror (1062.5 file samples per turn), in 11.5 um file samples.

    The telemetry frame is 17 samples of 6.7 um (= 34 file samples of 11.5 um), a mirror turn is 531.25 of them = 31.25 frames.
    q tells where the frame boundary is, so the start sample A (counted in 6.7 um samples) is known modulo 17.
    phi = 2 A - 1062.5 n : the angle of file sample k is proportional to k + phi + (repeat correction).
    """
    n = np.round((tq - tq[0]) / 5.0).astype(int)              # mirror turn number (skips the time gap)
    a = (-(q // 2)) % 17
    A = np.zeros(len(q)); prev = None
    for i in range(len(q)):
        want = 531.25 * n[i] + (0 if prev is None else prev)
        base = a[i] + 17 * np.round((want - a[i]) / 17)
        A[i] = base; prev = 0.9 * (0 if prev is None else prev) + 0.1 * (base - 531.25 * n[i])
    return 2 * (A - 531.25 * n), n


if __name__ == '__main__':
    o = decode()
    q, qf, amb = repeat_phase(o['c115'])
    # two scans have more than one perfect phase: take the one that fits the neighbours' sequence
    fill = o['c115'][:, 0] == 255
    for i in np.where(amb)[0]:
        same = [j for j in range(max(0, i - 40), min(len(q), i + 41)) if (j - i) % 4 == 0 and j != i and fill[j] == fill[i] and not amb[j]]
        q[i] = np.bincount(q[same]).argmax()
    phi, turn = frame_phase(q, o['tq'])
    o.update(q=q, qfrac=qf, ambiguous=amb, fill=fill, phi=phi, turn=turn)
    o['t_ms'] = o['start_ms'] + 250.0 * o['tq']               # ms of day of the nadir view
    np.savez_compressed(os.path.join(HERE, 'decoded.npz'), **o)
    hms = lambda ms: '%02d:%02d:%06.3f' % (ms // 3600000, ms % 3600000 // 60000, ms % 60000 / 1000)
    print('records', o['n_records'], 'bytes each', o['record_bytes'], 'tape marks', o['tape_marks'], 'types', dict(zip(*np.unique(o['rtype'], return_counts=True))))
    print('orbit', o['orbit'], 'year', o['year'], 'day', o['doy'], 'start', hms(o['start_ms']), 'stop', hms(o['stop_ms']))
    print('ascending node', hms(o['ascnode_ms']), 'lon', o['lon_asc'], 'descending lon', o['lon_desc'], 'solar declination', o['soldec'])
    print('terminators S', hms(o['sterm_ms']), 'N', hms(o['nterm_ms']))
    print('scans', len(q), 'first', hms(o['t_ms'][0]), 'last', hms(o['t_ms'][-1]), 'samples', o['c115'].shape[1], o['c67'].shape[1])
    g = np.where(np.diff(o['tq']) != 5)[0]
    print('time gaps after scan(1-based)', g + 1, [(hms(o['t_ms'][i]), hms(o['t_ms'][i + 1])) for i in g], 'missing scans', [int((o['tq'][i + 1] - o['tq'][i]) / 5 - 1) for i in g])
    print('repeat phase perfect on', int((qf == 1).sum()), 'of', len(q), '; ambiguous', int(amb.sum()), '; fill at start on', int(fill.sum()), 'scans')
    print('start slip phi: values', dict(zip(*np.unique(np.round(phi - np.median(phi), 2), return_counts=True))))
