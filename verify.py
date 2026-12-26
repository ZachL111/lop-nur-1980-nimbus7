#!/usr/bin/env python3
"""Verifier for "A Candidate Nuclear Test Cloud in a Weather Satellite Image of
16 October 1980".

Recomputes the numbers of the paper from the files in data/. It looks up the
sentence for each number in the source of the paper and compares the printed
value with the recomputed one:

  Sections 1, 2  the number of searches, and the records of the explosion
  Section 3      place, temperature and height of the cloud, and the cold
                 patches in the images of 14 to 17 October 1980
  Section 5      Test 1: where the wind carries air from ground zero, and the
                 humidity at our cloud and at natural clouds
                 Test 2: where a natural cloud would have been before the
                 explosion, and what the images show there
                 Test 3: the hits among the imagined tests, with Table 2
                 Tests 4, 5: ozone, and the heights in the records
  Section 6      how the evidence adds up, and what each assumption changes
  Sections 7, 8  other clouds in the image, and the temperature of the air
  Section 4      Table 1, with the results found above

Then it checks the numbers in README.md and the details in data/README.md. That
file also says what the full programs prepared and what cannot be checked here.

Usage:
    python3 -I -B verify.py

Python 3.9 or later with NumPy. Takes a few seconds.
"""
import copy
import csv
import re
from pathlib import Path
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
PAPER, FRONT, NOTES = HERE / "lop-nur-1980-nimbus7.tex", HERE / "README.md", DATA / "README.md"

R = 6371.0                              # km, radius of the Earth
ZERO = (40.719, 89.651)                 # ground zero, degrees north and east (Gupta 1995)
SHOT = 4 * 3600 + 30 * 60 + 29.67       # time of the explosion in seconds after midnight (Gupta 1995)

# The search for cold patches. All limits were fixed before the images of other days were opened.
CELL, REACH = 10, 150                   # km: grid, and radius of the surroundings
EDGE, CORE = 15, 30                     # K colder than the surroundings: every cell, and the coldest one
SMALLEST, LARGEST = 500, 30000          # square km
STRICT, LOOSE = 0.95, 0.80              # share of the ring around a patch that has to be clear
SLOPE = 0.0065                          # K per metre, higher ground is colder
TOP = 9.5                               # km, height for which the places of natural clouds are corrected

ERROR = (22.6, 21.7)                    # km, expected error east and north of air from ground zero at the time of the image
WIND_ERROR = 2.5                        # m/s, expected error of the wind in each direction
DEEP = 60                               # K, a hit of Test 3 must not be as deep as this

passed, failed, outcome = [], [], {}


# ------------------------------------------------------------------------------------------ comparison with the text
def plain(page):
    """The text of a file in one line, without comments, references and line breaks."""
    text = page.read_text(encoding="utf-8")
    if page.suffix == ".tex":
        text = re.sub(r"(?<!\\)%.*", "", text)
        text = re.sub(r"~?\\(cite|ref)\{[^}]*\}", "", text).replace("~", " ")
    return re.sub(r"\s+", " ", text)


TEXT = {page: plain(page) for page in (PAPER, FRONT, NOTES)}
WORDS = {"no": 0, "none": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
         "half as much": 0.5, "nine tenths": 0.9, "one in five": 0.2}


def agrees(printed, value, within):
    """Is this the printed value? Numbers have to agree to half of the last printed digit."""
    if isinstance(value, str):
        return printed == value
    if printed.lower() in WORDS:
        number = WORDS[printed.lower()]
        return abs(value - number) <= (within or (0.05 if number % 1 else 0))
    digits = len(printed.partition(".")[2])
    return abs(value - float(printed.replace(",", ""))) <= (within or 0.5 * 10 ** -digits) + 1e-9


def shown(value, printed=""):
    """The value for the output, with one digit more than the text gives, or two if the first would be a five."""
    if isinstance(value, str):
        return value
    if isinstance(value, (bool, np.bool_)):
        return "yes" if value else "no"
    if isinstance(value, (int, np.integer)):
        return f"{value:,}"
    digits = len(printed.partition(".")[2]) + 1
    return f"{value:,.{digits + (f'{value:.{digits}f}'[-1] == '5')}f}"


def check(label, value, phrase, within=None, page=PAPER):
    """Finds the phrase in the text and compares the numbers that stand in [brackets] here with the recomputed ones. A phrase
    without brackets needs value = True. within: a wider limit for numbers that the text itself calls rough."""
    values = value if isinstance(value, tuple) else (value,)
    printed = re.findall(r"\[(.+?)\]", phrase)
    found = phrase.replace("[", "").replace("]", "") in TEXT[page]
    if printed:
        good = len(printed) == len(values) and all(agrees(p, v, within) for p, v in zip(printed, values))
    else:
        good = bool(value)
    good = good and found
    (passed if good else failed).append(label)
    line = " ".join(shown(v, p) for v, p in zip(values, printed or [""] * len(values)))
    note = "" if good else f"; the text has {printed}" if found else f'; the text does not say "{phrase}"'
    print(f"  [{'PASS' if good else 'FAIL'}] {label}: {line}{note}")


def table(name):
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def column(rows, name):
    return np.array([float(r[name]) for r in rows])


def clock(seconds):
    return f"{int(seconds // 3600):02d}:{int(seconds % 3600 // 60):02d}"


def seconds(text):
    return sum(float(v) * s for v, s in zip(text.split(":"), (3600, 60, 1)))


# ----------------------------------------------------------------------------------------------- places on the globe
def vector(lat, lon):
    p, q = np.radians(lat), np.radians(lon)
    return np.stack([np.cos(p) * np.cos(q), np.cos(p) * np.sin(q), np.sin(p)], -1)


def middle(lat, lon, weight):
    """Weighted mean position."""
    x, y, z = (np.asarray(weight)[:, None] * vector(lat, lon)).sum(0)
    return float(np.degrees(np.arctan2(z, np.hypot(x, y)))), float(np.degrees(np.arctan2(y, x)))


def distance(lat1, lon1, lat2, lon2):
    """Distance in km, and direction from point 1 to point 2 in degrees (0 north, 90 east)."""
    p, q, d = np.radians(lat1), np.radians(lat2), np.radians(np.asarray(lon2) - np.asarray(lon1))
    a = np.sin((q - p) / 2) ** 2 + np.cos(p) * np.cos(q) * np.sin(d / 2) ** 2
    to = np.arctan2(np.sin(d) * np.cos(q), np.cos(p) * np.sin(q) - np.sin(p) * np.cos(q) * np.cos(d))
    return 2 * R * np.arcsin(np.sqrt(np.clip(a, 0, 1))), np.degrees(to) % 360


def east_north(lat1, lon1, lat2, lon2):
    """The same as km to the east and to the north."""
    d, to = distance(lat1, lon1, lat2, lon2)
    return d * np.sin(np.radians(to)), d * np.cos(np.radians(to))


def go(lat, lon, direction, km):
    """The point that lies km kilometres from (lat, lon) in this direction."""
    p, b, c = np.radians(lat), np.radians(direction), np.asarray(km) / R
    q = np.arcsin(np.sin(p) * np.cos(c) + np.cos(p) * np.sin(c) * np.cos(b))
    return np.degrees(q), lon + np.degrees(np.arctan2(np.sin(b) * np.sin(c) * np.cos(p), np.cos(c) - np.sin(p) * np.sin(q)))


def shift(lat, lon, east, north):
    return go(lat, lon, np.degrees(np.arctan2(east, north)), np.hypot(east, north))


def compass(direction):
    names = ("north north-northeast northeast east-northeast east east-southeast southeast south-southeast "
             "south south-southwest southwest west-southwest west west-northwest northwest north-northwest").split()
    return names[int(np.round(direction / 22.5)) % 16]


# ------------------------------------------------------------------------ the 10 km grid and the search for cold patches
# km east and north of 41 N, 93 E on an equal-area map
GRID_X, GRID_Y = np.arange(-1700, 1701, CELL), np.arange(-850, 851, CELL)


def to_xy(lat, lon):
    p, q, p0 = np.radians(lat), np.radians(np.asarray(lon) - 93), np.radians(41)
    k = R * np.sqrt(2 / (1 + np.sin(p0) * np.sin(p) + np.cos(p0) * np.cos(p) * np.cos(q)))
    return k * np.cos(p) * np.sin(q), k * (np.cos(p0) * np.sin(p) - np.sin(p0) * np.cos(p) * np.cos(q))


def from_xy(x, y):
    r, p0 = np.maximum(np.hypot(x, y), 1e-9), np.radians(41)
    c = 2 * np.arcsin(r / (2 * R))
    lat = np.arcsin(np.cos(c) * np.sin(p0) + y * np.sin(c) * np.cos(p0) / r)
    lon = np.arctan2(x * np.sin(c), r * np.cos(p0) * np.cos(c) - y * np.sin(p0) * np.sin(c))
    return np.degrees(lat), 93 + np.degrees(lon)


def nearest(sx, sy, gx, gy, reach=26):
    """For each grid point the number of the nearest sample, or -1 if none lies within reach km."""
    order = np.argsort(sy)
    out, sy = np.full((len(gy), len(gx)), -1), sy[order]
    for j, y in enumerate(gy):
        a, b = np.searchsorted(sy, [y - reach, y + reach])
        if b > a:
            d = (sx[order[a:b]][None] - gx[:, None]) ** 2 + (sy[a:b] - y)[None] ** 2
            k = d.argmin(1)
            near = d[np.arange(len(gx)), k] <= reach ** 2
            out[j, near] = order[a:b][k[near]]
    return out


def surroundings(t):
    """The temperature that four of five cells within 150 km do not exceed. Every second cell of the disc is used."""
    n = REACH // CELL
    disc = [(j, i) for j in range(-n, n + 1) for i in range(-n, n + 1) if i * i + j * j <= n * n and (i + j) % 2 == 0]
    p = np.pad(t, n, constant_values=np.nan)
    near = np.stack([p[n + j:n + j + t.shape[0], n + i:n + i + t.shape[1]] for j, i in disc]).astype(np.float32)
    near = np.sort(near, axis=0)
    seen = np.isfinite(near).sum(0)
    k = np.clip(np.round((seen - 1) * 0.8).astype(int), 0, None)
    return np.where(seen >= 0.5 * len(disc), np.take_along_axis(near, k[None], 0)[0], np.nan)


def grow(m, times):
    """Adds all neighbours of a set of cells, corners included."""
    for _ in range(times):
        p, (h, w) = np.pad(m, 1), m.shape
        m = np.any([p[1 + j:1 + j + h, 1 + i:1 + i + w] for j in (-1, 0, 1) for i in (-1, 0, 1)], axis=0)
    return m


def groups(m):
    """The connected groups of a set of cells, corners included."""
    left, out = m.copy(), []
    while left.any():
        one = np.zeros(m.shape, bool)
        one[tuple(np.argwhere(left)[0])] = True
        while True:
            more = grow(one, 1) & left
            if (more == one).all():
                break
            one = more
        left &= ~one
        out.append(one)
    return out


class View:
    """One infrared image on the grid: temperature, contrast to the surroundings, slant and direction of the view."""

    def __init__(self, samples, gx, gy, ground):
        t, lat, lon, slant, direction = samples
        ok = np.isfinite(t) & np.isfinite(lat) & (slant <= 75)
        k = nearest(*to_xy(lat[ok], lon[ok]), gx, gy)
        on_grid = lambda a: np.where(k >= 0, a[ok][k], np.nan)
        self.x, self.y = np.meshgrid(gx, gy)
        self.lat, self.lon = from_xy(self.x, self.y)
        self.t, self.slant, self.direction = on_grid(t), on_grid(slant), on_grid(direction)
        self.line = on_grid(np.repeat(np.arange(len(lat))[:, None], lat.shape[1], 1))
        level = self.t + SLOPE * ground
        self.contrast = surroundings(level) - level

    def patches(self):
        """All cold patches by the rule of Section 3.2, the deepest first."""
        out = []
        for m in groups(np.nan_to_num(self.contrast, nan=-99) >= EDGE):
            area = m.sum() * CELL ** 2
            if not SMALLEST <= area <= LARGEST or self.contrast[m].max() < CORE or len(np.unique(self.line[m])) < 3:
                continue
            ring, w = grow(m, 6) & ~grow(m, 2), self.contrast[m] / self.contrast[m].sum()
            j, i = np.unravel_index(np.hypot(self.x - (self.x[m] * w).sum(), self.y - (self.y[m] * w).sum()).argmin(), m.shape)
            core = np.unravel_index(np.argmax(np.where(m, self.contrast, -99)), m.shape)
            lat, lon = self.lat[j, i], self.lon[j, i]
            out.append(SimpleNamespace(
                km2=int(area), depth=float(self.contrast[core]), clear=float((self.contrast[ring] < 10).mean()), cells=m,
                seen_at=(lat, lon), place=go(lat, lon, self.direction[core], TOP * np.tan(np.radians(self.slant[core])))))
        return sorted(out, key=lambda p: -p.depth)


def unpack(f, key, scale):
    """Whole numbers of a file as values. The lowest possible number means that there is none."""
    a = f[key]
    return np.where(a == np.iinfo(a.dtype).min, np.nan, a / scale)


def nimbus7(f, name):
    """The samples of one image of Nimbus 7, and the same image on the grid."""
    scales = ("kelvin64", 64), ("lat", 1e4), ("lon", 1e4), ("zenith", 100), ("azimuth", 50)
    samples = [unpack(f, f"{name}/{k}", s) for k, s in scales]
    return samples, View(samples, *(f[f"{name}/{k}"].astype(float) for k in ("x_km", "y_km", "ground_m")))


# ---------------------------------------------------------------------------------------------------------- the air
class Air:
    """ERA5 at the seven hours from 01 to 07, linear in place, height and time."""

    def __init__(self):
        f = np.load(DATA / "era5_air.npz")
        self.lat, self.lon, self.height = f["lat"], f["lon"], f["height_m"].astype(float)
        self.hours = 1, 7
        self.wind = [f["east_cm_s"] / 100, f["north_cm_s"] / 100, f["up_mm_s"] / 1000]
        self.column_km, self.column_k = f["column_height_m"] / 1000, f["column_kelvin"]          # above the cloud at 07

    def at(self, lat, lon, height, time):
        """Wind to the east, to the north and upward in m/s."""
        y = np.clip((lat - self.lat[0]) / 0.25, 0, len(self.lat) - 1.001)
        x = np.clip((lon - self.lon[0]) / 0.25, 0, len(self.lon) - 1.001)
        j, i, n = y.astype(int), x.astype(int), np.arange(len(lat))
        corners = [(j + a, i + b, np.abs(1 - a - (y - j)) * np.abs(1 - b - (x - i))) for a in (0, 1) for b in (0, 1)]
        hour = np.clip(time / 3600, *self.hours)                                    # before and after these the wind stays as it is
        z = self.height[int(np.round(hour)) - 1]
        z = sum(w * z[:, a, b] for a, b, w in corners)
        k = np.clip((z < height).sum(0) - 1, 0, len(z) - 2)
        up = np.clip((height - z[k, n]) / (z[k + 1, n] - z[k, n]), 0, 1)
        h = min(int(hour) - 1, 5)
        times, levels = ((h, 2 + h - hour), (h + 1, hour - 1 - h)), ((k, 1 - up), (k + 1, up))
        return [sum(p * q * w * v[a, b, c, d] for a, p in times for b, q in levels for c, d, w in corners) for v in self.wind]

    def carry(self, lat, lon, km, start, stop, step=300, vertical=True, error=(0, 0)):
        """Follows air from one time to another, forward or backward (midpoint rule). Heights in km."""
        lat, lon, h, now = np.array(lat, float), np.array(lon, float), np.array(km, float) * 1000, float(start)

        def rate(a, b, c, time):
            east, north, up = self.at(a, b, c, time)
            return (north + error[1]) / 111200, (east + error[0]) / (111200 * np.cos(np.radians(a))), up * vertical

        while abs(stop - now) > 1e-6:
            d = float(np.clip(stop - now, -step, step))
            k = rate(lat, lon, h, now)
            k = rate(lat + k[0] * d / 2, lon + k[1] * d / 2, h + k[2] * d / 2, now + d / 2)
            lat, lon, h, now = lat + k[0] * d, lon + k[1] * d, h + k[2] * d, now + d
        return lat, lon, h / 1000

    def from_zero(self, km, stop, after=300, vertical=True):
        """The same for air that starts above ground zero, five minutes after the explosion."""
        return self.carry(np.full(len(km), ZERO[0]), np.full(len(km), ZERO[1]), km, SHOT + after, stop, vertical=vertical)


def cell(lat, lon):
    x, y = to_xy(lat, lon)
    return (np.clip(np.round((y - GRID_Y[0]) / CELL).astype(int), 0, len(GRID_Y) - 1),
            np.clip(np.round((x - GRID_X[0]) / CELL).astype(int), 0, len(GRID_X) - 1))


def smallest_area(lat, lon, share):
    """The smallest set of grid cells that holds this share of the points, after smoothing their density by one cell."""
    x, y = to_xy(lat, lon)
    edges = lambda g: np.append(g - CELL / 2, g[-1] + CELL / 2)
    density = np.histogram2d(y, x, bins=[edges(GRID_Y), edges(GRID_X)])[0]
    w = np.exp(-np.arange(-4, 5) ** 2 / 2)
    for _ in range(2):
        density = np.apply_along_axis(np.convolve, 0, density, w / w.sum(), "same").T
    order = np.argsort(density, axis=None)[::-1]
    m = np.zeros(density.size, bool)
    m[order[:np.searchsorted(np.cumsum(density.ravel()[order]) / density.sum(), share) + 1]] = True
    return m.reshape(density.shape)


def as_seen(view, lat, lon, km):
    """Where a slanted view shows things that are km high at these places."""
    x, y = to_xy(lat, lon)
    j, i = np.round((y - view.y[0, 0]) / CELL).astype(int), np.round((x - view.x[0, 0]) / CELL).astype(int)
    h, w = view.slant.shape
    inside = (j >= 0) & (j < h) & (i >= 0) & (i < w)
    there = lambda a: np.where(inside, np.nan_to_num(a[np.clip(j, 0, h - 1), np.clip(i, 0, w - 1)]), 0)
    return go(lat, lon, there(view.direction) + 180, km * np.tan(np.radians(there(view.slant))))


# -------------------------------------------------------------------------------------------------------- statistics
def beta_limit(hits, trials, share=0.95):
    """The rate below which this share of the beta curve (hits + 1, trials - hits) lies."""
    p = np.linspace(0, 1, 2000001)[1:-1]
    log = hits * np.log(p) + (trials - hits - 1) * np.log1p(-p)
    c = np.cumsum(np.exp(log - log.max()))
    return float(p[np.searchsorted(c / c[-1], share)])


def whole_days(day, hit, levels, seed):
    """The range of the share of hits if whole days are drawn again and again, because neighbouring tests show the same sky."""
    days, which = np.unique(day, return_inverse=True)
    h, n = np.bincount(which, hit.astype(float)), np.bincount(which).astype(float)
    pick = np.random.default_rng(seed).integers(0, len(days), (10000, len(days)))
    return np.percentile(h[pick].sum(1) / n[pick].sum(1), levels)


def upper_limit(day, hit):
    """The largest rate that still fits in 19 of 20 cases, by the less favourable of two ways: drawing whole days,
    or counting every two imagined tests as one."""
    return max(float(whole_days(day, hit, 95, 3)), beta_limit(hit.sum() / 2, len(hit) / 2))


# ========================================================================================================= sections
def sections_1_and_2():
    print("Sections 1 and 2: searches, and the records of the explosion")
    searches = table("searches.csv")
    count = lambda q: sum(int(r["last"]) - int(r["first"]) + 1 for r in q)
    check("searches for an earlier report", count(searches), "in about [300] searches of the web", within=20)
    check("most of them in English", count([r for r in searches if r["language"].startswith("EN")]) > count(searches) / 2,
          "most of them in English")
    bursts, records = table("air_bursts.csv"), table("records.csv")
    record = lambda start: next(r for r in records if r["source"].startswith(start))
    ours = next(b for b in bursts if b["date"] == "1980-10-16")
    check("time and place of the explosion", (ours["time_utc"], float(ours["lat"]), float(ours["lon"])),
          "of Gupta, [04:30:29.67] at [40.719] N, [89.651] E")
    km, to = distance(*ZERO, *(float(record("ISC")[k]) for k in ("lat", "lon")))
    check("place of the International Seismological Centre", (km, compass(to)), "has it [72] km farther [northeast]")
    low, high = (float(record("UPI, Washington")[k]) for k in ("lowest_km", "highest_km"))
    check("main cloud by UPI, feet and km", (low / 0.0003048, high / 0.0003048, low, high),
          "at [30,000] to [40,000] feet, or [9.1] to [12.2] km")
    check("the same in Table 1", (low, high), "main cloud at [9.1] to [12.2] km in one story")
    outcome["5. Records of the time"] = "passed" if low <= 12 and high >= 8 else "failed"
    check("highest aircraft samples over America, km", float(record("Leifer")["highest_km"]),
          "Aircraft later met fresh debris over America up to [19.2] km")


def find_the_cloud(images):
    """The samples of the cloud, its middle, and the way the satellite looked at it."""
    name = "1980-10-16_0634"
    samples, view = nimbus7(images, name)
    t, lat, lon, slant, direction = samples
    near = distance(*ZERO, images[f"{name}/lat_in_file"] / 1e4, images[f"{name}/lon_in_file"] / 1e4)[0] < 300
    coldest = np.unravel_index(np.argmin(np.where(near, t, 999)), t.shape)
    body = next(m for m in groups(near & (t < 285)) if m[coldest])
    w = np.median(t[near & (t >= 285)]) - t[body]
    centre = middle(lat[body], lon[body], w)
    slant, direction = np.average(slant[body], weights=w), np.average(direction[body], weights=w)
    per_km = np.tan(np.radians(slant))
    return SimpleNamespace(
        time=float(images[f"{name}/seconds"][coldest[0]]), coldest=t[coldest], body=body, samples=samples, view=view,
        patch=view.patches()[0], centre=centre, slant=slant, direction=direction, per_km=per_km,
        place=lambda km: go(*centre, direction, km * per_km))                # true place if the top is km kilometres high


def section_3_1(cloud, air):
    print("Section 3.1: place, temperature and height of the cloud")
    after, place, ours = cloud.time - SHOT, cloud.place(10.5), cloud.patch
    km, to = distance(*ZERO, *place)
    check("time of the image", clock(cloud.time), "The second, at [06:34], shows a small")
    check("hours and minutes after the explosion", (int(after // 3600), after % 3600 / 60),
          "[2] hours [4] minutes after the explosion")
    earlier, later = table("nimbus7_passes.csv")
    first = cloud.time - seconds(later["crosses_65_north_utc"]) + seconds(earlier["crosses_65_north_utc"])
    gap = clock(seconds(earlier["gap_from_utc"])), clock(seconds(earlier["gap_to_utc"]))
    check("first pass, minutes after the explosion, and the gap", ((first - SHOT) / 60, *gap),
          "[20] minutes after the explosion, is lost in a gap of the file from [04:08] to [04:54]")
    check("the first pass lies in the gap", gap[0] < clock(first) < gap[1], "is lost in a gap of the file")
    check("distance from ground zero and contrast", (km, ours.depth),
          "shows a cloud [154] km from ground zero, [73] K colder than the desert")
    check("area and contrast", (ours.km2, ours.depth), "a cloud of [6,500] square kilometres, [73] K colder than its surroundings")
    check("distance and direction", (km, compass(to)), "it stood [154] km [east-southeast] of ground zero")
    nadir = np.arcsin(R / (R + 955) * np.sin(np.radians(cloud.slant)))                # the satellite flies 955 km high,
    wide = 0.007 * R * np.sin(np.radians(cloud.slant) - nadir) / np.sin(nadir)        # and one sample is 0.007 radian wide
    check("slant of the view, size of a sample", (cloud.slant, wide, wide / np.cos(np.radians(cloud.slant))),
          "[70] degrees from the vertical, where one sample covers about [14] by [43] km")
    check("shift by the slanted view, km per km, and its direction", (cloud.per_km, compass(cloud.direction + 180)),
          "here [2.8] km to the [east] per km of height")
    check("the shift for a top at 10.5 km", 10.5 * cloud.per_km, "which the slanted view shows [30] km farther east")
    check("place of the middle", place, "the cloud's middle was at [40.22] N, [91.35] E")
    check("the dot in Figure 1", place[::-1], "coordinates {([91.345],[40.217])}; \\node")
    check("the ring in Figure 2a", place[::-1], "coordinates {([91.345],[40.217])}; \\end{axis}")
    check("coldest sample", cloud.coldest, "The coldest sample reads [229.5] K")
    trial, kelvin = table("artificial_clouds.csv"), np.arange(196, 240.05, 0.1)
    reading = lambda k: np.interp(kelvin, column(trial, "true_kelvin"), column(trial, f"reading_{k}"))
    check("temperature by both channels, from their reading of 217.2 K",
          tuple(kelvin[np.argmax(reading(k) >= 217.2)] for k in ("middle", "high", "low")),
          "gives [219] K for ours. Two thirds of the cases lie between [204] and [224] K")
    at = lambda km: np.interp(km, air.column_km, air.column_k)
    above = at(np.arange(10.5, 20.01, 0.1))
    check("air there at 10.5 km, warmest and coldest from there to 20 km", (at(10.5), above.max(), above.min()),
          "has [219] K at 10.5 km and stays between [219] and [210] K up to about 20 km")
    low = air.column_km < 12
    check("height where this air has 229 K", np.interp(-229.3, -air.column_k[low], air.column_km[low]),
          "at least about [9] km high")
    places = {r["version"]: (float(r["lat"]), float(r["lon"])) for r in table("cloud_places.csv")}
    check("place found by the separate session, km from ours",
          distance(*places["used, top at 10 km"], *places["separate session, top at 10 km"])[0],
          "puts the cloud [6] km from our place")
    check("largest error of the earlier positions, km", max(distance(*cloud.centre, *places[k])[0] for k in ("first", "second")),
          "our first two positions, up to [34] km away")


def section_3_2(cloud, images):
    print("Section 3.2: cold patches, and the days around the test")
    ours = cloud.patch
    check("grid and surroundings, km", (CELL, REACH),
          "On a grid of [10] km it compares each cell with the clear surroundings within [150] km")
    check("limits of a patch", (EDGE, CORE, SMALLEST, LARGEST),
          "at least [15] K colder than these, with a core at least [30] K colder and an area of [500] to [30,000] "
          "square kilometres")
    check("limits of isolation", (100 * STRICT, 100 * LOOSE),
          "if [95] of 100 parts of a ring 20 to 60 km around it are clear, and loosely from [80] on")
    check("our cloud", (ours.km2, ours.depth),
          "Our cloud covers [6,500] square kilometres with a core [73] K colder than its surroundings")
    check("its ring is clear", ours.clear == 1, "the whole ring is clear")
    calm = []
    for day in ("1980-10-14_0414", "1980-10-14_0556", "1980-10-17_0509"):
        view = nimbus7(images, day)[1]
        calm.append(np.nanmax(view.contrast[distance(*ours.seen_at, view.lat, view.lon)[0] < 100]))
    check("no cold cell within 100 km on the 14th and 17th", max(calm) < 10, "On 14 and 17 October the place was clear")
    early, late = (nimbus7(images, day)[1].patches() for day in ("1980-10-15_0432", "1980-10-15_0615"))
    check("15 October, 04:32, nearest patch to ground zero, km", min(distance(*ZERO, *p.place)[0] for p in early),
          "At 04:32 one lay [56] km from ground zero")
    p = min(late, key=lambda p: distance(*ours.place, *p.place)[0])
    check("06:15, nearest patch to the place of our cloud, km", distance(*ours.place, *p.place)[0],
          "At 06:15 one lay [29] km from where our cloud was a day later")
    check("its area, contrast, contrast against ours, clear part of its ring", (p.km2, p.depth, p.depth / ours.depth, p.clear),
          "It covered [5,000] square kilometres, stood out by [35] K, [half as much] as ours, "
          "and [nine tenths] of its ring were clear")
    third = max(late, key=lambda p: p.clear)
    km, to = distance(*ZERO, *third.place)
    check("a third one is strictly isolated", third.clear >= STRICT, "A third was strictly isolated like ours")
    check("its contrast, area, distance and direction", (third.depth, third.km2, km, compass(to)),
          "with [44] K and [7,700] square kilometres, but [200] km [north-northeast] of ground zero")
    return p


def test_1_wind(cloud, air):
    print("Section 5.1: the wind (Test 1)")
    km = np.arange(3, 18.01, 0.5)
    lat, lon, top = air.from_zero(km, cloud.time)
    east, north = east_north(*cloud.place(top), lat, lon)
    away, off = np.hypot(east, north), np.hypot(east / ERROR[0], north / ERROR[1])
    at = {h: k for k, h in enumerate(km)}
    best = min((h for h in km if 8 <= h <= 11), key=lambda h: off[at[h]])
    outcome["1. Wind"] = "passed" if off[at[best]] <= 2 else "failed"
    check("heights, km", (km[0], km[-1]), "at every half kilometre from [3] to [18] km")
    check("one expected error, mean of both directions, km", np.mean(ERROR),
          "within 2 expected errors of the cloud, each about [22] km")
    check("best height from 8 to 11 km, its distance and errors", (best, away[at[best]], off[at[best]]),
          "Air from [11] km ends [34] km from it, at [1.5] errors")
    check("the same in Table 1", (best, away[at[best]]), "air from [11] km ends [34] km from the cloud")
    check("errors for 10.5 and 9.5 km", (off[at[10.5]], off[at[9.5]]),
          "just misses, at [2.1], and air from 9.5 km clearly, at [3.1]")
    fits = [h for h in km if h > 11 and off[at[h]] <= 2]
    k = next(k for k in range(len(fits)) if fits[k + 1] - fits[k] > 0.6)
    check("heights above 11 km that fit", (fits[0], fits[k], fits[k + 1], fits[-1]),
          "air from [11.5] to [12.5] and from [14.5] to [18] km fits as well")
    check("best height of all, and its errors", (km[off.argmin()], off.min()),
          "Of all heights [17.5] km fits best, at [0.3] expected errors", page=NOTES)
    drawn = table("drift_by_height.csv")
    wrong = lambda **columns: max(np.abs(column(drawn, name) - values).max() for name, values in columns.items())
    same = (wrong(start_km=km, distance_km=away, east_of_cloud_km=east, north_of_cloud_km=north) < 0.1
            and wrong(end_km=top, lat=lat, lon=lon, distance_in_expected_errors=off) < 0.01)
    check("the points of Figure 2b", same, "b: where air from ground zero is at 06:34")
    check("the ellipse of Figure 2b, km", (2 * ERROR[0], 2 * ERROR[1]), "x radius=[45.2], y radius=[43.4]")


def test_1_humidity():
    print("Section 5.1: the humidity (Test 1)")
    samples, own = table("humidity_samples.csv"), column(table("humidity_at_the_cloud.csv"), "humidity_over_ice")
    cloudy, clear = ([r for r in samples if r["kind"] == k] for k in ("natural cloud", "clear day"))
    wet, wet_clear, depth = column(cloudy, "humidity_over_ice"), column(clear, "humidity_over_ice"), column(cloudy, "colder_k")
    limit, here, path = np.percentile(wet, 20), own[0], own[1:]
    share = lambda part: (part.sum() + 0.5) / (len(part) + 1)
    dry, moist = share(wet_clear < limit) / share(wet < limit), share(wet_clear >= limit) / share(wet >= limit)
    outcome["1. Humidity"] = "passed" if own.max() < limit else "unclear"
    check("natural clouds", len(cloudy), "For [484] natural clouds in the images of Test 3")
    check("part of them below the limit, limit", (np.mean(wet < limit), limit), "[One in five] has less than [0.74] of saturation")
    check("humidity at our cloud, and highest along its path", (here, path.max()),
          "At our cloud ERA5 has [0.60], and along its path never more than [0.68]")
    check("the same in Table 1", (own.max(), limit), "at most [0.68] of saturation, limit [0.74]")
    check("dry air on clear days against natural clouds", dry,
          "Such air is [2.5] times as common on clear days as at natural clouds")
    drier = wet <= here
    check("natural clouds in drier air, deep ones among them, all deep ones",
          (int(drier.sum()), int((drier & (depth >= 50)).sum()), int((depth >= 50).sum())),
          "[66] stood in air that was drier still, among them [10] of the [81] that were at least 50 K colder")
    return SimpleNamespace(dry=dry, moist=moist, limit=limit, clouds=cloudy)


def humidity_at(clouds, day, contrast):
    """Humidity and cloud cover of ERA5 at the natural cloud of this day with this contrast."""
    r = next(r for r in clouds if r["hour_utc"][:10] == day and abs(float(r["colder_k"]) - contrast) < 0.06)
    return float(r["humidity_over_ice"]), float(r["era5_cloud_cover"])


def test_1_strip(cloud, air, images):
    print("Section 5.1: the strip beyond ground zero (Test 1)")
    back = distance(*cloud.centre, *ZERO)[1]                                       # direction from the cloud to ground zero

    def colder(samples, ground, first, last):
        """How much colder than its sides the strip is, between two distances from ground zero on the side away from the cloud."""
        t, lat, lon = samples[:3]
        d, to = distance(*ZERO, lat, lon)
        along, across = d * np.cos(np.radians(to - back)), np.abs(d * np.sin(np.radians(to - back)))
        level, part = t + SLOPE * (ground - 800), (along >= first) & (along <= last)
        return np.nanmean(level[part & (across > 28) & (across < 65)]) - np.nanmean(level[part & (across < 13)])

    ours = [colder(cloud.samples, unpack(images, "1980-10-16_0634/ground_m_of_sample", 1), *part)
            for part in ((20, 40), (-50, -10), (-10, 20), (40, 60))]
    check("strip against its sides, K", ours[0], "A faint strip, [1.6] K cooler than its sides")
    check("it is there from the cloud to 40 km beyond ground zero, but not farther", min(ours[:3]) > 1 > ours[3],
          "runs from the cloud over ground zero and 20 to 40 km beyond it")
    far_end, near = [], []
    for name in ("1980-10-14_0414", "1980-10-14_0556", "1980-10-17_0509"):         # the ground here is that of the grid cell
        samples = nimbus7(images, name)[0]
        x, y = to_xy(*np.nan_to_num(samples[1:3]))
        gx, gy, ground = (images[f"{name}/{k}"].astype(float) for k in ("x_km", "y_km", "ground_m"))
        j, i = (np.clip(np.round((v - g[0]) / CELL), 0, len(g) - 1).astype(int) for v, g in ((y, gy), (x, gx)))
        far_end.append(colder(samples, ground[j, i], 20, 40))
        near.append(colder(samples, ground[j, i], -50, -10))
    check("its far end on 14 and 17 October, K", max(far_end) < 0.5, "Its far end is not there on 14 and 17 October")
    check("its near part, 10 to 50 km from ground zero, on the 16th and on the 14th and 17th, K", (ours[1], min(near), max(near)),
          "is [3.0] K cooler than its sides on the 16th, but [1.1] to [2.5] K cooler on the 14th and 17th too", page=NOTES)
    others = [r for r in table("strip_on_other_days.csv") if r["time_utc"][:10] != "1980-10-16"
              and float(r["middle_k"]) - float(r["coldest_twentieth_k"]) < 8]
    strong = [r for r in others if float(r["strip_colder_k"]) >= ours[0]]
    check("other clear images that show one as strong, and their number", (len(strong), len(others)),
          "only [2] of [83] other clear images show one as strong")
    view = next(float(r["view_deg"]) for r in table("strip_on_other_days.csv") if r["time_utc"][:10] == "1980-10-16")
    steep = [r for r in others if float(r["view_deg"]) > 60]
    check("clear images seen more than 60 degrees from the vertical", len(steep),
          "both among the [21] seen more than 60 degrees from the vertical")
    check("both strong ones are among them, and ours was seen like this", all(r in steep for r in strong) and view > 60,
          "more than 60 degrees from the vertical, as ours was")
    # 20,000 pieces of low debris, from the ground (0.85 km) to 5 km, with the expected errors, as the slanted view shows them
    rng, low = np.random.default_rng(1105), 0.846
    h, levels = rng.uniform(low, 5, 20000), np.arange(low, 5.001, 0.1)
    e, n = east_north(*ZERO, *air.from_zero(levels, cloud.time, vertical=False)[:2])
    seen_to = np.radians(cloud.direction + 180)
    east = np.interp(h, levels, e) + h * cloud.per_km * np.sin(seen_to) + rng.normal(0, ERROR[0], len(h))
    north = np.interp(h, levels, n) + h * cloud.per_km * np.cos(seen_to) + rng.normal(0, ERROR[1], len(h))
    s, c = np.sin(np.radians(294)), np.cos(np.radians(294))                        # the strip points to 294 degrees
    there = np.mean((east * s + north * c >= 20) & (np.abs(east * c - north * s) <= 25))
    factor = 1 if there >= 0.10 else 0.25 if there < 0.025 else 0.6
    check("low debris that the wind of ERA5 brings there, parts of 1,000", 1000 * there,
          "only [93] of 1,000 parts of the low debris would appear there", within=3)
    check("factor by the rule", factor, "This counts against the claim by a factor of [0.6]")
    return factor


def followed_back(cloud, air, low=7, high=12, count=40000):
    """Where a natural cloud at the place of ours would have come from: points around it, with the errors of the image and
    of the wind, followed backward through ERA5. Their places at every quarter of an hour."""
    rng = np.random.default_rng(290)
    h = rng.uniform(low, high, count)
    lat, lon = shift(*cloud.place(h), rng.normal(0, np.hypot(25, 8), count), rng.normal(0, np.hypot(25, 5), count))
    error = rng.normal(0, WIND_ERROR, count), rng.normal(0, WIND_ERROR, count)
    now, out = cloud.time, {}
    while now > 1.25 * 3600:
        to = 900 * np.ceil(now / 900 - 1)
        lat, lon, h = air.carry(lat, lon, h, now, to, step=900, error=error)
        now = to
        out[now / 3600] = lat, lon, h
    return out


def test_2_images(cloud, air):
    print("Section 5.2: images before the explosion (Test 2)")
    f = np.load(DATA / "noaa6_images.npz")
    gx, gy = f["x_km"].astype(float), f["y_km"].astype(float)
    box = np.ix_(((gy - GRID_Y[0]) // CELL).astype(int), ((gx - GRID_X[0]) // CELL).astype(int))
    samples = [unpack(f, k, s) for k, s in (("kelvin100", 100), ("lat", 1e4), ("lon", 1e4), ("zenith", 100))]

    def picture(lat, lon):
        view = View([samples[0], lat, lon, samples[3], np.zeros(lat.shape)], gx, gy, f["ground_m"].astype(float))
        view.direction = unpack(f, "azimuth", 50)
        return view

    view, points = picture(*samples[1:3]), followed_back(cloud, air)
    here = smallest_area(*as_seen(view, *points[3.0]), 0.95)[box]                  # these cells hold 19 of 20 points
    minutes = (SHOT - np.median(f["seconds"][view.line[here].astype(int)])) / 60
    before = (cloud.time - SHOT) / 3600 + minutes / 60
    x, y = to_xy(*samples[1:3])
    j, i = np.round((y - gy[0]) / CELL), np.round((x - gx[0]) / CELL)
    ok = (j >= 0) & (j < len(gy)) & (i >= 0) & (i < len(gx))
    inside = samples[0][ok][here[j[ok].astype(int), i[ok].astype(int)]]
    cold = lambda v: [m for m in groups(np.nan_to_num(v.contrast, nan=-99) >= EDGE)
                      if m.sum() * CELL ** 2 >= SMALLEST and v.contrast[m].max() >= CORE]
    clouds = cold(view)
    seen, touched = np.isfinite(view.t[here]).mean(), [m for m in clouds if (m & here).any()]
    outcome["2. NOAA-6, original"] = "passed" if seen >= 0.8 and not touched else "unclear"
    check("minutes before the explosion", minutes, "An image from [93] minutes before the explosion shows no cold cloud upwind")
    check("hours before our image", before, "there is none from the [3.6] hours before ours")
    check("size of the area, square km", CELL ** 2 * int(here.sum()), "shows this whole area, [57,500] square kilometres")
    check("all of it is seen, and no cold patch is in it", seen == 1 and not touched, "and no cold cloud in it")
    check("coldest sample, greatest contrast, contrast of our cloud", (inside.min(), view.contrast[here].max(), cloud.patch.depth),
          "The coldest sample reads [277] K, and the greatest contrast is [9] K, against [73] K for ours")
    closest, h = [], np.arange(7, 12.01, 0.5)
    for m in clouds:                                                               # these lie outside the area: carry them forward
        w = view.contrast[m] / view.contrast[m].sum()
        lat, lon = (view.lat[m] * w).sum(), (view.lon[m] * w).sum()
        core = np.unravel_index(np.hypot(view.lat - lat, view.lon - lon).argmin(), m.shape)
        lat, lon = go(lat, lon, view.direction[core], h * np.tan(np.radians(view.slant[core])))
        lat, lon, _ = air.carry(lat, lon, h, SHOT - 60 * minutes, cloud.time)
        closest.append(distance(*cloud.place(h), lat, lon)[0].min())
    check("a natural cloud elsewhere is as cold as ours", min(np.nanmin(view.t[m]) for m in clouds) <= cloud.coldest,
          "one of them as cold as ours")
    check("closest that the wind brings one of them to our cloud, km", min(closest),
          "would have brought none closer than [284] km to our cloud")

    outline = table("search_area.csv")                                             # is a cell inside or outside of the line?
    x, y = to_xy(column(outline, "lat"), column(outline, "lon"))
    odd = np.zeros(here.shape, bool)
    for x1, y1, x2, y2 in zip(x, y, np.roll(x, -1), np.roll(y, -1)):
        if y1 != y2:
            odd ^= ((y1 > view.y) != (y2 > view.y)) & (view.x < x1 + (view.y - y1) * (x2 - x1) / (y2 - y1))
    check("the line in Figure 2a encloses this area", (odd == here).all(),
          "The line encloses the area where a natural cloud would have been")

    shares, all_clear, clear_paths = [], [], np.zeros(len(points[3.0][0]), bool)
    for name, hour in (("0117", 1.25), ("0257", 3.0)):                             # the public record of both passes
        q = {k: unpack(f, f"public_{name}_{k}", s) for k, s in
             (("kelvin100", 100), ("contrast100", 100), ("usual_clear_kelvin100", 100), ("zenith", 100), ("azimuth", 50))}
        lat, lon = as_seen(SimpleNamespace(x=view.x, y=view.y, slant=q["zenith"], direction=q["azimuth"]), *points[hour])
        part = smallest_area(lat, lon, 0.95)[box]
        clear = (q["contrast100"] < EDGE) & (q["usual_clear_kelvin100"] - q["kelvin100"] < EDGE)
        shares.append(100 * clear[part].mean())
        all_clear.append((clear == np.isfinite(q["kelvin100"]))[part].all())
        on_map = np.zeros((len(GRID_Y), len(GRID_X)), bool)
        on_map[box] = clear
        clear_paths |= on_map[cell(lat, lon)]
    outcome["2. NOAA-6, version 7 of it"] = "passed" if shares[1] >= 80 else "unclear"
    check("public record, times of the passes", tuple(clock(3600 * float(f[f"public_{n}_hour"])) for n in ("0117", "0257")),
          "The satellite NOAA-6 passed at [01:17] and [02:57]")
    check("parts of 100 of the area that it shows", tuple(shares),
          "[24] of 100 parts of the area of the first pass and [74] of the second")
    check("all that is seen is clear", all(all_clear), "of the second, all clear")
    check("the same in Table 1", shares[1], "[74] of 100 parts of the area seen, all clear")
    return SimpleNamespace(hours=before, view=view, clouds=clouds, closest=closest, here=here, inside=inside, box=box,
                           samples=samples, picture=picture, cold=cold, clear_paths=clear_paths.mean(), file=f)


def test_2_sounder():
    print("Section 5.2: the sounder HIRS (Test 2)")
    views, limits, results = table("noaa6_sounder.csv"), {}, {}
    for rule in ("as_written", "corrected"):
        for time in ("01:17", "02:57"):
            q = [r for r in views if r["pass_utc"] == time]
            colder, shows = column(q, "colder_than_surroundings_k"), float(q[0][f"cloud_would_show_k_{rule}"])
            limits[rule, time] = shows * 30 / 73                                   # a cold patch, and 45/73 for one similar to ours
            similar, weak = (colder >= shows * 45 / 73).any(), (colder >= shows * 30 / 73).any()
            seen = float(q[0][f"area_seen_{rule}"])
            results[rule, time] = "failed" if similar else "unclear" if weak or seen < 0.8 else "passed"
    kelvin = np.array([float(r["kelvin"]) for r in views if r["pass_utc"] == "02:57"
                       and float(r["colder_than_surroundings_k"]) >= limits["as_written", "02:57"]])
    outcome["2. NOAA-6, sounder"] = results["as_written", "02:57"]
    check("limit for a cold patch as written, coldest and warmest view that counted as cloud",
          (limits["as_written", "02:57"], kelvin.min(), kelvin.max()),
          "its limit for a cold patch shrank to [0.5] K, and warm desert at [284] to [287] K counted as cloud")
    check("result as written", results["as_written", "02:57"] == "failed", "As written the test failed")
    check("limit from the number written down beforehand, K", limits["corrected", "02:57"],
          "With the limit of [11] K that follows from a number written down beforehand")
    check("result with this limit in both passes", {results["corrected", t] for t in ("01:17", "02:57")} == {"unclear"},
          "it was unclear and the claim supported")
    check("result of the first pass as written", results["as_written", "01:17"] == "failed",
          "as written, HIRS fails in the first pass too")


def natural_clouds_earlier(hours):
    print("Section 5.2: how often a natural cloud passes this test")
    q = [r for r in table("natural_clouds_one_pass_earlier.csv") if float(r["seen"]) >= 0.8]
    good = (column(q, "seen_clear") >= 0.8) & (column(q, "cold_patches") == 0)
    strict, day = np.array([r["isolation"] == "strict" for r in q]), np.array([r["day"] for r in q])
    between = column(q, "minutes_before").mean() / 60
    after = lambda share: 100 * (1 - (1 - share) ** (hours / between))              # clouds come and go at a steady rate
    check("natural clouds, hours between the images, clouds that pass", (len(q), between, int(good.sum())),
          "Of [120] natural clouds with an image from [1.7] hours earlier [29] pass it")
    both = [(after(good[m].mean()), *after(whole_days(day[m], good[m], [2.5, 97.5], 8))) for m in (strict | True, strict)]
    check("in 100 for the hours of the real test, with range", (*both[0], hours),
          "this makes [44] in 100 ([31] to [55]) for the [3.6] hours between the two images")
    check("the same for the strictly isolated ones", (int(strict.sum()), int(good[strict].sum()), *both[1]),
          "Of the [16] strictly isolated ones [5] pass. Over 3.6 hours this makes [54] in 100, with a range from [14] to [80]", page=NOTES)
    return 100 * good.mean(), 100 * whole_days(day, good, [2.5, 97.5], 8)


def predicted_area(cloud, air, share=0.90, count=40000):
    """Where the cloud of a test should be in the image: heights from 5 to 18 km, a start within ten minutes, the winds of the two
    hours around the middle of the way, and the errors of the start, the wind and the image. The same rule as for every
    imagined test."""
    rng, drift, km, air = np.random.default_rng(16101980), 7425.345, np.arange(3, 18.01, 0.5), copy.copy(air)
    air.hours = 5, 6
    east, north = east_north(*ZERO, *air.from_zero(km, cloud.time, after=cloud.time - SHOT - drift, vertical=False)[:2])
    h, part = rng.uniform(5, 18, count), 1 - rng.uniform(0, 600, count) / drift
    noise = lambda image: sum(rng.normal(0, s, count) for s in (10, WIND_ERROR * drift / 1000, image))
    lat, lon = shift(*ZERO, np.interp(h, km, east) * part + noise(8), np.interp(h, km, north) * part + noise(5))
    return smallest_area(*as_seen(cloud.view, lat, lon, h), share)


def test_3(cloud, clouds):
    print("Section 5.3: natural clouds (Test 3)")
    every = table("imagined_tests.csv")
    tests = [r for r in every if r["time_utc"][:10] != "1980-10-16"]
    c = lambda name: column(tests, name)
    day, seen = np.array([r["time_utc"][:10] for r in tests]), c("seen") >= 0.9
    rule, loose, strict_k, loose_k = seen & (c("clear") >= 0.8), seen & (c("clear_loose") >= 0.8), c("strict_k"), c("loose_k")

    def count(days, counted, depth):
        """Imagined tests, hits, deep hits, hits in 100, upper limit in 100."""
        hit, deep = depth[counted] >= CORE, depth[counted] >= DEEP
        return len(hit), int(hit.sum()), int(deep.sum()), 100 * hit.mean(), 100 * upper_limit(days[counted], hit)

    main, with_loose = count(day, rule, strict_k), count(day, loose, loose_k)
    deep = sorted((r for r, m in zip(tests, rule) if m and float(r["strict_k"]) >= DEEP), key=lambda r: -float(r["strict_k"]))
    outcome["3. Natural clouds"] = "passed" if main[4] < 3 and not deep else "not passed"
    check("imagined tests and hits", (main[1], main[0]), "In [16] of [1,604] imagined tests at other times and places")
    check("the same, with hits in 100 and upper limit", (*main[:2], main[3], main[4]),
          "In [1,604] imagined tests there are [16] hits, or [1] in 100, with an upper limit of [1.8]")
    check("the same in Table 1", (main[1], main[0], main[2]), "[16] hits in [1,604], but [two] of them deep")
    check("deep hits, K", tuple(float(r["strict_k"]) for r in deep), "and two are, by [70] and [67] K")
    patches, places = table("natural_patches.csv"), table("places.csv")
    strict = column(patches, "ring_clear") >= STRICT
    colder, ours = column(patches, "colder_k"), cloud.patch.depth
    site = next(p for p in places if p["place"] == deep[0]["place"])
    away = distance(float(site["lat"]), float(site["lon"]), column(patches, "lat"), column(patches, "lon"))[0]
    near = [r["time_utc"][:10] for r, m in zip(patches, (colder >= DEEP) & (away <= 100)) if m]
    check("they came at one place in different years",
          len({r["place"] for r in deep}) == 1 and len({r["time_utc"][:4] for r in deep}) == 2,
          "Both deep hits came at one place in different years")
    check("natural patches of 60 K or more, those within 100 km of this place, their days",
          (int((colder >= DEEP).sum()), len(near), len(set(near))),
          "Of the [33] natural patches of 60 K or more, strict or loose, [five] stood within 100 km of it, on [five] days")
    check("places besides ground zero", len(places) - 1, "at ground zero and at [20] other desert places")

    others = table("imagined_tests_other_satellites.csv")
    day2, depth2 = np.array([r["time_utc"][:10] for r in others]), column(others, "strict_k")
    clear2 = (column(others, "seen") >= 0.9) & (column(others, "clear") >= 0.8)
    noaa6 = np.array([r["satellite"] == "NOAA-06" for r in others])
    words = (c("words_seen") >= 0.9) & (c("words_clear") >= 0.8)
    afternoon = count(day2, clear2 & ~noaa6, depth2)
    print("  Table 2: imagined tests, hits, deep hits, hits in 100, upper limit")
    for label, row, form in (
            ("The rule", main, "[1,604] & [16] & [2] & [1.0] & [1.8]"),
            ("The rule word by word", count(day, words, c("words_strict_k")), "[1,609] & [14] & [2] & [0.9] & [1.6]"),
            ("Loose instead of strict isolation", with_loose, "[1,626] & [60] & [6] & [3.7] & [5.0]"),
            ("Seen more than 60 degrees from the vertical", count(day, rule & (c("view_deg") > 60), strict_k)[:4],
             "[398] & [5] & [0] & [1.3] & --"),
            ("Tests at ground zero itself", count(day, rule & (c("place") == 0), strict_k)[:4], "[103] & [0] & [0] & [0.0] & --"),
            ("TIROS-N 1979 and NOAA-7 1981, afternoon", afternoon, "[678] & [8] & [1] & [1.2] & [2.7]")):
        check(label, row, f"{label} & {form}")
    cooler = count(day2, clear2 & noaa6, depth2)
    check("NOAA-6 in October 1980, hits, imagined tests, deep hits", (cooler[1], cooler[0], cooler[2]),
          "NOAA-6 in October 1980, morning and evening, over cooler ground: [2] hits in [722] imagined tests, [none] of them deep",
          page=NOTES)
    check("other satellites in Table 1", (afternoon[1], afternoon[0], afternoon[2]), "[8] hits in [678], [one] of them deep")
    recount = [r for r in table("recount.csv") if r["isolation"] == "strict"]
    n, hits, theirs = (int(recount[0][k]) for k in ("tests", "hits", "hits_from_60_k"))
    check("Separate session", (n, hits, theirs, 100 * hits / n), "Separate session & [1,549] & [13] & [3] & [0.8] & 1.6")
    rates = [100 * int(r["hits"]) / int(r["tests"]) for r in recount[1:]]
    check("its other ways to count, lowest and highest rate in 100, ways without a deep hit",
          (len(rates), min(rates), max(rates), sum(r["hits_from_60_k"] == "0" for r in recount[1:])),
          "In [12] other ways to count the rate lay between [0.6] and [1.0] in 100, and [two] of them had no deep hit")

    check("natural patches, strictly isolated ones", (len(patches), int(strict.sum())),
          "the [796] isolated natural patches of three Octobers stand out from their surroundings. "
          "Filled: the [109] strictly isolated ones")
    check("the deepest strictly isolated one", (int(strict.sum()), colder[strict].max()),
          "Our cloud stands out more than all [109] strictly isolated natural patches, but not by much: the deepest reaches [70] K")
    check("loosely isolated ones that stand out more", tuple(np.sort(colder[~strict & (colder > ours)])),
          "Three loosely isolated ones stand out more, by [75], [76] and [96] K")
    check("strictly isolated ones from 60 K", (int((colder[strict] >= DEEP).sum()), int(strict.sum())),
          "Only [6] of the [109] strictly isolated natural patches reach 60 K", page=NOTES)
    check("our cloud in Figure 3", (cloud.patch.km2, ours), "coordinates {([6500],[72.9])}")
    twin = [r for r in patches if r["time_utc"][:10] == "1979-10-28" and r["isolation"] == "strict" and float(r["lon"]) < 85]
    says = [(clock(seconds(r["time_utc"][11:])), float(r["colder_k"]), int(r["area_km2"])) for r in twin]
    check("the look-alike, first pass", says[0], "At [04:41], under almost the same slanted view as ours, "
          "it was [52] K colder than the desert and covered [13,700] square kilometres")
    check("second pass", says[1], "At [06:24], seen more from above, it was [70] K colder and covered [10,200]")
    check("its distance from ground zero, km", distance(*ZERO, float(twin[1]["lat"]), float(twin[1]["lon"]))[0],
          "western Taklamakan, [890] km west of ground zero", within=5)
    here, there = table("humidity_at_the_cloud.csv")[0], [humidity_at(clouds, "1979-10-28", s[1]) for s in says]
    check("humidity in ERA5 at our cloud, highest at the look-alike", (float(here["humidity_over_ice"]), np.max(there, 0)[0]),
          "with a humidity of [0.60] against up to [1.13] at the look-alike")
    check("cloud cover in ERA5 at both", (float(here["era5_cloud_cover"]), np.max(there, 0)[1]),
          "ERA5 has a cloud cover of [0.01] at our cloud and up to [0.86] at the look-alike", page=NOTES)
    at_zero = [r for r in every if r["place"] == "0" and r["time_utc"][:7] == "1980-10"]
    real = next(r for r in at_zero if r["time_utc"][8:10] == "16")
    check("our own scene, clear parts of 100", 100 * float(real["clear"]),
          "Our own scene only just counts as clear, with [80.1] of 100 parts")
    inside = [r for r in at_zero if r is not real and float(r["loose_k"]) >= CORE]
    check("natural clouds of October 1980 in the area of a test at ground zero, contrast and day of the first",
          (len(inside), float(inside[0]["loose_k"]), int(inside[0]["time_utc"][8:10])),
          "[Two] natural clouds of October 1980 lay where a test at ground zero two hours earlier would have had its cloud, "
          "one of [62] K on the [7]th")
    check("clear parts of 100 of both scenes",
          tuple(100 * float(r["clear"]) for r in inside), "only [59] and [37] of 100 parts of the area were clear")
    check("the first with loose isolation", float(inside[0]["clear_loose"]) >= 0.8 and float(inside[0]["loose_k"]) >= DEEP,
          "With loose isolation the first is a deep hit")
    return SimpleNamespace(rate=main[3] / 100, limit=main[4] / 100, loose=[v / 100 for v in with_loose[3:]], every=every, tests=tests,
                           rule=rule, wide=loose, deep=deep, real=real, twin=twin, others=depth2[clear2 & ~noaa6])


def test_4():
    print("Section 5.4: ozone (Test 4)")
    f, both = np.load(DATA / "ozone_october_1980.npz"), []
    row, next_day = np.cos(np.radians(f["lat"]))[:, None], f["day"] == 17
    ozone = np.where(f["dobson_units"] > 0, f["dobson_units"], np.nan)
    # molecules made per megaton, in 10^32: ozone 0.3 and 2.0, nitrogen oxides 0.4, of which 14 of 100 parts are the dioxide.
    # TOMS takes each of these for so many molecules of ozone, by the absorption at 317.5 and 331.2 nanometres (10^-20 cm2):
    dioxide = max((a - b) / (c - d) for a, b, c, d in ((23.14, 29.40, 3.224, 0.5355), (24.13, 32.74, 3.241, 0.5311)))
    made = (0.3 + 2.0 + 0.4 * 0.14 * dioxide) * 1e32
    for name in ("area_8_to_12_km", "area_12_to_18_km"):
        area = f[name]
        ring, w = grow(area, 4) & ~area, np.repeat(row, area.shape[1], 1)
        mean = lambda day, part: np.nansum((day * w)[part]) / w[part & np.isfinite(day)].sum()
        difference = np.array([mean(day, area) - mean(day, ring) for day in ozone])
        others = difference[~next_day]
        km2 = (w * area).sum() * 111.2 ** 2 * 1.25                                  # cells of 1 by 1.25 degrees
        both.append(SimpleNamespace(
            difference=difference[next_day][0], usual=others.mean(), noise=others.std(ddof=1), km2=km2,
            centre=((f["lat"][:, None] * w)[area].sum() / w[area].sum(), (f["lon"][None] * w)[area].sum() / w[area].sum()),
            farther=int((abs(others - others.mean()) >= abs(difference[next_day][0] - others.mean())).sum()), days=len(others),
            expected=0.68 * made / (km2 * 1e10) / 2.687e16))                        # for 1 megaton and two thirds of it in the area
    a = both[0]
    outcome["4. Ozone"] = "no result" if abs(a.difference - a.usual) < 3 * a.noise else "passed"
    check("the largest signal to be expected, in Dobson units", max(b.expected for b in both),
          "the signal could reach [1.1] Dobson units")
    check("difference on 17 October, on other days, their scatter, ratio",
          (a.difference, a.usual, a.noise, (a.difference - a.usual) / a.noise),
          "On the 17th the area had [9.7] units more ozone than its surroundings, against [0.7] on other days with a scatter "
          "of [6.5]. It stands out by only [1.4] times the scatter")
    check("the same in Table 1", (a.difference, a.noise), "[9.7] units, with a noise of [6.5]")
    return both


def section_6(cloud, air, humidity, strip, natural):
    """How much better the image fits a test cloud than a natural one, by the rules fixed beforehand. The paper gives no number
    for this, so the program does not print one either. It compares the result with the limits of the rules."""
    print("Section 6: the verdict")
    supported = 9                                                                   # supported from here on, refuted below 1/9
    image = {"passed": 0.95 / 0.50, "unclear": 1, "failed": 0.01 / 0.50}            # a test cloud against a natural one in Test 2
    share = next(s for s in (0.5, 0.68, 0.9, 0.99) if predicted_area(cloud, air, s)[cell(*cloud.patch.seen_at)])
    check("our cloud lies in the predicted area", share <= 0.9, "then lies in the predicted area in nine of ten, as ours does")

    def weight(visible=0.3, rate=natural.rate, dry=humidity.dry, before=image["passed"], shares=1, careful=False):
        """visible: how often a test cloud can still be seen after two hours. It then lies in the area in nine of ten cases."""
        w = visible * 0.9 / ((1 - visible) * rate) / shares
        for factor in (dry, strip, before):
            w *= factor ** 0.5 if careful and factor > 1 else factor
        return w

    least = dict(visible=0.1, rate=natural.limit, careful=True)
    verdict = lambda w, failed=False: ("supported" if w >= supported and not failed else
                                       "undetermined" if w > 1 / supported else "refuted")
    central, worst = weight(), weight(**least)
    check("factors for the dry air, the strip and the image before the explosion",
          (humidity.dry, strip, image[outcome["2. NOAA-6, original"]]),
          "multiplied by [2.5] for the dry air, by [0.6] for the strip and by [1.9] for the image before the explosion")
    check("verdict", verdict(central), "By these rules the claim is [supported]")
    check("not confirmed, for both reasons", outcome["3. Natural clouds"] != "passed" and worst < supported,
          "It is not confirmed, because for that Test 3 would have to be passed and the least favourable values "
          "would have to reach a limit that they miss")
    choices = dict(visible=dict(visible=0.1), four=dict(shares=4), moist=dict(dry=humidity.moist),
                   loose=dict(rate=natural.loose[0]))
    weaker = {k: central / weight(**v) for k, v in choices.items()}
    check("weaker with one case in ten instead of three", weaker["visible"], "the evidence is [3.9] times weaker")
    check("weaker in moist air, and with loose isolation", (weaker["moist"], weaker["loose"]),
          "moist air after all, against ERA5 ([4.0]), and loose instead of strict isolation ([3.7])")
    check("verdict with any one of the four choices", {verdict(weight(**v)) for v in choices.values()} == {"supported"},
          "Any one of the four leaves the claim supported")
    pairs = [weight(**{**choices[a], **choices[b]}) for a in choices for b in choices if a < b]
    check("verdict with any two of them", len(pairs) == 6 and {verdict(w) for w in pairs} == {"undetermined"},
          "any two make it undetermined")
    loose = dict(least, rate=natural.loose[1])
    cost = {"four": worst / weight(**least, shares=4), "moist": worst / weight(**least, dry=humidity.moist),
            "loose": worst / weight(**loose)}
    check("the two worst of the other choices", sorted(cost, key=cost.get)[1:] == ["loose", "four"],
          "with the two worst of the other choices")
    check("least favourable values with these two", weight(**loose, shares=4) < 1, "make a natural cloud the likelier explanation")
    check("so many times more natural clouds undo the verdict", central / supported,
          "If natural clouds were more than [12] times as frequent on that day")
    check("verdict without the image, and without the humidity",
          {verdict(weight(before=1)), verdict(weight(dry=1))} == {"supported"},
          "The verdict would be the same without the image before the explosion or without the humidity")
    check("verdict with HIRS as written: a natural cloud is likelier", weight(before=image["failed"], dry=1) < 1,
          "and a natural cloud was the likelier explanation")
    check("verdict with the corrected limit", verdict(weight(before=image["unclear"])),
          "it was unclear and the claim [supported]")
    similar = verdict(weight(before=image["failed"], dry=1), True)
    check("verdict if HIRS still counted", similar, "if that still counted, the verdict would be [undetermined]")
    check("verdict if a similar cloud had been there", similar,
          "It would also be [undetermined] with a cloud like ours in the unseen part of the first pass")


def sections_7_and_8(cloud, air, images, eve, humidity, natural):
    print("Sections 7 and 8: other clouds in the image, and the air")
    t, lat, lon, slant = cloud.samples[:4]
    km, to = distance(*cloud.centre, lat, lon)

    def next_cloud(kelvin):
        """The nearest group of three or more samples as cold as this outside our cloud."""
        far = min((m for m in groups((t <= kelvin) & (slant < 80) & (km > 90)) if m.sum() >= 3), key=lambda m: km[m].min())
        k = np.argmin(np.where(far, km, np.inf))
        return km.flat[k], compass(to.flat[k])

    check("next spots of 285 K or less, km", next_cloud(285)[0], "The next colder spots lie about [150] km away", within=5)
    check("next cloud of 270 K or less, km and direction", next_cloud(270), "the next clouds begin [320] km to the [south]", within=5)
    check("next cloud as cold as ours, km and direction", next_cloud(cloud.coldest),
          "and one [560] km to the [east-southeast] is as cold as ours", within=5)
    # natural clouds within 100 km of the place of ours, all with the slanted view corrected for a top at 9.5 km
    away = distance(*cloud.patch.place, column(humidity.clouds, "lat"), column(humidity.clouds, "lon"))[0]
    natural.near = sorted(((r, km) for r, km in zip(humidity.clouds, away) if km < 100), key=lambda q: q[0]["hour_utc"])
    near = [(r, km) for r, km in natural.near if r["hour_utc"][:4] == "1980"]
    found = [next(p for p in table("natural_patches.csv") if p["time_utc"][:10] == r["hour_utc"][:10]
                  and abs(float(p["colder_k"]) - float(r["colder_k"])) < 0.06) for r, _ in near]
    days = tuple(int(p["time_utc"][8:10]) for p in found)
    for page in (PAPER, FRONT):
        check("days in October 1980 with natural clouds within 100 km of the place of ours", days,
              "stood near the same place on [1], [7] and [15] October 1980", page=page)
    says = [(p["isolation"], float(p["colder_k"]), km) for p, (_, km) in zip(found, near)]
    check("the first one: isolation and contrast", says[0][:2],
          "On 1 October a [strict]ly isolated one, [54] K colder than its surroundings")
    check("km from the place of ours", says[0][2], "stood about [40] km from where ours was on the 16th", within=5)
    check("the second one: isolation and contrast", says[1][:2], "On 7 October a [loose]ly isolated one of [62] K")
    check("km from the place of ours", says[1][2], "of 62 K stood about [65] km from it", within=5)
    check("it lies in the area of a test at ground zero",
          any((r["orbit"], r["place"], r["loose_k"]) == (found[1]["orbit"], "0", found[1]["colder_k"]) for r in natural.every),
          "stood about 65 km from it, where a test cloud would have been")
    check("the third one is that of Section 3.2", abs(near[2][1] - distance(*cloud.patch.place, *eve.place)[0]) < 1,
          "The third is the cloud of the day before")
    twin = [humidity_at(humidity.clouds, "1979-10-28", float(r["colder_k"]))[0] for r in natural.twin]
    wet = [float(r["humidity_over_ice"]) for r, _ in near]
    check("humidity at the look-alike and these three is above the limit, on 1 October by less than 0.05",
          min(*twin, *wet) == wet[0] >= humidity.limit > wet[0] - 0.05,
          "By our limit the air around all four was moist in ERA5, though on 1 October only just")
    check("their coldest cells and that of our cloud, K",
          (*(float(p["coldest_k"]) for p in found), np.nanmin(cloud.view.t[cloud.patch.cells])),
          "The coldest cells of the three read [259], [250] and [267] K, that of ours [229.5] K")
    check("scan lines and samples of the cloud", (int(cloud.body.any(1).sum()), int(cloud.body.sum())),
          "the cloud spans [8] scan lines and [23] samples")
    vapour = unpack(images, "1980-10-16_0634/water_vapour_kelvin64", 64)
    around = (km > 110) & (km < 220)
    check("the second channel shows it too", vapour[km < 60].min() < np.median(vapour[around]) - 3, "and shows in both channels")
    high = np.interp(np.arange(12, 18.01, 0.1), air.column_km, air.column_k)
    check("air from 12 to 18 km, coldest and warmest", (high.min(), high.max()), "would be as cold as the air, [210] to [217] K")


def table_1():
    print("Table 1: times and results")
    rows = table("timeline.csv")
    check("all rules were on GitHub before the data were opened", all(r["rules_on_github"] < r["data_opened"] for r in rows),
          "went to GitHub before the data were opened")
    names = ("1. Wind", "1. Humidity", "2. NOAA-6, public record", "2. NOAA-6, sounder", "2. NOAA-6, version 7 of it",
             "2. NOAA-6, original", "3. Natural clouds", "3. Other satellites", "4. Ozone", "5. Records of the time")
    for name, r in zip(names, rows):
        printed = re.search(re.escape(name) + r" & (\S+) & (\S+) & ([a-z ]+) &", TEXT[PAPER])
        times, result = (r["rules_on_github"], r["data_opened"]), outcome.get(name)
        if result:
            check(name, (*times, result), f"{name} & [{printed.group(1)}] & [{printed.group(2)}] & [{printed.group(3)}]")
        else:
            check(f"{name}, only the times", times, f"{name} & [{printed.group(1)}] & [{printed.group(2)}]")
    r = rows[5]
    check("hours between the rule for the original recording and its opening",
          (seconds(r["data_opened"]) - seconds(r["rules_on_github"])) / 3600,
          "we knew the result of HIRS, [seven] hours before we opened the recording", within=0.5)
    results = [outcome[names[k]] for k in (0, 1, 5, 6, 8, 9)]
    check("three tests are passed, one is not, one has no result",
          results == ["passed", "passed", "passed", "not passed", "no result", "passed"],
          "Of five tests, each with rules fixed before new data were opened, three were passed")


def front_page():
    """The numbers of the result on the front page have to stand in the paper with the same words around them."""
    print("README.md")
    result = TEXT[FRONT].split("## Result")[1].split("The rules, the log")[0]
    numbers = re.findall(r"\d[\d,.]*(?: (?:to|of) \d[\d,.]*)* (?:km|hours|minutes|imagined tests|parts|searches)", result)
    missing = ", ".join(n for n in numbers if n not in TEXT[PAPER])
    check(f"{len(numbers)} numbers of the result stand in the paper as well" + (f", but not {missing}" if missing else ""),
          len(numbers) >= 10 and not missing, "## Result", page=FRONT)


def details(cloud, air, images, eve, humidity, before, natural, ozone):
    """The details in data/README.md, in the order of that page."""
    print("Details in data/README.md")
    note = lambda label, value, phrase, within=None: check(label, value, phrase, within, NOTES)
    rows = dict(re.findall(r"\| `(\S+)` \| ([\d,]+)(?: arrays)? \|", NOTES.read_text(encoding="utf-8")))
    size = lambda name: len(np.load(DATA / name).files) if name.endswith(".npz") else len(table(name))
    note("every file is described, with the right number of rows",
         set(rows) == {p.name for p in DATA.iterdir() if p.suffix in (".csv", ".npz")}
         and all(int(n.replace(",", "")) == size(name) for name, n in rows.items()), "| File | Rows | Contents |")

    # the explosion
    records = table("records.csv")
    record = lambda start: next(r for r in records if r["source"].startswith(start))
    alamos = [float(record("Carmichael")[k]) for k in ("lat", "lon")]
    note("place of Los Alamos, km from Gupta's", distance(*ZERO, *alamos)[0], "It has the explosion [9] km from Gupta's place")
    isc, others = record("ISC"), [b for b in table("air_bursts.csv") if b["date"] != "1980-10-16"]
    km = distance(float(isc["lat"]), float(isc["lon"]), column(others, "lat"), column(others, "lon"))[0]
    note("place of the International Seismological Centre, nearest other air burst, their number", (km.min(), len(others)),
         "lies at least [56] km from the [6] other air bursts in Gupta's list")
    late = {r["source"]: seconds(r["time_utc"]) - SHOT for r in records if r["time_utc"]}
    note("times in the records", all(abs(v) <= 30 for k, v in late.items() if not k.startswith("Wang")),
         "All records except the soldier's have the time of the explosion to within half a minute")
    note("the soldier's time, minutes too early", -late[record("Wang")["source"]] / 60, "The soldier has it [30] minutes too early")
    samples = (("Roberts", "lowest_km"), ("Roberts", "highest_km"), ("Leifer", "highest_km"))
    note("samples over America, km", tuple(float(record(who)[k]) for who, k in samples),
         "was at [11.3] to [13.1] km, that over North America in April 1981 at up to [19.2] km")
    note("lowest of them, km", min(float(record(who)["lowest_km"]) for who in ("Roberts", "Leifer", "Mason")),
         "We found no samples over America from below [11.3] km")

    # the image
    places = [(r["version"], float(r["lat"]), float(r["lon"])) for r in table("cloud_places.csv")]
    place = {v: (a, b) for v, a, b in places}
    note("all corrections, km east and north", east_north(*place["in the file"], *place["used"]),
         "All corrections together move the cloud [43] km east and [8] km north")
    note("other choices in the fit, km", max(distance(*place["used"], a, b)[0] for v, a, b in places if v == "other fit"),
         "move the cloud by up to [7] km")
    low = air.column_km < 12
    note("height where the air has 225.6 K, km", np.interp(-225.6, -air.column_k[low], air.column_km[low]),
         "The air of that day has this at [9.4] km")
    note("the natural cloud of 15 October, km from ground zero", distance(*ZERO, *eve.place)[0],
         "that came near the later place lay [185] km from ground zero")

    # Test 1
    def errors(**way):
        lat, lon, top = air.from_zero(np.array([11.0]), cloud.time, **way)
        east, north = east_north(*cloud.place(top), lat, lon)
        return np.hypot(east / ERROR[0], north / ERROR[1])[0]

    note("air from 11 km, released at once, after ten minutes, without vertical wind",
         (errors(after=0), errors(after=600), errors(vertical=False)),
         "ends at [1.48] expected errors from the cloud. After ten minutes it is [1.65], and without vertical wind [1.52]")
    for low, high, form in ((8.5, 15.5, "8.5 to 15.5 km, its middle would lie [20] km from ours, in air of [218] K"),
                            (10, 18, "10 to 18 km, it would be [21] km and [214] K")):
        h = np.arange(low, high + 0.1, 0.5)
        lat, lon, top = air.from_zero(h, cloud.time)
        off = [v.mean() for v in east_north(*cloud.place(top), lat, lon)]
        note(f"a cloud from {low} to {high} km", (np.hypot(*off), np.interp(h, air.column_km, air.column_k).mean()), form)
    lat, lon, _ = air.from_zero(np.array([8.0, 12.0]), cloud.time)
    note("direction from the place of the air from 8 km to that from 12 km", distance(lat[0], lon[0], lat[1], lon[1])[1],
         "Debris between 8 and 12 km would lie along a line toward [100] degrees")
    q = [r for r in table("balloon_winds.csv") if 190 <= float(r["hpa"]) <= 400]
    differ = [np.sqrt(np.mean((column(q, f"{w}_era5") - column(q, f"{w}_balloon")) ** 2)) for w in ("east", "north")]
    note("balloon winds, and their difference from ERA5 to the east and north in m/s",
         len(q) == 93 and all(round(d, 1) == 2.1 for d in differ),
         "It differs from 93 balloon winds between 190 and 400 hPa by 2.1 m/s in each direction")
    cover = column(humidity.clouds, "era5_cloud_cover")
    note("natural clouds where ERA5 has as little cloud as at ours", (int((cover <= 0.008).sum()), len(cover)),
         "But it has as little as at ours at [110] of the [484] natural clouds")
    note("one of them is the first of those near the place of ours",
         any(r["hour_utc"][:10] == "1980-10-01" and float(r["era5_cloud_cover"]) <= 0.008 for r, _ in natural.near),
         "among them that of 1 October 1980 near the same place")
    lat, lon, _ = air.from_zero(np.array([0.9]), cloud.time, vertical=False)
    km, to = distance(*ZERO, lat[0], lon[0])
    note("the lowest air", (km, compass(to)), "the lowest air moves [30] km to the [west-northwest]")

    strips = [r for r in table("strip_on_other_days.csv") if r["time_utc"][:10] != "1980-10-16"
              and float(r["middle_k"]) - float(r["coldest_twentieth_k"]) < 8]
    warmer, slanted = -column(strips, "strip_colder_k"), column(strips, "view_deg") > 60
    note("the place of the far end of the strip in other clear images: number, K warmer than its sides, scatter",
         (len(strips), warmer.mean(), warmer.std(ddof=1)),
         "In the [83] other clear images this place is on average [1.2] K warmer than its sides, with a scatter of [1.3] K")
    as_strong = warmer <= -1.59
    note("images that show one as strong, those seen at a slant", (int(as_strong.sum()), int(slanted.sum())),
         "The [2] images that show one as strong belong to the [21] seen more than 60 degrees from the vertical")
    few = column(strips, "samples_in_strip")[slanted]
    note("samples of the strip in these", (few.min(), few.max()), "where it holds only [1] to [3] samples, as in ours")
    note("both are among these", bool(slanted[as_strong].all()), "belong to the 21 seen more than 60 degrees")

    # Test 2
    note("samples of the recording in the area", len(before.inside), "The area holds [1,628] samples of the original recording")
    t, lat, lon = before.samples[:3]
    there = t[distance(*cloud.place(10.5), lat, lon)[0] < 25]
    note("samples around the later place, coldest and warmest", (there.size, there.min(), there.max()),
         "the [44] samples within 25 km of it read [284] to [289] K")

    def all_clear(low, high):
        a, b, h = followed_back(cloud, air, low, high)[3.0]
        on_map = np.full((len(GRID_Y), len(GRID_X)), np.nan)
        on_map[before.box] = before.view.contrast
        return (on_map[cell(*as_seen(before.view, a, b, h))] < EDGE).all()

    note("all paths clear for 7 to 12 and for 5 to 18 km", all_clear(7, 12) and all_clear(5, 18),
         "All paths of a natural cloud were clear, also for heights from 5 to 18 km instead of 7 to 12")
    moved = before.picture(*shift(lat, lon, 9.0, 2.0))
    note("no cold patch in the area with the recording moved", not any((m & before.here).any() for m in before.cold(moved)),
         "Moved by this much, the area still holds no cold patch")
    view, area = before.view, before.here
    gap = lambda m: np.hypot(view.x[m][:, None] - view.x[area][None], view.y[m][:, None] - view.y[area][None]).min()
    a, b = sorted(zip(before.clouds, before.closest), key=lambda q: gap(q[0]))[:2]
    says = lambda m: (int(m.sum() * CELL ** 2), float(view.contrast[m].max()))
    note("the nearest natural cloud, square km, contrast, km outside the area", (*says(a[0]), gap(a[0])),
         "The nearest natural cloud covered [8,200] square kilometres, stood out by [41] K and lay [108] km outside the area")
    note("the next one, with its coldest reading", (*says(b[0]), np.nanmin(view.t[b[0]]), gap(b[0])),
         "A larger one of [17,700] square kilometres stood out by [49] K, read [229] K and lay [205] km outside")
    note("closest that the wind brings them, km", (a[1], b[1]), "brought them no closer than [284] and [398] km to our cloud")
    note("clear paths in the public record", 100 * before.clear_paths,
         "In the public record [98] of 100 paths of a natural cloud are clear in one pass or the other")
    original, public = (before.file[f"pairs_{k}_kelvin100"] / 100 for k in ("original", "public"))
    note("public record against the recording", (np.corrcoef(original, public)[0, 1], abs(np.median(original - public))),
         "Their correlation is [0.98], and the median difference is [0.0] K")
    first = unpack(before.file, "public_0117_kelvin100", 100)
    views = [r for r in table("noaa6_sounder.csv") if r["pass_utc"] == "01:17"
             and float(r["colder_than_surroundings_k"]) >= float(r["cloud_would_show_k_as_written"]) * 45 / 73]
    around = [np.nanmin(first[distance(float(r["lat"]), float(r["lon"]), view.lat, view.lon)[0] < 25]) for r in views]
    note("views of HIRS in the first pass that count as a cloud like ours, coldest ground around them",
         (len(views), int(min(around))), "At the [2] places where HIRS fails the test in the first pass, "
         "the public record shows clear ground, at [274] K or more within 25 km")
    share, limits = natural.earlier
    note("natural clouds that pass this test, with range", (share, *limits),
         "[24] in 100 pass the test, with a range from [16] to [32]")

    # Test 3
    tests, rule, colder = natural.tests, natural.rule, column(natural.tests, "strict_k")
    hits = [r for r, m in zip(tests, rule) if m and float(r["strict_k"]) >= CORE]
    count = lambda part, depth=colder: (int((depth[part] >= CORE).sum()), int(part.sum()))
    note("without the damaged file", count(rule & np.array([r["orbit"] != "9923" for r in tests])),
         "Without this file there are [16] hits in [1,602] imagined tests")
    note("passes used", len({r["orbit"] for r in natural.every}), "The other [149] are used")
    note("days with hits, hits below 50 K", (len({r["time_utc"][:10] for r in hits}), sum(float(r["strict_k"]) < 50 for r in hits)),
         "The 16 hits fall on [15] days. Two of them are the same cloud in two passes, and [11] are less than 50 K colder")
    patches = table("natural_patches.csv")
    found = [next(p for p in patches if p["orbit"] == r["orbit"] and abs(float(p["colder_k"]) - float(r["strict_k"])) < 0.02)
             for r in natural.deep]
    note("the deep hit of 1981, square km", int(found[1]["area_km2"]),
         "The deep hit of 4 October 1981 covers only [1,000] square kilometres")
    note("between the two deep hits, km", distance(*(float(p[k]) for p in found for k in ("lat", "lon")))[0],
         "The two deep hits lie [22] km apart as the images show them")
    note("natural clouds within 100 km of the place of ours in October 1980, km",
         tuple(km for r, km in natural.near if r["hour_utc"][:4] == "1980"),
         "[36] km away on the 1st, [67] km on the 7th and [29] km on the 15th")
    note("the same in the other two Octobers, km, day, K",
         sum(((km, int(r["hour_utc"][8:10]), float(r["colder_k"])) for r, km in natural.near if r["hour_utc"][:4] != "1980"), ()),
         "there was only one, [59] km away on [30] October 1981, loosely isolated and with [44] K")
    patches = table("natural_patches.csv")
    same = [any(p["time_utc"][:10] == r["hour_utc"][:10] and abs(float(p["colder_k"]) - float(r["colder_k"])) < 0.06
                for p in patches) for r, _ in natural.near]
    note("these clouds among the patches of Test 3", (sum(same), len(patches)), "All [four] are among the [796] patches of Test 3")
    says = []
    for r, name in zip(natural.twin, ("1979-10-28_0441", "1979-10-28_0624")):
        close = lambda p: distance(float(r["lat"]), float(r["lon"]), *p.seen_at)[0]
        p = min(nimbus7(images, name)[1].patches(), key=close)
        says += [p.km2, p.depth]
    note("the look-alike in the images here, square km and K", tuple(says),
         "give the look-alike [13,500] square kilometres and [52.2] K at 04:41, and [10,400] and [69.6] K at 06:24")
    at_zero, loose_k = natural.wide & (column(tests, "place") == 0), column(tests, "loose_k")
    deep_days = [r["time_utc"][:10] for r, m in zip(tests, at_zero & (loose_k >= DEEP)) if m]
    note("loosely isolated hits at ground zero, deep ones", (count(at_zero, loose_k)[0], len(deep_days), int(deep_days[0][8:])),
         "With loose isolation there are [4] hits at ground zero itself. [One] of them is deep, the cloud of [7] October 1980")
    note("our own scene word by word", 100 * float(natural.real["words_clear"]), "Word by word our own scene has [81] of 100 clear parts")
    year = lambda y: rule & np.array([r["time_utc"][:4] == y for r in tests])
    note("hits and imagined tests by year", sum((count(year(y)) for y in ("1979", "1980", "1981")), ()),
         "There are [8] hits in [558] imagined tests of 1979, [5] in [566] of 1980 and [3] in [480] of 1981")
    note("in any sky", count(column(tests, "seen") >= 0.9), "In any sky, clear or not, there are [17] in [2,268]")
    note("deepest hit of the afternoon satellites, K", natural.others.max(), "The deepest hit of the other satellites has [64] K")

    # Test 4 and the verdict
    a, b = ozone
    note("the predicted area for ozone, square km", a.km2, "The predicted area for the 17th covers [638,000] square kilometres", 500)
    note("its middle", a.centre, "square kilometres around [37.5] N, [109.7] E")
    note("largest signals for both areas, Dobson units", (a.expected, b.expected),
         "is at most [0.9] Dobson units for up to 1 megaton, on average over the area, and [1.1] if the debris is at 12 to 18 km")
    note("the other days, units", (a.days, a.usual, a.farther),
         "The other [30] days of the month have [0.7] units on average, and [5] of them are at least as far from this")
    note("the area for debris at 12 to 18 km, units", (b.difference, b.usual, b.noise),
         "the difference is [6.9] units, against [4.0] on average with a noise of [9.4]")
    inner, outer = (predicted_area(cloud, air, s) for s in (0.5, 0.9))
    note("predicted area of the real test, square km", int(outer.sum()) * CELL ** 2,
         "should hold nine of ten test clouds, covers [21,600] square kilometres")
    note("its inner part", int(inner.sum()) * CELL ** 2, "the inner [7,700] that should hold half of them")
    note("our cloud lies in the inner part", bool(inner[cell(*cloud.patch.seen_at)]), "Our cloud lies even in the inner")


def main():
    images, air = np.load(DATA / "nimbus7_images.npz"), Air()
    images = {k: images[k] for k in images.files}
    sections_1_and_2()
    cloud = find_the_cloud(images)
    section_3_1(cloud, air)
    eve = section_3_2(cloud, images)
    test_1_wind(cloud, air)
    humidity = test_1_humidity()
    strip = test_1_strip(cloud, air, images)
    before = test_2_images(cloud, air)
    test_2_sounder()
    earlier = natural_clouds_earlier(round(before.hours, 1))
    natural = test_3(cloud, humidity.clouds)
    natural.earlier = earlier
    ozone = test_4()
    section_6(cloud, air, humidity, strip, natural)
    sections_7_and_8(cloud, air, images, eve, humidity, natural)
    table_1()
    front_page()
    details(cloud, air, images, eve, humidity, before, natural, ozone)
    print()
    if failed:
        print(f"{len(failed)} OF {len(passed) + len(failed)} CHECKS FAILED")
        raise SystemExit(1)
    print(f"ALL {len(passed)} CHECKS PASSED")


if __name__ == "__main__":
    main()
