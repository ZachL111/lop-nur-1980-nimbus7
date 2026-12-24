"""Reader for NOAA-6 HIRS/2 level 1b orbit files (format before 1995, 4,256-byte records).

Layout and calibration follow NOAA's Polar Orbiter Data User's Guide, sections 4.1 to 4.5. The byte positions and the channel
constants of NOAA-6 were taken from the open typhon library (typhon/datasets/_tovs_defs.py). This code is our own.
"""
import datetime as dt
import gzip
import pathlib

import numpy as np

RECORD, FRAMES, VIEWS = 4256, 64, 56
ORDER = [1, 17, 2, 3, 13, 4, 18, 11, 19, 7, 8, 20, 10, 14, 6, 5, 15, 12, 16, 9]      # channel of each word
CONSTANTS = {8: (900.64, 0.185, 0.99961), 10: (1217.77, -0.205, 0.99877)}           # channel: (wavenumber per cm, b, c) for NOAA-6; 900.64 per cm is a wavelength of 11.1 um
C1, C2 = 1.1910427e-5, 1.4387752                                                    # mW m-2 sr-1 cm4, K cm


def planck_inverse(rad, wn, b, c):
    with np.errstate(invalid="ignore", divide="ignore"):
        t = C2 * wn / np.log(1 + C1 * wn ** 3 / rad)
    return (t - b) / c


def read(path, channels=(8,)):
    raw = pathlib.Path(path).read_bytes()
    raw = gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw
    L = np.frombuffer(raw[RECORD:], np.uint8)
    L = L[:len(L) // RECORD * RECORD].reshape(-1, RECORD)
    get = lambda a, n, t: L[:, a:a + n].copy().view(t)
    w = get(2, 6, ">u2").astype(np.int64)
    year, day, ms = 1900 + (w[:, 0] >> 9), w[:, 0] & 511, ((w[:, 1] & 0x07FF) << 16) + w[:, 2]
    when = np.array([dt.datetime(int(y), 1, 1) + dt.timedelta(days=int(d) - 1, milliseconds=int(m)) if 1 <= d <= 366 else None for y, d, m in zip(year, day, ms)], object)
    earth = ((get(8, 4, ">i4")[:, 0] & 0x03000000) >> 24) == 0
    k = get(16, 720, ">i4").astype(float).reshape(-1, 3, 20, 3)
    auto = k[:, 1] / 2.0 ** np.array([44, 30, 22])
    norm = k[:, 2] / 2.0 ** np.array([22, 30, 44])
    pos = get(740, 224, ">i2").reshape(-1, VIEWS, 2) / 128.0
    words = get(964, FRAMES * 22 * 2, ">i2").reshape(-1, FRAMES, 22)[:, :VIEWS, 2:].astype(float)
    out = dict(scan=get(0, 2, ">i2")[:, 0].astype(int), when=when, lat=pos[..., 0], lon=pos[..., 1], edge_zenith=get(738, 2, ">i2")[:, 0] / 128.0, earth=earth)
    for ch in channels:
        i = ORDER.index(ch)
        n, a = norm[:, i], auto[:, i]
        c = n[:, :1] + n[:, 1:2] * words[..., i] + n[:, 2:] * words[..., i] ** 2
        rad = a[:, 2:] + a[:, 1:2] * c + a[:, :1] * c ** 2
        t = planck_inverse(rad, *CONSTANTS[ch])
        t[~earth[:, None] | ~np.isfinite(t) | (t < 150) | (t > 350)] = np.nan
        out[f"t{ch}"] = t
        out[f"counts{ch}"] = words[..., i]
    return out
