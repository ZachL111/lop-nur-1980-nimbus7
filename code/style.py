"""Shared look of the figures: one blue ramp for cold, three series colours, plain axes."""
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

INK, SOFT, HAIR, PAPER = "#191919", "#666666", "#dcdcdc", "#ffffff"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
RAMP = ["#f4f8fd", "#cce3fd", "#b6d5f8", "#9dc8f7", "#84b9f3", "#6aabf1", "#519ced", "#338ced", "#257de0", "#2370cd", "#1b64be", "#1757ac", "#0f4a96", "#0e3d7e"]
COLD = LinearSegmentedColormap.from_list("cold", RAMP[::-1])            # low temperature = dark
ORDER = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"]          # ordered steps, light to dark

mpl.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 7.5, "axes.titlesize": 8, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.labelsize": 7.5, "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7, "text.color": INK, "axes.labelcolor": SOFT,
    "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": "#b5b5b5", "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "xtick.major.size": 2.5, "ytick.major.size": 2.5, "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
    "figure.facecolor": PAPER, "axes.facecolor": PAPER, "savefig.dpi": 300, "pdf.fonttype": 42, "svg.hashsalt": "lopnur",
    "axes.grid": False, "grid.color": HAIR, "grid.linewidth": 0.5, "lines.linewidth": 1.5, "lines.solid_capstyle": "round"})


def halo(width=2.0):
    import matplotlib.patheffects as pe
    return [pe.withStroke(linewidth=width, foreground=PAPER)]


def save(fig, path):
    fig.savefig(path, metadata={"Software": None})
    plt.close(fig)
