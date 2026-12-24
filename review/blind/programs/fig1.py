"""Figure 1: decode and timing. (a) whole orbit, 11.5 um, on a map with coastlines; (b) start of the Earth scan by scan, as stored and after the clock model; (c) sample timing inside a telemetry frame."""
import os, sys, json
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import scene
from geo import Shore
import clock as CK
o = scene(); z = np.load(os.path.join(HERE, 'angles.npz')); lim = np.load(os.path.join(HERE, 'limb.npz')); sp = json.load(open(os.path.join(HERE, 'sampler.json')))
fig = plt.figure(figsize=(15, 13)); gs = fig.add_gridspec(2, 2, height_ratios=[1.45, 1], hspace=.2, wspace=.16)
ax = fig.add_subplot(gs[0, :]); T = o['T11']; la, lo = o['lat'], (o['lon'] + 180) % 360 - 180; s = (slice(None, None, 3), slice(12, 356, 3)); ok = np.isfinite(la[s]) & np.isfinite(T[s])
m = ax.scatter(lo[s][ok], la[s][ok], c=T[s][ok], s=1.6, cmap='gray_r', vmin=200, vmax=312, lw=0, rasterized=True); cb = plt.colorbar(m, ax=ax, shrink=.85, pad=.01); cb.set_label('11.5 µm brightness temperature (K)')
sh = Shore('l')
for lev, w, e, s_, n, area, off, cnt in sh.p:
    if lev in (1, 5) and area > 300:
        q = sh.xy(off, cnt); x = (q[:, 0] + 180) % 360 - 180; y = q[:, 1].copy(); x = np.where(np.abs(np.diff(x, prepend=x[0])) > 90, np.nan, x); ax.plot(x, y, color='#d95f02', lw=.5)
R = json.load(open(os.path.join(HERE, 'table15.json')))
for x in R[:3]: ax.plot(x['lon'], x['lat'], 'o', ms=13, mfc='none', mec='#1b6fd1', mew=2); ax.annotate('patch %d' % x['rank'], (x['lon'], x['lat']), xytext={1: (12, -4), 2: (12, -4), 3: (-62, -4)}[x['rank']], textcoords='offset points', color='#1b6fd1', fontsize=12, weight='bold', bbox=dict(fc='white', ec='none', alpha=.8, pad=1))
ax.set_xlim(-180, 180); ax.set_ylim(-88, 88); ax.set_xlabel('longitude (° E)'); ax.set_ylabel('latitude (° N)'); ax.set_title('a  Whole orbit at the positions stored in the file, coastlines from an independent atlas (orange)', loc='left')
ax = fig.add_subplot(gs[1, 0]); i = np.arange(3330, 3390); ax.plot(i + 1, lim['L'][i] - np.nanmedian(lim['L'][i]), 'o-', ms=4, lw=.8, color='#d95f02', label='as stored: scatter 0.78 sample'); v = z['limbL'][i]; ax.plot(i + 1, v - np.nanmedian(v) - 3, 'o-', ms=4, lw=.8, color='#1b6fd1', label='after the clock model: scatter 0.09 sample (moved down by 3)'); ax.set_xlabel('scan number'); ax.set_ylabel('start of the Earth (11.5 µm samples)'); ax.set_ylim(-4.2, 3.2); ax.legend(loc='upper left', frameon=False); ax.set_title('b  Scan-to-scan jitter of the start of the Earth', loc='left')
ax = fig.add_subplot(gs[1, 1]); f, e = np.array(sp['free115']); p = np.arange(1, 34); ax.errorbar(p, f, e, fmt='o', ms=4, color='#1b6fd1', lw=1, label='11.5 µm, measured'); c = CK.g115()[1:]; ax.plot(p, c - c.mean(), color='#1b6fd1', lw=1.2, label='11.5 µm, one sample every 1.2 ms'); f6, e6 = np.array(sp['free67']); p6 = 2 * np.arange(17) + 1.5; ax.errorbar(p6, f6 - .9, e6, fmt='s', ms=4, color='#7a3fa0', lw=1, label='6.7 µm, measured (moved down by 0.9)'); c6 = CK.g67(); ax.plot(p6, c6 - c6.mean() - .9, color='#7a3fa0', lw=1.2, label='6.7 µm, one sample every 2.4 ms')
ax.set_xlabel('place inside the 34-sample telemetry frame'); ax.set_ylabel('true minus nominal place (11.5 µm samples)'); ax.set_ylim(-1.45, 1.0); ax.legend(loc='upper left', frameon=False, fontsize=9); ax.set_title('c  When each sample was really taken', loc='left')
plt.savefig(os.path.join(HERE, 'fig1_decode_timing.png'), dpi=95, bbox_inches='tight')
