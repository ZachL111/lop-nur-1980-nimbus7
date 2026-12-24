"""Figure 2: the scene around the three highest ranked patches. Left: 11.5 um. Middle: 11.5 um minus what terrain alone would give. Right: 6.7 um. North up, km from the patch, corrected positions (ground level)."""
import os, sys, json
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import scene
from geo import Geo
import orbit as O
o = scene(); G = Geo(); W = G.A67(); PRI = json.load(open(os.path.join(HERE, 'pointing_prior.json'))); POS = json.load(open(os.path.join(HERE, 'positions.json'))); fig, ax = plt.subplots(3, 3, figsize=(15.5, 15.2)); plt.subplots_adjust(wspace=.16, hspace=.2)
lim = {1: ((255, 312), (222, 246)), 2: ((205, 295), (212, 254)), 3: ((262, 320), (242, 257))}; names = {1: '1  40.1° N, 91.9° E (day)', 2: '2  35.8° N, 94.9° W (night)', 3: '3  30.9° N, 69.6° E (day)'}
for n in (1, 2, 3):
    z = np.load(os.path.join(HERE, 'tmp/expect_%d.npz' % n)); P = PRI[str(n)]; rpy = {x: P[x][0] for x in ('roll', 'pitch', 'yaw')}; la0, lo0 = POS[str(n)]['coldest']['0']; T, D, e, nn, zz = z['T'], z['dif'], z['e'], z['n'], z['z']; S = np.arange(int(z['i0']), int(z['i0']) + T.shape[0]); la, lo = G.pos(S[:, None].astype(float), W[S], h=0., mode='file', **rpy); e6, n6 = O.enu_km(la, lo, la0, lo0); w = o['T67'][S].astype(float); c = np.where(np.isfinite(e6).all(0) & np.isfinite(w).all(0))[0]
    if n == 1: w = w - np.nanmedian(w, 0)[None]; lim[1] = (lim[1][0], (-6, 6))                      # patch 1: take out the change with viewing angle, otherwise it hides the patch
    for a, (x, y, m, (v0, v1), cm, t) in zip(ax[n - 1], ((e, nn, T, lim[n][0], 'gray_r', '11.5 µm (K)'), (e, nn, D, (-40, 40), 'RdBu_r', '11.5 µm minus terrain-only expectation (K)'), (e6[:, c], n6[:, c], w[:, c], lim[n][1], 'gray_r', '6.7 µm (K)' if n > 1 else '6.7 µm minus the median for each viewing angle (K)'))):
        g = np.isfinite(x).all(0); h = a.pcolormesh(x[:, g], y[:, g], m[:, g], cmap=cm, vmin=v0, vmax=v1, shading='nearest', rasterized=True); plt.colorbar(h, ax=a, shrink=.82, pad=.02)
        if m is not w[:, c] and m.shape == zz.shape: a.contour(x[:, g], y[:, g], zz[:, g], [1500, 3000], colors=['#2a7f3f', '#7a4a12'], linewidths=.6)
        th = np.linspace(0, 2 * np.pi, 200); a.plot(500 * np.cos(th), 500 * np.sin(th), color='#1b6fd1', lw=.9); a.plot([0], [0], 'o', ms=20, mfc='none', mec='#1b6fd1', mew=1.6); a.set_xlim(-520, 520); a.set_ylim(-520, 520); a.set_aspect('equal'); a.set_title(('Patch ' + names[n] + '\n' if a is ax[n - 1, 0] else '') + t, fontsize=11, loc='left')
    ax[n - 1, 0].set_ylabel('km north')
for a in ax[2]: a.set_xlabel('km east')
plt.savefig(os.path.join(HERE, 'fig2_scenes.png'), dpi=85, bbox_inches='tight')
