"""Check the places of the THIR samples in another way: from the track of the satellite and the scan angle alone.

    python tools/check_geometry.py

The points straight below the satellite are taken from the file and smoothed. From there every sample is placed by its own scan angle,
in the direction of the scan line. No position at the side of the track is used, only the direction. The result is compared with
scene.positions, which uses the positions that the file holds (the 32 computed ones per line, and all 92 as in our second version).
"""
import pathlib
import sys
import warnings

import numpy as np
from scipy.ndimage import uniform_filter1d

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "code"))

import observe  # noqa: E402
import scene  # noqa: E402
import thir  # noqa: E402

warnings.filterwarnings("ignore", category=RuntimeWarning)
CLOUD_LINE, CLOUD_SAMPLES = 3048, slice(18, 28)
MIDDLE, SAMPLES_PER_TURN = 184, 1062.5


def main():
    o = thir.read(observe.F9992)
    rows = scene.daytime(o)
    la, lo, sec = o.lat[rows], o.lon[rows], o.seconds[rows]
    # the track: a smooth curve through the points straight below
    x = 2 * (sec - sec[0]) / (sec[-1] - sec[0]) - 1
    below = thir.unit(la[:, 46], lo[:, 46])
    smooth = [np.polynomial.chebyshev.chebfit(x, below[:, k], 9) for k in range(3)]
    tla, tlo = thir.latlon(np.stack([np.polynomial.chebyshev.chebval(x, c) for c in smooth], 1))
    # the direction of each scan line, left and right
    side = lambda k: uniform_filter1d(np.degrees(np.unwrap(np.radians(thir.distance_bearing(tla, tlo, la[:, k], lo[:, k])[1]))), 40, mode="nearest")
    left, right = side(7), side(83)
    _, height = scene.file_places(o, rows)
    angle = (scene.places(o, rows) - MIDDLE) * 360 / SAMPLES_PER_TURN
    far = np.radians(scene.ground(np.abs(angle), height)) * thir.R_EARTH
    dla, dlo = thir.destination(tla[:, None], tlo[:, None], np.where(angle < 0, left[:, None], right[:, None]), far)
    line = int(np.where(rows == CLOUD_LINE)[0][0])
    worst = 0.0
    for name, second in (("this work (32 computed positions per line)", False), ("second version (all 92 positions)", True)):
        scene.SECOND = second
        a, c, *_ = scene.positions(o, rows)
        d, b = thir.distance_bearing(dla, dlo, a, c)
        east, north = d * np.sin(np.radians(b)), d * np.cos(np.radians(b))
        print(name)
        for lo_, hi in ((12, 40), (40, 100), (100, 184), (184, 268), (268, 330), (330, 356)):
            q = (slice(30, -30), slice(lo_, hi))
            print(f"   samples {lo_:3} to {hi:3}: {np.nanmedian(east[q]):5.1f} km east (scatter {np.nanstd(east[q]):4.1f}), {np.nanmedian(north[q]):5.1f} km north (scatter {np.nanstd(north[q]):3.1f})")
        at_cloud = np.hypot(east, north)[line, CLOUD_SAMPLES]
        print(f"   at the cloud, line {CLOUD_LINE}: at most {at_cloud.max():.1f} km apart")
        if not second:
            worst = at_cloud.max()
    scene.SECOND = False
    return 0 if worst < 1 else 1


if __name__ == "__main__":
    sys.exit(main())
