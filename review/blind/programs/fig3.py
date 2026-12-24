"""Figure 3: patch 1 close up with the cloud position for several heights, and the two-channel plot for all three patches (its slope tells the top temperature)."""
import os, sys, json
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cloudtop as CT
from footprint import R11, R67
o, G, A = CT.o, CT.G, CT.A; PRI = json.load(open(os.path.join(HERE, 'pointing_prior.json'))); POS = json.load(open(os.path.join(HERE, 'positions.json'))); C2 = json.load(open(os.path.join(HERE, 'channels3.json')))['c67']; D = json.load(open(os.path.join(HERE, 'detect_v2.json'))); cands = [c for c in D['candidates'] if not c['fail']]; cands.sort(key=lambda c: -c['contrast'])
fig = plt.figure(figsize=(15.5, 11.5)); gs = fig.add_gridspec(2, 3, height_ratios=[1.35, 1], hspace=.27, wspace=.27); ax = fig.add_subplot(gs[0, :]); P = PRI['1']; rpy = {x: P[x][0] for x in ('roll', 'pitch', 'yaw')}; S = np.arange(3030, 3072); K = np.arange(10, 46); la, lo = G.pos(S[:, None].astype(float), A[S][:, K], h=0., mode='file', **rpy); T = o['T11'][S][:, K]
h = ax.pcolormesh(lo, la, T, cmap='gray_r', vmin=228, vmax=304, shading='nearest', rasterized=True); plt.colorbar(h, ax=ax, pad=.01, label='11.5 µm (K)'); q = POS['1']; ax.plot(q['file'][1], q['file'][0], 'x', color='#d95f02', ms=11, mew=2.5, label='coldest sample, position stored in the file')
for lab, c in (('coldest', '#1b6fd1'), ('centre', '#2a9d3a')):
    p = np.array([q[lab][k] for k in ('0', '6', '8', '10', '12', '14')]); ax.plot(p[:, 1], p[:, 0], '-', color=c, lw=1.2); ax.plot(p[1:, 1], p[1:, 0], 'o', color=c, ms=5, label='%s: cloud position for tops at 6, 8, 10, 12, 14 km (right to left)' % ('coldest sample' if lab == 'coldest' else 'centre of the patch')); ax.plot(p[0, 1], p[0, 0], 's', mfc='none', mec=c, ms=7, label='same, if it were at ground level')
    se, sn, r = q[lab]['sigma_en']; ax.add_patch(Ellipse((p[3, 1], p[3, 0]), 2 * se / (111.32 * np.cos(np.radians(40.2))), 2 * sn / 111.13, fc='none', ec=c, lw=1, ls='--'))
ax.set_xlim(89.0, 94.2); ax.set_ylim(39.1, 41.3); ax.set_aspect(1 / np.cos(np.radians(40.2))); ax.set_xlabel('longitude (° E)'); ax.set_ylabel('latitude (° N)'); ax.legend(loc='upper left', fontsize=9, framealpha=.9); ax.set_title('a  Patch 1, samples drawn at their corrected ground-level positions; dashed: one standard deviation for a 10 km top', loc='left')
for m, n in enumerate((1, 2, 3)):
    ax = fig.add_subplot(gs[1, m]); Q = CT.PAT[n]; mem = [tuple(x) for x in cands[Q['cand']]['members']]; full, c11, t11, s = CT.deficit(mem, Q['scans'], Q['samples']); b, e, c67, sc, E, y, clear = CT.fit_beta(full, Q['i'][0], Q['i'][1], Q['j'][0], Q['j'][1], C2); x, v = E.ravel(), (clear - y).ravel(); ax.plot(x, v, 'o', ms=4, color='#1b6fd1', alpha=.75, mec='none'); X = np.array([0, x.max() * 1.08])
    ax.plot(X, b * X, color='black', lw=1.8); ax.fill_between(X, (b - e) * X, (b + e) * X, color='black', alpha=.15, lw=0)
    zen = float(o['zen'][{1: 22, 2: 276, 3: 255}[n]]); hs = (6, 8, 10, 12); f, tc, fac, cl = CT.expected('m', zen, c67, c11, np.array(hs, float))
    for h_, f_, t_, c in zip(hs, f, tc, ('#e08fce', '#b86fc4', '#7a3fa0', '#4b2e83')): ax.plot(X, f_ * X, '--', color=c, lw=1.2); ax.text(X[1] * 1.01, f_ * X[1], '%d km' % h_, color=c, va='center', fontsize=9)
    ax.set_xlim(-.03 * X[1], X[1] * 1.16); ax.set_xlabel('missing 11.5 µm radiance (W m⁻² sr⁻¹)'); ax.set_ylabel('missing 6.7 µm radiance (W m⁻² sr⁻¹)' if m == 0 else ''); ax.set_title('%s  Patch %d (black: fit, dashed: tops at 6-12 km)' % ('bcd'[m], n), fontsize=9.5, loc='left')
plt.savefig(os.path.join(HERE, 'fig3_patch1_heights.png'), dpi=88, bbox_inches='tight')
