"""How cold is the top of the cloud? Both channels of the orbit file, compared over the same view.

The cloud fills only a part of each sample, so the coldest reading at 11.5 um (229 K) is an upper limit. The second channel helps.
Where the cloud covers more of the view, both channels lose radiance, and the ratio of the two losses depends only on how cold
the top is. But the 6.7 um channel sees a much larger spot than the 11.5 um channel. So the 11.5 um image is first averaged over
the spot of the 6.7 um channel. The first version of this measurement (in observe.py) averaged three samples of one line only.
A hostile review found that this gives temperatures that are several kelvin too high.

    1. The spot is measured in the orbit itself: which one turns the fine image into the coarse image best, wherever there is high cloud?
    2. The ratio of the losses is fitted around the cloud.
    3. The whole measurement is repeated on artificial clouds of known temperature, put into clear parts of the same pass at the same
       view angle. The error and the final value come from this.

Water vapour above the cloud is left out. It makes the top look colder than it is, by about 2 K (review/blind/report.md).
"""
import warnings

import numpy as np
from scipy.ndimage import binary_dilation, label, uniform_filter
from scipy.signal import fftconvolve

import scene
import thir

warnings.filterwarnings("ignore", category=RuntimeWarning)
STEP = 2 * np.pi / scene.TURN * 1000                    # mrad from one place to the next
LINE_KM = 7.95                                          # km between lines, below the satellite
BOX_LINES, BOX_SAMPLES = (-16, 20), (10, 46)            # surroundings of the cloud used for the clear value: lines from its coldest one, samples
SPOTS = [(x, y) for x in (20, 24, 28, 32, 36) for y in (8, 12, 16, 20, 24)]          # full width at half height, mrad: along the scan, along the track
LAGS = (-2.4, -2.2, -2.0)
GUIDE = 20.0                                            # mrad, the round spot given in the users' guide
TRUE_K = np.arange(196.0, 241.0, 4.0)


def even(o, rows):
    """Radiance of both channels (as shares of the count) on an even scale along the scan. A 6.7 um sample is put at the place of
    the 11.5 um sample with twice its number; what is left is the lag between the channels."""
    x, i = scene.places(o, rows), np.arange(368)
    fine, coarse = np.full((len(rows), 368), np.nan), np.full((len(rows), 368), np.nan)
    c1, c6 = o.count115[rows].astype(float), o.count67[rows].astype(float)
    for k in range(len(rows)):
        fine[k] = np.interp(i, x[k], np.where((c1[k] < 255) & (c1[k] > 3), c1[k] / 8, np.nan))
        coarse[k] = np.interp(i, x[k, ::2], np.where((c6[k] < 255) & (c6[k] > 3), c6[k] / 64, np.nan))
    return fine, coarse


class Planck:
    """Temperature and radiance of both channels, from the tables in the file."""

    def __init__(self, o):
        self.a, self.b = o.lut115[1:255], o.lut67[1:255]

    def fine(self, kelvin):
        return np.interp(kelvin, self.a, np.arange(1, 255) / 8.0)

    def coarse(self, kelvin):
        return np.interp(kelvin, self.b, np.arange(1, 255) / 64.0)

    def fine_k(self, radiance):
        return np.interp(radiance * 8, np.arange(1, 255), self.a)

    def coarse_k(self, radiance):
        return np.interp(radiance * 64, np.arange(1, 255), self.b)


def spot(along, across, sample, lag, bell=True):
    """Weights of the spot of one 6.7 um sample on the grid of the 11.5 um image (lines, samples)."""
    z = abs(sample - scene.NADIR) * STEP / 1000
    v = np.arcsin((thir.R_EARTH + scene.SAT_HEIGHT) / thir.R_EARTH * np.sin(z))
    line = LINE_KM / (thir.R_EARTH * np.sin(v - z) / np.sin(z)) * 1000
    x, n = (np.arange(-12, 13) - lag) * STEP, int(np.ceil(1.6 * across / line)) + 1
    q = np.sqrt((x[None] / along) ** 2 + (np.arange(-n, n + 1)[:, None] * line / across) ** 2)
    w = np.exp(-4 * np.log(2) * q ** 2) if bell else np.clip((0.5 - q) / 0.12 + 0.5, 0, 1)
    return w / w.sum()


def seen_through(image, w):
    ok = np.isfinite(image)
    a = fftconvolve(np.where(ok, image, 0), w[::-1, ::-1], "same")
    m = fftconvolve(ok.astype(float), w[::-1, ::-1], "same")
    return np.where(m > 0.97, a / m, np.nan)


def measure_spot(o, planck):
    """Cost of every spot: mean logarithm of what is left of the 6.7 um image after the best fit by the smoothed 11.5 um image,
    in windows of 40 lines that hold high cloud."""
    n = len(o.count115)
    fine, coarse = np.full((n, 368), np.nan), np.full((n, 368), np.nan)
    for a in range(0, n, 60):
        r = np.arange(a, min(a + 60, n))
        fine[r], coarse[r] = even(o, r)
    kelvin, cost, windows = planck.fine_k(fine), {}, 0
    for lo, hi in ((14, 60), (60, 130), (238, 308), (308, 354)):
        jj, ii = np.mgrid[0:40, 0:hi - lo]
        use = []
        for a in range(100, n - 140, 40):
            y = coarse[a:a + 40, lo:hi]
            if np.isfinite(y).mean() > 0.95 and np.nanpercentile(kelvin[a:a + 40, lo:hi], 5) < 240:
                use.append(a)
        windows += len(use)
        for key in [(x, y, True) for x, y in SPOTS] + [(GUIDE, GUIDE, False)]:
            for lag in LAGS:
                x = seen_through(fine, spot(key[0], key[1], (lo + hi) / 2, lag, key[2]))[:, lo:hi]
                for a in use:
                    p, y = x[a:a + 40], coarse[a:a + 40, lo:hi]
                    u = np.isfinite(p) & np.isfinite(y)
                    A = np.stack([np.ones(u.sum()), p[u], p[u] ** 2, jj[u] / 20.0, ii[u] / 20.0, (ii[u] / 20.0) ** 2], 1)
                    r = y[u] - A @ np.linalg.lstsq(A, y[u], rcond=None)[0]
                    cost.setdefault((*key, lag), []).append(np.log(np.mean(r ** 2)))
    return {k: float(np.mean(v)) for k, v in cost.items()}, windows


def missing(fine, line, sample, planck):
    """Radiance at 11.5 um that the cloud takes away: a smooth surface through the clear samples around it, minus the image."""
    box = (slice(line + BOX_LINES[0], line + BOX_LINES[1]), slice(*BOX_SAMPLES))
    y = fine[box]
    jj, ii = np.mgrid[0:y.shape[0], 0:y.shape[1]]
    u, v = (jj - 18) / 18.0, (ii - 18) / 18.0
    lab, _ = label(planck.fine_k(y) < 283, structure=np.ones((3, 3)))
    k = lab[-BOX_LINES[0], sample - BOX_SAMPLES[0]]
    cloud = binary_dilation(lab == k, np.ones((3, 3))) if k else np.zeros(y.shape, bool)
    A, ok = np.stack([np.ones(y.shape), u, v, u * v, v * v, u * u], -1), ~cloud & np.isfinite(y)
    w = np.ones(ok.sum())
    for _ in range(12):                                 # cold outliers count less
        c = np.linalg.lstsq(A[ok] * w[:, None], y[ok] * w, rcond=None)[0]
        r = y[ok] - A[ok] @ c
        w = 1 / np.sqrt(1 + (np.minimum(r, 0) / (1.5 * 1.4826 * np.median(np.abs(r)))) ** 2)
    clear, lost = A @ c, np.zeros(fine.shape)
    lost[box] = np.where(cloud, np.clip(clear - y, 0, None), 0)
    return lost, clear, cloud, box


def temperature(lost, clear, cloud, box, coarse, w, planck):
    """Least squares over the 6.7 um samples around the cloud: their radiance = a smooth surface minus ratio x loss at 11.5 um.
    Returns the temperature that has this ratio, the ratio, the clear reading of the 6.7 um channel, and what is left over."""
    e = seen_through(lost, w)
    r, s = np.where(cloud.any(1))[0], np.where(cloud.any(0))[0]
    rr = np.arange(box[0].start + r[0] - 9, box[0].start + r[-1] + 10)
    ss = np.arange(max(12, box[1].start + s[0] - 7), box[1].start + s[-1] + 8, 2)
    e, y = e[np.ix_(rr, ss)], coarse[np.ix_(rr, ss)]
    jj, ii = np.mgrid[0:len(rr), 0:len(ss)]
    u, v = (jj - jj.mean()) / 10.0, (ii - ii.mean()) / 5.0
    ok = np.isfinite(e) & np.isfinite(y)
    A = np.stack([e, np.ones(e.shape), u, v, v * v, u * v, u * u], -1)
    c = np.linalg.lstsq(A[ok], y[ok], rcond=None)[0]
    left = y[ok] - A[ok] @ c
    base6, base1 = float(np.average((A[..., 1:] @ c[1:])[e > 0.4 * np.nanmax(e)])), float(np.average(clear[cloud]))
    k = np.arange(180.0, 275.0, 0.1)
    ratio = (base6 - planck.coarse(k)) / (base1 - planck.fine(k))
    return float(np.interp(c[0], -ratio, k)), float(-c[0]), float(planck.coarse_k(base6)), float(np.sqrt(np.mean(left ** 2)))


def artificial(o, planck, cover, line, sample, w_of, planned):
    """The measurement on clouds of known temperature. cover is the share of each view that the real cloud fills. The clouds are put
    into clear parts of the pass, on the side of the real one and, mirrored, on the other side."""
    rows = np.arange(2700, 3440)
    fine, coarse = even(o, rows)
    n, out, places = cover.shape[0], {k: [] for k in TRUE_K}, 0
    for mirrored in (False, True):
        f, c = (fine[:, ::-1], coarse[:, ::-1]) if mirrored else (fine, coarse)
        w = w_of(planned[:2], -planned[3] if mirrored else planned[3])
        kelvin = planck.fine_k(f)
        for a in range(0, len(rows) - n, 5):
            if not np.nanpercentile(kelvin[a + line + BOX_LINES[0]:a + line + BOX_LINES[1], 12:46], 1) >= 268:
                continue
            places += 1
            f0, c0 = f[a:a + n], c[a:a + n]
            base = np.nanmedian(c0[line + BOX_LINES[0]:line + BOX_LINES[1], 14:40])
            hidden = seen_through(cover, w)
            for k in TRUE_K:
                f1, c1 = f0 - cover * (f0 - planck.fine(k)), c0 - hidden * (base - planck.coarse(k))
                q = missing(f1, line, sample, planck)
                if q[2].sum() >= 15:
                    out[k].append(temperature(*q, c1, w, planck)[0])
    return {k: np.array(v) for k, v in out.items()}, places


def crossing(level, curve):
    """True temperature at which a percentile of the readings passes the reading of the real cloud. None if it does not do so among the
    artificial clouds that were tried: then the method finds no limit on that side."""
    k = np.arange(TRUE_K[0], TRUE_K[-1] + 0.05, 0.1)
    d = np.interp(k, TRUE_K, curve) - level
    i = np.where(d >= 0)[0]
    return float(k[i[0]]) if len(i) and i[0] > 0 else None


def measure(o, scan, sample):
    """The temperature of the top and how sure it is. low and high hold two thirds of the cases. With 97.5 % confidence the top is no warmer
    than high95: of artificial clouds that warm, only one in forty reads as cold as the real one. low95 would be the same on the cold side."""
    planck = Planck(o)
    cost, windows = measure_spot(o, planck)
    best = min(cost, key=cost.get)
    w_of = lambda size, lag, bell=True: spot(size[0], size[1], 24, lag, bell)
    rows, line = np.arange(scan - 62, scan + 58), 62
    fine, coarse = even(o, rows)
    lost = missing(fine, line, sample, planck)
    read = lambda key: temperature(*lost, coarse, w_of(key[:2], key[3], key[2]), planck)
    kelvin, ratio, clear67, left = read(best)
    cover = np.zeros(fine.shape)
    cover[lost[3]] = np.where(lost[2], lost[0][lost[3]] / (lost[1] - planck.fine(kelvin)), 0)
    trials, places = artificial(o, planck, cover, line, sample, w_of, best)
    curve = {p: [float(np.percentile(trials[k], p)) for k in TRUE_K] for p in (2.5, 16, 50, 84, 97.5)}
    guide = min((k for k in cost if not k[2]), key=cost.get)
    near = [k for k in cost if k[2] and cost[k] - cost[best] <= 0.01]
    others = [read(k)[0] for k in near]
    return dict(kelvin=crossing(kelvin, curve[50]), low=crossing(kelvin, curve[84]), high=crossing(kelvin, curve[16]),
                low95=crossing(kelvin, curve[97.5]), high95=crossing(kelvin, curve[2.5]), reading=kelvin, loss_ratio=ratio, clear_67_k=clear67, left_over=left,
                spot=dict(along_scan_mrad=best[0], along_track_mrad=best[1], lag=best[3], windows=windows, worse_if_as_in_the_guide=cost[guide] - cost[best]),
                reading_with_the_spot_of_the_guide=read(guide)[0], nearly_as_good_spots=len(near), their_readings=[min(others), max(others)],
                largest_cover=float(np.nanmax(cover)), artificial=dict(places=places, true=[float(k) for k in TRUE_K], median=curve[50], low=curve[16], high=curve[84]))


if __name__ == "__main__":
    import json

    import observe
    print(json.dumps(measure(thir.read(observe.F9992), 3048, 22), indent=1))
