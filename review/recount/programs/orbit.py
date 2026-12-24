"""Orbit and viewing geometry: Kepler orbit with secular J2 drift, scan plane, intersection with the ellipsoid.

fit_file_orbit() finds the orbit and pointing that the FILE's own positions imply (nothing external goes in).
"""
import os, sys
import numpy as np
from scipy.optimize import least_squares
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
MU, J2, AE, WE = 398600.44, 1.08263e-3, 6378.137, 7.2921159e-5
FL = 1 / 298.257


def kepler(p, t):
    """p = a, e, inc, raan0 (Earth-fixed at t=0), argp0, M0 ; t in s. Returns Earth-fixed position and inertial-velocity direction."""
    a, e, inc, raan0, argp0, M0 = p
    n = np.sqrt(MU / a ** 3); pp = a * (1 - e * e); k = 1.5 * J2 * (AE / pp) ** 2 * n
    raan = raan0 - (k * np.cos(inc) + WE) * t
    argp = argp0 + k * (2 - 2.5 * np.sin(inc) ** 2) * t
    M = M0 + (n + k * np.sqrt(1 - e * e) * (1 - 1.5 * np.sin(inc) ** 2)) * t
    E = M.copy()
    for _ in range(8): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2)); r = a * (1 - e * np.cos(E)); u = argp + nu
    # first-order short-period J2 terms (standard SGP4 form)
    k2 = 0.5 * J2 * AE ** 2; c2, s2, ci0 = np.cos(2 * u), np.sin(2 * u), np.cos(inc)
    r = r * (1 - 1.5 * k2 * np.sqrt(1 - e * e) / pp ** 2 * (3 * ci0 ** 2 - 1)) + 0.5 * k2 / pp * (1 - ci0 ** 2) * c2
    raan = raan + 1.5 * k2 / pp ** 2 * ci0 * s2; incv = inc + 1.5 * k2 / pp ** 2 * ci0 * np.sin(inc) * c2
    u = u - 0.25 * k2 / pp ** 2 * (7 * ci0 ** 2 - 1) * s2
    cO, sO, ci, si, cu, su = np.cos(raan), np.sin(raan), np.cos(incv), np.sin(incv), np.cos(u), np.sin(u)
    P = np.stack([cO * cu - sO * su * ci, sO * cu + cO * su * ci, su * si], -1)
    Q = np.stack([-cO * su - sO * cu * ci, -sO * su + cO * cu * ci, cu * si], -1)
    vel = Q * (MU / pp) ** .5 * (1 + e * np.cos(nu))[:, None] + P * ((MU / pp) ** .5 * e * np.sin(nu))[:, None]
    return P * r[:, None], vel, u


def geodetic_nadir(r, spherical=False):
    if spherical: return -r / np.linalg.norm(r, axis=-1, keepdims=True)
    lat = np.arctan2(r[..., 2], np.hypot(r[..., 0], r[..., 1])); g = lat.copy(); e2 = FL * (2 - FL)
    for _ in range(6):
        N = AE / np.sqrt(1 - e2 * np.sin(g) ** 2); h = np.hypot(r[..., 0], r[..., 1]) / np.cos(g) - N
        g = np.arctan2(r[..., 2], np.hypot(r[..., 0], r[..., 1]) * (1 - e2 * N / (N + h)))
    lo = np.arctan2(r[..., 1], r[..., 0])
    return -np.stack([np.cos(g) * np.cos(lo), np.cos(g) * np.sin(lo), np.sin(g)], -1)


def look(r, vel, eta, roll=0., pitch=0., yaw=0., spherical_nadir=False, earthrel=False):
    """unit view vectors; eta (rad) grows with time along the scan. x = forward, y = left of track (sample numbers grow towards it), z = up.
    The mirror sweeps from the right-hand side (small sample numbers) to the left-hand side."""
    z = -geodetic_nadir(r, spherical_nadir)
    v = vel - (np.cross(np.array([0, 0, WE]), r) if earthrel else 0)
    x = v - (v * z).sum(-1, keepdims=True) * z; x /= np.linalg.norm(x, axis=-1, keepdims=True)
    y = np.cross(z, x)
    # small rotations of the scan plane
    x1 = x * np.cos(yaw) + y * np.sin(yaw); y1 = -x * np.sin(yaw) + y * np.cos(yaw)
    e = eta + roll
    d = -z * np.cos(e)[..., None] + y1 * np.sin(e)[..., None]
    return d * np.cos(pitch) + x1 * np.sin(pitch)


def hit(r, d, h=0.0, sphere=False):
    """intersection of the ray with the ellipsoid raised by h km. NaN when it misses."""
    a = (6371.0 if sphere else AE) + h; b = (6371.0 if sphere else AE * (1 - FL)) + h
    s = np.array([1 / a, 1 / a, 1 / b]); R, D = r * s, d * s
    A = (D * D).sum(-1); B = (R * D).sum(-1); C = (R * R).sum(-1) - 1; q = B * B - A * C
    t = np.where(q > 0, (-B - np.sqrt(np.maximum(q, 0))) / A, np.nan)
    return r + d * t[..., None]


def to_ll(p, geocentric=False):
    lon = np.degrees(np.arctan2(p[..., 1], p[..., 0])) % 360; rho = np.hypot(p[..., 0], p[..., 1])
    if geocentric: return np.degrees(np.arctan2(p[..., 2], rho)), lon
    e2 = FL * (2 - FL); g = np.arctan2(p[..., 2], rho * (1 - e2)); 
    for _ in range(4):
        N = AE / np.sqrt(1 - e2 * np.sin(g) ** 2); h = rho / np.cos(g) - N; g = np.arctan2(p[..., 2], rho * (1 - e2 * N / (N + h)))
    return np.degrees(g), lon


def enu_km(lat, lon, lat0, lon0):
    return ((lon - lon0 + 180) % 360 - 180) * 111.195 * np.cos(np.radians(lat0)), (lat - lat0) * 111.195
