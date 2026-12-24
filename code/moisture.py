"""Humidity of the cirrus layer in ERA5 (part of Test 1)."""
import datetime as dt

import numpy as np

import era5
import thir

LAYER = (8000.0, 11000.0)      # m
NEAR = 75.0                    # km


def rh_ice(q, t, p_pa):
    """Relative humidity over ice, percent (saturation vapour pressure from Murphy and Koop 2005)."""
    e = q * p_pa / (0.622 + 0.378 * q)
    return 100 * e / np.exp(9.550426 - 5723.265 / t + 3.53068 * np.log(t) - 0.00728332 * t)


def whole_hour(when):
    return (when + dt.timedelta(minutes=30)).replace(minute=0, second=0, microsecond=0)


def metric(lat, lon, hour, z_hour=None):
    """Highest humidity over ice, and highest cloud fraction, between 8 and 11 km within 75 km of a point."""
    t, q, z = era5.field("t", hour), era5.field("q", hour), era5.field("z", z_hour or hour) / 9.80665
    cc = era5.field("cc", hour)
    rh = rh_ice(q, t, era5.P[:, None, None] * 100)
    la, lo = np.meshgrid(era5.LAT, era5.LON, indexing="ij")
    near = thir.distance_bearing(lat, lon, la, lo)[0] <= NEAR
    m = near[None] & (z >= LAYER[0]) & (z <= LAYER[1])
    return float(rh[m].max()), float(cc[m].max()), float(np.median(rh[m]))
