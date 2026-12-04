"""Plot the two screened NOAA-20 soundings used in the Remote Sensing C guide.

Use netCDF4, NumPy and matplotlib. Pass the exact granule identified in
image-selection.md, then the path for the reviewed SVG.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import NullLocator, ScalarFormatter
from netCDF4 import Dataset
import numpy as np

DIGEST = "71c124413f709b5bfafeb3620553581024747d5962f00a032310ddc1ee2b69f4"
ROWS = (("A", 59, "#155a67", "-", "o"), ("B", 89, "#9c4a26", "--", "s"))
INK = "#173542"
GRID = "#d4dfe1"


def plot(granule, target):
    if sha256(granule.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("The source granule does not match the reviewed NOAA original.")
    plt.rcParams.update({"svg.fonttype": "none", "svg.hashsalt": "soso-rsc-nucaps",
                         "font.family": "DejaVu Sans", "font.size": 10,
                         "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": INK,
                         "xtick.color": INK, "ytick.color": INK})
    fig, (whole, zoom) = plt.subplots(1, 2, figsize=(8.2, 4.25))
    fig.subplots_adjust(left=.095, right=.974, top=.836, bottom=.16, wspace=.30)
    fig.text(.095, .946, "An inversion over the high Arctic", fontsize=17, weight="bold")
    fig.text(.095, .900, "NOAA-20 · CrIS + ATMS · November 29, 2026 · both profiles accepted",
             fontsize=10.5, color="#36525a")

    with Dataset(granule) as data:
        if data.platform != "NOAA-20" or data["Quality_Flag"][55] != 1:
            raise ValueError("Unexpected platform or screening example.")
        for label, index, color, style, marker in ROWS:
            if data["Quality_Flag"][index] != 0:
                raise ValueError(f"Profile {label} failed quality screening.")
            p = data["Pressure"][index]
            t = data["Temperature"][index]
            surface = data["Surface_Pressure"][index]
            valid = (p < surface) & (p >= 100) & ~np.ma.getmaskarray(t)
            whole.plot(t[valid], p[valid], color=color, linestyle=style, linewidth=1.9)
            lower = valid & (p >= 800)
            zoom.plot(t[lower], p[lower], color=color, linestyle=style, linewidth=1.9,
                      marker=marker, markersize=3.5, markerfacecolor="white",
                      label=f"{label} · {float(data['Latitude'][index]):.2f}°N, "
                            f"{abs(float(data['Longitude'][index])):.2f}°W")

    for panel in (whole, zoom):
        panel.grid(color=GRID, linewidth=.65)
        panel.set_xlabel("Retrieved air temperature (K)", labelpad=5)
        panel.tick_params(length=3)
        panel.spines[["top", "right"]].set_visible(False)
    whole.set_title("100–1,050 hPa", loc="left", weight="bold", pad=7)
    whole.set_ylabel("Pressure (hPa)", labelpad=7)
    whole.set_yscale("log")
    whole.set(ylim=(1050,100), xlim=(207,266), xticks=[210,220,230,240,250,260],
              yticks=[100,200,300,500,700,1000])
    whole.yaxis.set_major_formatter(ScalarFormatter())
    whole.yaxis.set_minor_locator(NullLocator())

    zoom.set_title("Lower atmosphere · linear scale", loc="left", weight="bold", pad=7)
    zoom.set(ylim=(1040,800), xlim=(253,264), yticks=[800,850,900,950,1000])
    zoom.legend(loc="lower right", fontsize=8.8, frameon=True, framealpha=.96,
                borderpad=.55, labelspacing=.42)
    fig.savefig(target, facecolor="white", metadata={"Date": None})
    plt.close(fig)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("granule", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    plot(args.granule, args.output)
