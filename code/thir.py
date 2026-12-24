"""Decoder and geometry for Nimbus 7 THIR calibrated located data tapes (NASA GES DISC product THIRN7L1CLDT).

Written from the record tables in NASA's README for the product (J. E. Johnson, revised 29 October 2020).
Container: every record is wrapped in two 4-byte little-endian lengths; a zero length is a tape mark.
Inside a record everything is big-endian.
"""
import datetime as dt
import struct
from dataclasses import dataclass, field

import numpy as np

R_EARTH = 6371.0          # km, sphere used by the file's positions to well within one sample
MISSING = 255
N115, N67, NANCHOR = 368, 184, 92


def records(path):
    raw = open(path, "rb").read()
    pos = 0
    while pos + 4 <= len(raw):
        n = struct.unpack_from("<I", raw, pos)[0]
        if n == 0:
            pos += 4
            continue
        body = raw[pos + 4:pos + 4 + n]
        tail = struct.unpack_from("<I", raw, pos + 4 + n)[0]
        if len(body) != n or tail != n:
            raise ValueError(f"broken record at byte {pos}")
        yield body
        pos += 8 + n


@dataclass
class Orbit:
    path: str
    orbit: int
    start: dt.datetime
    stop: dt.datetime
    lon_ascending: float
    lut67: np.ndarray            # kelvin for each radiance count
    lut115: np.ndarray
    count115: np.ndarray         # (scan, 368) uint8
    count67: np.ndarray          # (scan, 184) uint8
    lat: np.ndarray              # (scan, 92) degrees north, nan where not filled
    lon: np.ndarray              # (scan, 92) degrees east
    seconds: np.ndarray          # (scan,) nadir time, seconds after start
    flags: np.ndarray            # (scan,) uint16
    record: np.ndarray           # (scan,) physical record number
    house: np.ndarray = field(repr=False, default=None)   # (record, 12) housekeeping bytes

    @property
    def t115(self):
        t = self.lut115[self.count115].astype(np.float32)
        t[self.count115 == MISSING] = np.nan
        return t

    @property
    def t67(self):
        t = self.lut67[self.count67].astype(np.float32)
        t[self.count67 == MISSING] = np.nan
        return t

    def when(self, scan):
        return self.start + dt.timedelta(seconds=float(self.seconds[scan]))


def _stamp(y, doy, ms):
    y = y + 1900 if y < 200 else y
    return dt.datetime(y, 1, 1) + dt.timedelta(days=int(doy) - 1, milliseconds=int(ms))


def read(path):
    head, blocks, recno, house = None, [], [], []
    for body in records(path):
        w = np.frombuffer(body, ">u4")
        kind = (int(w[0]) >> 8) & 0x3F
        if kind == 10 and head is None:
            head = body
        elif kind == 11:
            blocks.append(np.frombuffer(body, np.uint8)[4:4 + 9240].reshape(10, 924))
            recno.append(int(w[0]) >> 20)
            house.append(np.frombuffer(body, np.uint8)[9244:9256])
    w = np.frombuffer(head, ">i4")
    lut = np.frombuffer(head, ">i2", count=512, offset=84).astype(np.float32) / 64.0
    b = np.concatenate(blocks)                                # (scan, 924)
    sec = b[:, 0:2].copy().view(">i2")[:, 0].astype(float) / 4.0
    flags = b[:, 2:4].copy().view(">u2")[:, 0]
    g = b[:, 4:].reshape(-1, NANCHOR, 10)
    pos = g[:, :, 0:4].copy().view(">u2").astype(np.int32)    # (scan, 92, 2)
    val = (pos >> 7) + (pos & 127) / 128.0
    bad = (pos[..., 0] == 0xFFFF) | (pos[..., 1] == 0xFFFF) | ((pos[..., 0] == 0) & (pos[..., 1] == 0))
    lat = np.where(bad, np.nan, val[..., 0] - 90.0)
    lon = np.where(bad, np.nan, val[..., 1])
    lat[(lat < -90) | (lat > 90)] = np.nan
    c115 = g[:, :, [4, 6, 7, 9]].reshape(-1, N115)
    c67 = g[:, :, [5, 8]].reshape(-1, N67)
    keep = np.repeat(np.array(recno) > 0, 10)
    return Orbit(str(path), int(w[2]), _stamp(*w[3:6]), _stamp(*w[6:9]), w[16] / 10.0,
                 lut[:256].copy(), lut[256:].copy(), c115[keep], c67[keep], lat[keep], lon[keep],
                 sec[keep], flags[keep], np.repeat(np.array(recno), 10)[keep], np.array(house))


# ---------------------------------------------------------------- geometry on the sphere

def distance_bearing(lat1, lon1, lat2, lon2):
    """Great-circle distance (km) and initial bearing (degrees) from point 1 to point 2."""
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dl = np.radians(np.asarray(lon2) - np.asarray(lon1))
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    d = 2 * R_EARTH * np.arcsin(np.sqrt(np.clip(a, 0, 1)))
    b = np.degrees(np.arctan2(np.sin(dl) * np.cos(p2), np.cos(p1) * np.sin(p2) - np.sin(p1) * np.cos(p2) * np.cos(dl)))
    return d, b % 360


def destination(lat, lon, bearing, dist):
    p, l, b, c = np.radians(lat), np.radians(lon), np.radians(bearing), np.asarray(dist) / R_EARTH
    p2 = np.arcsin(np.sin(p) * np.cos(c) + np.cos(p) * np.sin(c) * np.cos(b))
    l2 = l + np.arctan2(np.sin(b) * np.sin(c) * np.cos(p), np.cos(c) - np.sin(p) * np.sin(p2))
    return np.degrees(p2), np.degrees(l2) % 360


def unit(lat, lon):
    p, l = np.radians(lat), np.radians(lon)
    return np.stack([np.cos(p) * np.cos(l), np.cos(p) * np.sin(l), np.sin(p)], -1)


def latlon(v):
    v = v / np.linalg.norm(v, axis=-1, keepdims=True)
    return np.degrees(np.arcsin(np.clip(v[..., 2], -1, 1))), np.degrees(np.arctan2(v[..., 1], v[..., 0])) % 360
