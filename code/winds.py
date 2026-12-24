"""Air paths from ERA5, and the area in which a cloud released at a site should appear in the image."""
import datetime as dt

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

import era5
import patches
import thir

G = 9.80665
DRIFT = 7425.345                       # s, detonation to image, the same for every trial
HEIGHTS = np.arange(3.0, 18.01, 0.5)   # km above sea level
H_LOW, H_HIGH = 5.0, 18.0              # km, range of cloud heights allowed in a prediction
SD_START = 10.0                        # km per axis: ground-zero coordinates and the cloud's own width
SD_WIND = 2.5                          # m/s per component, constant along the path
SD_IMAGE = (8.0, 5.0)                  # km east, north: position error of the image after registration
RISE = 600.0                           # s, start of drift is uniform between 0 and this
SHARE = 0.90


class Air:
    """ERA5 fields at a few whole hours, interpolated linearly in space, height and time (held constant outside)."""

    def __init__(self, hours, z_hour=None, with_w=False):
        self.hours = sorted(hours)
        self.t0 = self.hours[0]
        self.x = np.array([(h - self.t0).total_seconds() for h in self.hours])
        f = lambda v: np.stack([era5.field(v, h)[::-1] for h in self.hours])            # level index now rises with height
        self.u, self.v = f("u"), f("v")
        zh = [z_hour] if z_hour else self.hours
        self.z = np.stack([era5.field("z", h)[::-1] / G for h in zh]).mean(0)
        if with_w:
            t, w = f("t"), f("w")
            rho = era5.P[::-1][None, :, None, None] * 100 / (287.05 * t)
            self.w = -w / (rho * G)                                                     # m/s, upward positive

    def _col(self, a, lat, lon):
        y, x = (lat - era5.LAT[0]) / 0.25, (lon - era5.LON[0]) / 0.25
        n = a.shape[-3]
        k = np.repeat(np.arange(n), len(lat))
        return map_coordinates(a, [k, np.tile(y, n), np.tile(x, n)], order=1, mode="nearest").reshape(n, len(lat))

    def wind(self, lat, lon, h_m, sec, w=False):
        z = self._col(self.z, lat, lon)
        k = np.clip((z < h_m).sum(0) - 1, 0, z.shape[0] - 2)
        i = np.arange(len(lat))
        fz = np.clip((h_m - z[k, i]) / (z[k + 1, i] - z[k, i]), 0, 1)
        s = float(np.clip(sec, self.x[0], self.x[-1]))
        j = int(np.clip(np.searchsorted(self.x, s, "right") - 1, 0, max(len(self.x) - 2, 0)))
        ft = 0.0 if len(self.x) == 1 else (s - self.x[j]) / (self.x[j + 1] - self.x[j])
        out = []
        for a in (self.u, self.v) + ((self.w,) if w else ()):
            val = 0
            for q, wt in ((j, 1 - ft), (min(j + 1, len(self.x) - 1), ft)):
                if wt:
                    c = self._col(a[q], lat, lon)
                    val = val + wt * (c[k, i] * (1 - fz) + c[k + 1, i] * fz)
            out.append(val)
        return out


def paths(air, lat, lon, heights_km, start, seconds, step=600.0, vertical=False, du=0.0, dv=0.0):
    """Follow air parcels (midpoint rule). Negative seconds go backwards. Returns final lat, lon, height and the track."""
    n = len(heights_km)
    la, lo = np.full(n, float(lat)) if np.isscalar(lat) else np.array(lat, float), np.full(n, float(lon)) if np.isscalar(lon) else np.array(lon, float)
    h = np.array(heights_km, float) * 1000
    s = (start - air.t0).total_seconds()
    left, sign = abs(seconds), np.sign(seconds)
    track = [(0.0, la.copy(), lo.copy(), h.copy())]
    gone = 0.0
    while left > 1e-6:
        d = min(step, left) * sign

        def rate(a, b, c, sec):
            r = air.wind(a, b, c, sec, vertical)
            return (r[1] + dv) / 111200.0, (r[0] + du) / (111200.0 * np.cos(np.radians(a))), (r[2] if vertical else 0.0)

        k1 = rate(la, lo, h, s)
        k2 = rate(la + k1[0] * d / 2, lo + k1[1] * d / 2, h + k1[2] * d / 2, s + d / 2)
        la, lo, h = la + k2[0] * d, lo + k2[1] * d, h + k2[2] * d
        s += d
        gone += d
        left -= abs(d)
        track.append((gone, la.copy(), lo.copy(), h.copy()))
    return la, lo, h / 1000, track


def trial_hours(image_time):
    """The two whole hours around the middle of the drift, used for every placebo trial and for the real one."""
    mid = image_time - dt.timedelta(seconds=DRIFT / 2)
    a = mid.replace(minute=0, second=0, microsecond=0)
    return a, a + dt.timedelta(hours=1)


def endpoints(air, lat, lon, image_time):
    """Displacement east and north (km) after DRIFT seconds for air at each of HEIGHTS."""
    la, lo, _, _ = paths(air, lat, lon, HEIGHTS, image_time - dt.timedelta(seconds=DRIFT), DRIFT)
    d, b = thir.distance_bearing(lat, lon, la, lo)
    return d * np.sin(np.radians(b)), d * np.cos(np.radians(b))


def predicted_area(east, north, lat, lon, vza, az, share=SHARE, n=40000, seed=16101980, h_low=H_LOW, h_high=H_HIGH):
    """Cells of the 10 km grid that hold the given share of the places where the cloud should appear in the image.
    vza, az: view zenith and bearing to the satellite track on the grid (degrees)."""
    rng = np.random.default_rng(seed)
    h = rng.uniform(h_low, h_high, n)
    f = 1 - rng.uniform(0, RISE, n) / DRIFT
    e = np.interp(h, HEIGHTS, east) * f + rng.normal(0, SD_START, n) + rng.normal(0, SD_WIND * DRIFT / 1000, n) + rng.normal(0, SD_IMAGE[0], n)
    m = np.interp(h, HEIGHTS, north) * f + rng.normal(0, SD_START, n) + rng.normal(0, SD_WIND * DRIFT / 1000, n) + rng.normal(0, SD_IMAGE[1], n)
    la, lo = thir.destination(lat, lon, np.degrees(np.arctan2(e, m)), np.hypot(e, m))
    x, y = patches.to_xy(la, lo)
    ny, nx = vza.shape
    j = np.clip(np.round((y - patches.Y[0]) / patches.CELL).astype(int), 0, ny - 1)
    i = np.clip(np.round((x - patches.X[0]) / patches.CELL).astype(int), 0, nx - 1)
    vz, a = vza[j, i], az[j, i]
    seen = np.isfinite(vz)
    shift = np.where(seen, h * np.tan(np.radians(np.where(seen, vz, 0))), 0)
    la, lo = thir.destination(la, lo, np.where(seen, a, 0) + 180, shift)                 # a high top appears farther from the satellite
    x, y = patches.to_xy(la, lo)
    H, _, _ = np.histogram2d(y, x, bins=[np.append(patches.Y - patches.CELL / 2, patches.Y[-1] + patches.CELL / 2),
                                         np.append(patches.X - patches.CELL / 2, patches.X[-1] + patches.CELL / 2)])
    H = gaussian_filter(H, 1.0)
    order = np.argsort(H, axis=None)[::-1]
    cum = np.cumsum(H.ravel()[order]) / H.sum()
    mask = np.zeros(H.size, bool)
    mask[order[:np.searchsorted(cum, share) + 1]] = True
    return mask.reshape(H.shape), H / H.sum()
