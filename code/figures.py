"""All figures of the paper, from the raw file of 16 October 1980, the results and the small derived files.

    python code/figures.py            all of them
    python code/figures.py map wind   only these
"""
import csv
import json
import pathlib
import sys
import warnings

import matplotlib.pyplot as plt
import numpy as np

import patches
import scene
import style
import thir
import winds
from style import AQUA, BLUE, COLD, HAIR, INK, ORANGE, PAPER, SOFT

warnings.filterwarnings("ignore")
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT, RES, DER = ROOT / "figures", ROOT / "results", ROOT / "data" / "derived"
GZ = (40.719, 89.651)
TOWNS = {"Hami": (42.82, 93.52), "Dunhuang": (40.15, 94.68), "Ruoqiang": (39.03, 88.17), "Korla": (41.75, 86.13), "Urumqi": (43.80, 87.62)}
load = lambda name: json.load(open(RES / name))
HEIGHT = round(2 * load("test1_wind.json")["height_from_temperature"]["km"]) / 2          # km, where the air of that day is as cold as the cloud, to half a kilometre


def geo_axes(ax, west, east, south, north, step=(4, 2)):
    ax.set_xlim(west, east)
    ax.set_ylim(south, north)
    ax.set_aspect(1 / np.cos(np.radians((south + north) / 2)))
    ax.set_xticks(np.arange(np.ceil(west / step[0]) * step[0], east + 0.01, step[0]))
    ax.set_yticks(np.arange(np.ceil(south / step[1]) * step[1], north + 0.01, step[1]))
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}°E")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:g}°N")
    for s in ax.spines.values():
        s.set_visible(True)


def samples(o, reg, box, pad=1.0):
    """Corner mesh and temperatures of the samples inside a box, at their corrected positions."""
    rows = scene.daytime(o)
    la, lo, vz, _, _ = scene.positions(o, rows, offset=reg["offset"], north_km=reg["north_km"])
    ok = (la > box[2] - pad) & (la < box[3] + pad) & (lo > box[0] - pad) & (lo < box[1] + pad) & (vz < 78)
    r, c = np.where(ok)
    sl = slice(r.min(), r.max() + 1), slice(c.min(), c.max() + 1)
    return la[sl], lo[sl], np.where(ok[sl], o.t115[rows][sl], np.nan)


def paint(ax, la, lo, t, **kw):
    """Draw every sample as its own cell."""
    good = np.isfinite(la) & np.isfinite(lo)
    la, lo = np.where(good, la, 0), np.where(good, lo, 0)
    return ax.pcolormesh(lo, la, np.ma.masked_invalid(np.where(good, t, np.nan)), shading="nearest", cmap=COLD, vmin=228, vmax=304, rasterized=True, linewidth=0, **kw)


def mark_zero(ax, label=True, **kw):
    ax.plot(GZ[1], GZ[0], marker="+", ms=9, mew=1.8, color=ORANGE, zorder=6)
    if label:
        ax.annotate("ground zero", (GZ[1], GZ[0]), xytext=kw.get("xy", (-6, 6)), textcoords="offset points", ha=kw.get("ha", "right"), va="bottom",
                    fontsize=7.5, color=INK, path_effects=style.halo(), zorder=7)


def fig_map():
    obs = load("observation.json")
    o = thir.read(ROOT / "data" / "raw" / obs["file"])
    fig, axs = plt.subplots(1, 2, figsize=(7.1, 3.1), width_ratios=[1.06, 1], layout="constrained")
    boxes = (82, 97.4, 35, 46), (88, 94, 38.6, 42.2)
    c = obs["corrected"]
    for ax, box, title in zip(axs, boxes, ("a  The scene, 06:34 UTC", "b  Close-up: each cell is one sample")):
        la, lo, t = samples(o, obs["registration"], box)
        im = paint(ax, la, lo, t)
        geo_axes(ax, *box, step=(4, 2) if ax is axs[0] else (2, 1))
        ax.set_title(title)
    a, b = axs
    mark_zero(a)
    mark_zero(b, xy=(0, 8), ha="center")
    a.annotate("the cloud", (c["centre_lon"], c["centre_lat"]), xytext=(4, -34), textcoords="offset points", fontsize=7.5, weight="bold",
               arrowprops=dict(arrowstyle="-", color=INK, lw=0.8, shrinkB=7), path_effects=style.halo(), zorder=7)
    for name, (y, x) in TOWNS.items():
        a.plot(x, y, "o", ms=2.6, color=SOFT, mec=PAPER, mew=0.5, zorder=5)
        above = name == "Dunhuang"                     # to the right, its name would touch the frame
        a.annotate(name, (x, y), xytext=(0, 4) if above else (4, 2), ha="center" if above else "left", textcoords="offset points", fontsize=6.5, color=SOFT, path_effects=style.halo(1.6), zorder=5)
    a.text(94.4, 37.15, "natural cloud", fontsize=7, ha="center", path_effects=style.halo(), zorder=7)
    top = obs["true_position"][f"{HEIGHT:g}"]
    b.plot([c["centre_lon"], top["lon"]], [c["centre_lat"], top["lat"]], color=ORANGE, lw=1.2, zorder=6)
    b.plot(top["lon"], top["lat"], "o", ms=5, color=ORANGE, mec=PAPER, mew=1, zorder=7)
    b.annotate(f"true place if the\ntop is at {HEIGHT:g} km", (top["lon"], top["lat"]), xytext=(-8, -34), textcoords="offset points", ha="right", fontsize=7,
               arrowprops=dict(arrowstyle="-", color=INK, lw=0.6, shrinkB=4), path_effects=style.halo(), zorder=7)
    km = 100 / (111.2 * np.cos(np.radians(38.85)))
    b.plot([92.5, 92.5 + km], [38.85, 38.85], color=INK, lw=1.4, solid_capstyle="butt", zorder=6)
    b.text(92.5 + km / 2, 38.9, "100 km", ha="center", va="bottom", fontsize=7, path_effects=style.halo(), zorder=6)
    bar = fig.colorbar(im, ax=axs, shrink=0.85, pad=0.015, aspect=28)
    bar.set_label("temperature at 11.5 µm (K)")
    bar.outline.set_visible(False)
    style.save(fig, OUT / "fig1_cloud.png")


def fig_wind():
    obs, w = load("observation.json"), load("test1_wind.json")
    o = thir.read(ROOT / "data" / "raw" / obs["file"])
    fig, axs = plt.subplots(1, 2, figsize=(7.1, 3.3), width_ratios=[1.45, 1], layout="constrained")
    a, b = axs
    H = np.array([[q["release_km"], q["km"] * np.sin(np.radians(q["bearing"])), q["km"] * np.cos(np.radians(q["bearing"])), q["sigma"]] for q in w["heights"]])
    c, p = obs["corrected"], obs["corrected"]["parallax_km_per_km"]
    ex, ny = c["centre_km"] * np.sin(np.radians(c["centre_bearing"])), c["centre_km"] * np.cos(np.radians(c["centre_bearing"]))
    back = np.radians(c["bearing_to_satellite"])
    place = lambda h: (ex + h * p * np.sin(back), ny + h * p * np.cos(back))
    # one and two sigma around the place for a top at the height that the temperature gives
    x0, y0 = place(HEIGHT)
    th = np.linspace(0, 2 * np.pi, 200)
    for k, alpha in ((2, 0.10), (1, 0.18)):
        a.fill(x0 + k * w["sigma_km"][0] * np.cos(th), y0 + k * w["sigma_km"][1] * np.sin(th), color=ORANGE, alpha=alpha, lw=0, zorder=1)
    a.plot(H[:, 1], H[:, 2], color=BLUE, lw=1.6, zorder=3)
    whole = np.isclose(H[:, 0] % 1, 0)
    a.scatter(H[whole, 1], H[whole, 2], s=20, color=BLUE, edgecolor=PAPER, linewidth=1, zorder=4)
    shift = {3: (0, 7), 5: (8, 3), 7: (-9, -3), 8: (-7, -6), 9: (-6, -8), 10: (-5, -9), 11: (0, -10), 12: (-2, -10), 13: (2, -9), 14: (9, 1), 16: (4, 8)}
    for h, x, y, _ in H[whole]:
        if h in shift:
            a.annotate(f"{h:g}", (x, y), xytext=shift[h], textcoords="offset points", ha="center", va="center", fontsize=7, color=INK, path_effects=style.halo(1.6), zorder=5)
    a.plot(x0, y0, "o", ms=8, color=ORANGE, mec=PAPER, mew=1.2, zorder=6)
    a.annotate("18", (H[-1, 1], H[-1, 2]), xytext=(4, 9), textcoords="offset points", ha="center", va="center", fontsize=7, path_effects=style.halo(1.6), zorder=7)
    a.annotate(f"the cloud ({HEIGHT:g} km top),\nwith 1 and 2 sigma", (x0, y0), xytext=(30, 52), textcoords="offset points", ha="center", fontsize=7.5,
               arrowprops=dict(arrowstyle="-", color=INK, lw=0.6, shrinkB=5), path_effects=style.halo(), zorder=7)
    a.annotate("where ERA5 carries air from ground\nzero, by release height (km)", (-48, -108), ha="left", fontsize=7.5,
               color=INK, path_effects=style.halo(), zorder=7)
    a.plot(0, 0, "+", ms=9, mew=1.8, color=INK, zorder=6)
    a.annotate("ground zero", (0, 0), xytext=(-5, 6), textcoords="offset points", ha="right", fontsize=7.5)
    a.set_xlim(-55, 215)
    a.set_ylim(-125, 60)
    a.set_aspect("equal")
    a.set_xlabel("km east of ground zero")
    a.set_ylabel("km north")
    a.set_title("a  Drift from the test to the image")
    b.axvspan(0, 2, color=ORANGE, alpha=0.10, lw=0)
    b.axhspan(8, 11, color=HAIR, alpha=0.45, lw=0, zorder=0)
    b.plot(H[:, 3], H[:, 0], color=BLUE, lw=1.6)
    b.set_xlim(0, 5.5)
    b.set_ylim(3, 18)
    b.set_yticks([3, 5, 8, 11, 14, 18])
    b.set_xlabel("distance from the cloud (sigma)")
    b.set_ylabel("release height (km)")
    b.text(5.4, 9.75, "our rule\nlooks here", ha="right", va="center", fontsize=7, color=SOFT)
    b.text(1.0, 3.4, "within 2 sigma", ha="center", fontsize=7, color=SOFT)
    b.set_title("b  Misfit at each height")
    style.save(fig, OUT / "fig3_wind.png")


def fig_days():
    """The same place at about the same hour on other days (small derived grids, see other_days.py)."""
    v = np.load(DER / "site_views.npz")
    n = len(v["orbit"])
    obs, before = load("observation.json")["corrected"], load("other_days.json")["day_before"]
    cols = 3 if n <= 6 else 4
    fig, axs = plt.subplots(int(np.ceil(n / cols)), cols, figsize=(7.1, (1.95 if cols == 3 else 1.62) * np.ceil(n / cols)), layout="constrained", sharex=True, sharey=True)
    for ax in axs.flat[n:]:
        ax.set_visible(False)
    for ax, k in zip(axs.flat, range(n)):
        t = np.where(v["t"][k] > 0, v["t"][k] / 10.0, np.nan)
        im = ax.pcolormesh(v["lon"], v["lat"], np.ma.masked_invalid(t), shading="nearest", cmap=COLD, vmin=228, vmax=304, rasterized=True)
        geo_axes(ax, 87, 94, 38.5, 42.5, step=(2, 1))
        mark_zero(ax, label=False)
        real = int(v["orbit"][k]) == 9992
        ax.set_title(str(v["label"][k]), weight="bold" if real else "normal", fontsize=7.5)
        th = np.linspace(0, 2 * np.pi, 80)
        ax.plot(obs["centre_lon"] + 1.35 * np.cos(th), obs["centre_lat"] + 0.52 * np.sin(th), color=ORANGE, lw=0.9, ls=(0, (3, 2)) if not real else "-")
        for q, at in ((before["first"], (90.6, 39.0)), (before["second"], (91.3, 38.95))):
            if q["time"] == str(v["label"][k]):
                ax.annotate("natural cloud", (q["lon"], q["lat"]), xytext=at, textcoords="data", fontsize=6.8, ha="center", va="center", path_effects=style.halo(1.8), zorder=7,
                            arrowprops=dict(arrowstyle="-", color=INK, lw=0.7, shrinkB=4))
    bar = fig.colorbar(im, ax=axs, shrink=0.75, pad=0.012, aspect=28)
    bar.set_label("temperature at 11.5 µm (K)")
    bar.outline.set_visible(False)
    style.save(fig, OUT / "fig2_days.png")


def lookalikes(fig, v, r):
    """Our cloud and the natural cloud that looks most like it, at the same scale and in the same colours."""
    axs = fig.subplots(1, 3, sharex=True, sharey=True)
    day = lambda q: f"{int(q['time'][8:10])} Oct {q['time'][:4]}, {q['clock']}"
    names = (f"c  Our cloud, {day(r['ours'])}", f"d  Natural, {day(r['twin'][0])}", f"e  The same at {r['twin'][1]['clock']}")
    ours = dict(r["ours"], view=load("observation.json")["corrected"]["view_zenith"])          # at the middle of the cloud, as in the text
    for ax, t, name, q in zip(axs, v["t"], names, [ours, *r["twin"]]):
        im = ax.pcolormesh(v["x"], v["y"], np.ma.masked_equal(t / 10.0, 0), shading="nearest", cmap=COLD, vmin=228, vmax=304, rasterized=True)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(name, fontsize=8)
        ax.text(-285, -182, f"view {q['view']:.0f}° from the vertical, {q['depth_k']:.0f} K", fontsize=6.8, color=INK, path_effects=style.halo(1.8))
    axs[0].plot([180, 280], [165, 165], color=INK, lw=1.4)
    axs[0].text(230, 150, "100 km", fontsize=6.8, ha="center", va="top", path_effects=style.halo(1.8))
    bar = fig.colorbar(im, ax=axs, shrink=0.8, pad=0.012, aspect=16)
    bar.set_label("11.5 µm (K)")
    bar.outline.set_visible(False)


def fig_placebo():
    """Test 3, or the second estimate with other satellites (Addendum 4) as long as Test 3 has no data."""
    real = load("observation.json")["patch"]
    other = load("extra_avhrr.json")
    f = lambda q, k: float(q[k])
    if (RES / "test3_placebo.json").exists():
        r = load("test3_placebo.json")
        P = [q for q in csv.DictReader(open(DER / "patches.csv")) if q["start"][:10] != "1980-10-16"]
        rows = [("strict isolation, clear scene\n(the rule)", r["primary"]), ("  1979", r["by_year"].get("1979")), ("  1980", r["by_year"].get("1980")), ("  1981", r["by_year"].get("1981")),
                ("loose isolation, clear scene", r["loose"]), ("strict isolation, any sky", r["any_sky"]), ("AVHRR on two other\nsatellites", other["sharp"]["afternoon"])]
        title = "b  Natural patches of three Octobers"
    else:
        sets = ("TIROS-N_asc", "NOAA-07_asc")
        P = [q for q in csv.DictReader(open(DER / "avhrr_patches.csv")) if q["blurred"] == "0" and q["set"] in sets]
        q = other["sharp"]
        rows = [("both satellites, strict\nisolation (the rule)", q["afternoon"]), ("  TIROS-N, October 1979", q["by_set"][sets[0]]), ("  NOAA-7, October 1981", q["by_set"][sets[1]]),
                ("same images, blurred to\nthe resolution of THIR", other["blurred"]["afternoon"]), ("loose isolation", q["afternoon_loose"]), ("any sky", q["afternoon_any_sky"]),
                ("NOAA-6, evening, 1980", q["by_set"]["NOAA-06_asc"]), ("NOAA-6, morning, 1980", q["by_set"]["NOAA-06_des"])]
        title = "b  Natural patches in the same images"
    rows = [q for q in rows if q[1]]
    views = DER / "lookalike_views.npz"
    if (RES / "test3_placebo.json").exists() and views.exists():
        whole = plt.figure(figsize=(7.1, 4.55), layout="constrained")
        fig, low = whole.subfigures(2, 1, height_ratios=[2.8, 1.75], hspace=0.02)
        a, b = fig.subplots(1, 2, width_ratios=[1, 1.2])
        lookalikes(low, np.load(views), load("lookalikes.json"))
        fig = whole
    else:
        fig, (a, b) = plt.subplots(1, 2, figsize=(7.1, 3.0), width_ratios=[1, 1.2], layout="constrained")
    for y, (name, q) in enumerate(rows[::-1]):
        main = y == len(rows) - 1
        col = BLUE if main else "#84b9f3"
        a.plot([100 * q["rate"], 100 * q["upper95"]], [y, y], color=col, lw=2 if main else 1.4)
        a.plot(100 * q["rate"], y, "o", ms=7 if main else 5.5, color=col, mec=PAPER, mew=1)
        a.plot(100 * q["upper95"], y, "|", ms=7, mew=1.5, color=col)
        a.annotate(f"{q['hits']} of {q['trials']:,}", (1, y), xycoords=("axes fraction", "data"), xytext=(0, 0), textcoords="offset points", ha="right", va="center", fontsize=6.8, color=INK)
    a.set_yticks(range(len(rows)), [q[0] for q in rows[::-1]])
    a.tick_params(axis="y", length=0, labelcolor=INK)
    a.axvline(3, color=SOFT, lw=0.8)
    a.axvline(10, color=SOFT, lw=0.8)
    a.set_ylim(-0.6, len(rows) + 0.15)
    a.text(3.25, len(rows) - 0.1, "3 %", ha="left", va="center", fontsize=6.8, color=SOFT)
    a.text(10.25, len(rows) - 0.1, "10 %", ha="left", va="center", fontsize=6.8, color=SOFT)
    a.set_xlim(0, max(16, 135 * max(q[1]["upper95"] for q in rows)))
    a.set_xticks([0, 5, 10, 15])
    a.set_xlabel("imagined tests that nature would fake (%)")
    a.set_title("a  Hit rate and its 95 % upper limit")
    for strict, col, size, lab in ((False, "#b6d5f8", 9, "only loosely isolated"), (True, BLUE, 13, "strictly isolated")):
        Q = [q for q in P if (q["isolated"] == "True") == strict and q["isolated_loose"] == "True"]
        b.scatter([f(q, "area_km2") / 1000 for q in Q], [f(q, "depth_k") for q in Q], s=size, color=col, edgecolor=PAPER, linewidth=0.4, label=f"{lab} ({len(Q)})")
    b.plot(real["area_km2"] / 1000, real["depth_k"], "o", ms=8, color=ORANGE, mec=PAPER, mew=1.2)
    b.annotate("the cloud of\n16 October 1980", (real["area_km2"] / 1000, real["depth_k"]), xytext=(0.62, 80), textcoords="data", va="center", fontsize=7.5, weight="bold", path_effects=style.halo(2),
               arrowprops=dict(arrowstyle="-", color=INK, lw=0.7, shrinkB=5))
    b.set_xscale("log")
    b.set_xticks([0.5, 1, 2, 5, 10, 30], ["0.5", "1", "2", "5", "10", "30"])
    b.minorticks_off()
    b.set_xlabel("area (thousand km²)")
    b.set_ylabel("colder than surroundings (K)")
    b.legend(loc="upper left", handletextpad=0.2, borderaxespad=0.1)
    deepest = max([f(q, "depth_k") for q in P if q["isolated_loose"] == "True"] + [real["depth_k"]])
    b.set_ylim(28, max(80, deepest + 6))
    b.set_title(title)
    style.save(fig, OUT / "fig5_placebo.png")


def fig_before():
    """NOAA-6 on the morning of the test: what each pass showed of the place where a natural cloud would have been."""
    import test2_before as t2
    import test2_orbits as orbits
    import test2_version7 as v7
    public = {p["pass_time"]: p["areas"]["corrected"] for p in load("test2_version7.json")["passes"]}
    s5, s7 = t2.read("19801016", "des"), v7.read("19801016")
    place = load("observation.json")["true_position"][f"{HEIGHT:g}"]                        # not where the slanted view shows it
    fig, axs = plt.subplots(1, 2, figsize=(7.1, 3.0), layout="constrained", sharey=True)
    for ax, q, name in zip(axs, load("test2_orbits.json")["passes"], "ab"):
        if "areas" in q:                                                           # the original file: every sample of the full width
            o = orbits.read(orbits.small(q["pass_time"].replace(":", "")))
            rows = np.where(((o["lat"] > 37.5) & (o["lat"] < 45) & (o["lon"] > 84) & (o["lon"] < 95)).any(1))[0]
            rows = slice(rows[0], rows[-1] + 1)
            im = paint(ax, o["lat"][rows], o["lon"][rows], o["t"][rows])
            q = q["areas"]["corrected"]
        else:                                                                      # the public record: version 7 where it shows this pass, else version 5.3
            h = int(q["pass_time"][:2]) + int(q["pass_time"][3:]) / 60
            mine = lambda z: np.where(np.abs(z["hour"] - h) < t2.SAME_PASS, z["t"], np.nan)
            t = np.where(np.isfinite(mine(s7)), mine(s7), mine(s5))
            im = ax.pcolormesh(s7["lon"], s7["lat"], np.ma.masked_invalid(t), shading="nearest", cmap=COLD, vmin=228, vmax=304, rasterized=True)
            ax.text(86.3, 40.2, "not in the public\nfile for this pass", fontsize=7, color=SOFT, ha="center", va="center")
            q = public[q["pass_time"]]
        geo_axes(ax, 84.5, 94.5, 38.6, 44.0, step=(2, 1))
        ax.set_facecolor("#ececec")
        m = np.zeros(patches.GLAT.shape)
        m[tuple(np.array(q["cells"]).T)] = 1
        ax.contour(patches.GLON, patches.GLAT, m, [0.5], colors=ORANGE, linewidths=1.3)
        mark_zero(ax, label=False)
        ax.plot(place["lon"], place["lat"], "o", ms=5, mfc="none", mec=INK, mew=1.1)
        gap = round(q["minutes_before_test"])
        ax.set_title(f"{name}  {q['pass_time']} UTC, {gap // 60} h {gap % 60:02d} min before the test")
        ax.text(0.016, 0.03, f"{100 * q['seen']:.0f} % of the outlined area seen", transform=ax.transAxes, fontsize=7, zorder=8,
                bbox=dict(boxstyle="round,pad=0.25", facecolor=PAPER, edgecolor="none", alpha=0.92))
    axs[0].text(87.4, 42.25, "search area", fontsize=7.5, ha="center")
    axs[1].annotate("place of the cloud\nat 06:34 UTC", (place["lon"], place["lat"]), xytext=(92.45, 39.45), textcoords="data", fontsize=7, ha="center", va="center",
                    path_effects=style.halo(), arrowprops=dict(arrowstyle="-", color=INK, lw=0.7, shrinkB=3))
    bar = fig.colorbar(im, ax=axs, shrink=0.85, pad=0.012, aspect=28)
    bar.set_label("temperature at 11 µm (K)")
    bar.outline.set_visible(False)
    style.save(fig, OUT / "fig4_before.png")


ALL = {"map": fig_map, "days": fig_days, "wind": fig_wind, "before": fig_before, "placebo": fig_placebo}

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name in sys.argv[1:] or ALL:
        ALL[name]()
        print("drew", name)
