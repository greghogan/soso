#!/usr/bin/env python3
"""Regenerate the Newton exhibit from its original KVWX Level II volume."""
import argparse
from hashlib import file_digest
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patheffects import Stroke, Normal
import numpy as np
from pyproj import Geod
import xarray as xr
import xradar  # registers the nexradlevel2 engine


VOLUME_HASH = "c3ea1cd01af21bd008db949ab8ab5f0e52c39eb4d2ee516d317ceee0d4abf76e"
NEWTON_LON_LAT = (-88.1643631, 38.9872523)  # USGS GNIS 2395228, city centroid
EXTENT = (-7, 7, -8.5, 5.5)  # km relative to Newton in the radar-centered map
MISSING = "#e6e6e6"
PRODUCTS = (
    ("DBZH", 0, "A · Reflectivity", "dBZ", [0, 20, 35, 45, 50, 55, 70],
     ["#f6f0bb", "#dfc674", "#aea350", "#687c60", "#3a4e66", "#251d40"]),
    ("VRADH", 1, "B · Base velocity", "m/s", [-30, -20, -10, 0, 10, 20, 30],
     ["#135757", "#4b9791", "#b9ded8", "#f5d7b7", "#da8751", "#8d381d"]),
    ("RHOHV", 0, "C · Correlation coefficient", "dimensionless", [0, .85, .88, .91, .94, .97, 1],
     ["#301345", "#5c276d", "#884481", "#af7597", "#d9acb6", "#f9e9e8"]),
)


def gate_edges(sweep, field, origin_x, origin_y):
    """Plot the native gates without interpolation or velocity dealiasing."""
    azimuth = np.deg2rad(sweep.azimuth.values)
    bearing = np.arctan2(origin_x, origin_y)
    # The crop is near Newton, well inside a 12-degree sector and 15 km of range.
    angle_difference = np.arctan2(np.sin(azimuth - bearing), np.cos(azimuth - bearing))
    rays = np.flatnonzero(np.abs(angle_difference) < np.deg2rad(12))
    ranges = sweep.range.values
    gates = np.flatnonzero(np.abs(ranges / 1000 - np.hypot(origin_x, origin_y)) < 15)
    rays = rays[np.argsort(angle_difference[rays])]
    angles = bearing + angle_difference[rays]
    azimuth_edges = center_to_edges(angles)
    spacing = ranges[1] - ranges[0]
    ranges = np.r_[ranges[gates] - spacing / 2, ranges[gates[-1]] + spacing / 2]
    elevation = np.deg2rad(center_to_edges(sweep.elevation.values[rays]))[:, None]
    radius = 6371000 * 4 / 3
    distance = radius * np.arctan2(ranges * np.cos(elevation), radius + ranges * np.sin(elevation))
    x = np.sin(azimuth_edges[:, None]) * distance / 1000 - origin_x
    y = np.cos(azimuth_edges[:, None]) * distance / 1000 - origin_y
    values = sweep[field].values[np.ix_(rays, gates)]
    return x, y, values


def center_to_edges(centers):
    middle = (centers[1:] + centers[:-1]) / 2
    return np.r_[2 * centers[0] - middle[0], middle, 2 * centers[-1] - middle[-1]]


def paint_product(fig, ax, sweep, product, origin_x, origin_y):
    field, _, title, unit, bounds, colors = product
    x, y, values = gate_edges(sweep, field, origin_x, origin_y)
    cmap = ListedColormap(colors)
    cmap.set_bad(MISSING)
    norm = BoundaryNorm(bounds, cmap.N, clip=True)
    ax.pcolormesh(x, y, values, cmap=cmap, norm=norm, antialiased=False, rasterized=True)
    left, right, bottom, top = EXTENT
    ax.set(xlim=(left, right), ylim=(bottom, top), aspect="equal", xticks=[], yticks=[])
    ax.set_facecolor(MISSING)
    ax.set_title(title, loc="left", fontsize=9, fontweight="bold")
    ax.scatter([0], [0], s=15, c="black", edgecolor="white", linewidth=0.75, zorder=3)
    ax.text(-.5, .3, "Newton", ha="right", va="bottom", fontsize=7, color="black",
            path_effects=[Stroke(linewidth=2, foreground="white"), Normal()])
    ax.plot([left + .7, left + 2.7], [bottom + .7, bottom + .7], color="black", linewidth=1.6,
            path_effects=[Stroke(linewidth=3, foreground="white"), Normal()])
    ax.text(left + 1.7, bottom + 1, "2 km", ha="center", fontsize=7,
            path_effects=[Stroke(linewidth=2, foreground="white"), Normal()])
    ax.text(right - .8, top - 1, "↑ N", ha="right", fontsize=7,
            path_effects=[Stroke(linewidth=2, foreground="white"), Normal()])
    if field == "VRADH":
        for label, gate, offset in [
            ("−", (-1.94, -3.15), (-14, -12)),
            ("+", (.56, -1.36), (13, 2)),
        ]:
            ax.annotate(label, xy=gate, xytext=offset, textcoords="offset points",
                        ha="center", va="center", fontsize=8, color="black",
                        bbox={"boxstyle": "round,pad=.15", "fc": "white", "ec": "#555555"},
                        arrowprops={"arrowstyle": "-", "color": "black", "linewidth": .75})

    bar = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), ax=ax, orientation="horizontal",
                       ticks=bounds, extend="both" if field != "RHOHV" else "neither",
                       fraction=.085, pad=.072, aspect=20)
    bar.ax.set_xticklabels([f"{value:g}" for value in bounds])
    bar.ax.tick_params(labelsize=7, length=2, pad=2)
    bar.set_label(unit, fontsize=7, labelpad=2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("volume", type=Path)
    parser.add_argument("svg", type=Path)
    args = parser.parse_args()
    with args.volume.open("rb") as original:
        if file_digest(original, "sha256").hexdigest() != VOLUME_HASH:
            parser.error("expected the original KVWX 2026-06-21 21:08:38 UTC volume")

    data = xr.open_datatree(args.volume, engine="nexradlevel2", sweep=[0, 1], first_dim="time")
    azimuth, _, distance = Geod(ellps="WGS84").inv(data.longitude.item(), data.latitude.item(),
                                                 *NEWTON_LON_LAT)
    azimuth = np.deg2rad(azimuth)
    distance /= 1000
    origin_x, origin_y = distance * np.sin(azimuth), distance * np.cos(azimuth)

    matplotlib.rcParams.update({"svg.hashsalt": "soso-newton", "svg.fonttype": "path",
                                "font.family": "DejaVu Sans"})
    fig, axes = plt.subplots(1, 3, figsize=(7.25, 2.9))
    fig.subplots_adjust(left=.015, right=.985, bottom=.20, top=.90, wspace=.08)
    for ax, product in zip(axes, PRODUCTS, strict=True):
        sweep = data[f"sweep_{product[1]}"].dataset
        paint_product(fig, ax, sweep, product, origin_x, origin_y)

    fig.text(.015, .022, "Light gray = no data. B: negative = toward KVWX; positive = away.",
             fontsize=8)
    fig.savefig(args.svg, format="svg", dpi=300, metadata={"Date": None})


if __name__ == "__main__":
    main()
