"""Rebuild the Jason-3 and Aqua MODIS charts and the CloudSat crop.

Use Python with matplotlib, netCDF4 and Pillow. The source URLs and original
hashes are recorded in image-selection.md.
"""
from argparse import ArgumentParser
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import MultipleLocator, FuncFormatter
from netCDF4 import Dataset
import numpy as np
from PIL import Image, ImageDraw, ImageFont

INK = "#173542"
TEAL = "#286b79"
ORANGE = "#a4542a"


def new_plot(size):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.labelcolor": INK, "axes.edgecolor": INK,
                         "text.color": INK, "xtick.color": INK, "ytick.color": INK,
                         "axes.titlecolor": INK, "figure.dpi": 200})
    return plt.subplots(figsize=size, layout="constrained")


def plot_wave(source, target):
    fig, ax = new_plot((8.9, 4.8))
    with Dataset(source) as file:
        assert (file.platform, file.cycle_number, file.relative_pass_number) == ("Jason-3", 159, 113)
        lat = np.asarray(file["lat"][:])
        values = file["swh_adjusted"][:]
        quality = np.asarray(file["swh_quality"][:])
        good = (quality == 3) & ~np.ma.getmaskarray(values)
        height = np.asarray(values)
    ax.scatter(lat[good], height[good], s=7, color=TEAL, alpha=.55, edgecolors="none", zorder=3)
    for letter, lower, upper in (("A", -62, -55), ("B", -2, 2), ("C", 24, 32)):
        selected = good & (lat >= lower) & (lat <= upper)
        median = np.median(height[selected])
        ax.axvspan(lower, upper, facecolor="#ede1d0", alpha=.78, zorder=0)
        ax.hlines(median, lower, upper, color=ORANGE, linewidth=3.2, zorder=4)
        ax.text((lower + upper) / 2, 7.75, letter, ha="center", va="top",
                fontsize=13, fontweight="bold")
        print(letter, int(selected.sum()), f"{median:.3f} m")
    ax.set(xlim=(-65, 65), ylim=(0, 8.15), ylabel="Significant wave height (m)", xlabel="Latitude along pass")
    ax.xaxis.set_major_locator(MultipleLocator(20))
    ax.xaxis.set_major_formatter(FuncFormatter(
        lambda value, _: f"{abs(value):g}°{'S' if value < 0 else 'N'}" if value else "0°"))
    ax.yaxis.set_major_locator(MultipleLocator(1))
    ax.grid(axis="y", linewidth=.65, color="#d4dddd")
    ax.set_title("Ocean waves along a Jason-3 pass", loc="left", fontsize=18, fontweight="bold", pad=24)
    ax.text(0, 1.023, "June 6, 2020 · dots with good quality flag · bars show segment medians",
            transform=ax.transAxes, fontsize=10, color=TEAL)
    fig.savefig(target, facecolor="white")
    plt.close(fig)


def plot_sst(source, target):
    rows = []
    with source.open(newline="") as input_file:
        reader = csv.DictReader(input_file)
        assert next(reader)["sstMask"] == "degree_C"
        for row in reader:
            assert row["time"] == "2023-07-16T00:00:00Z"
            rows.append(tuple(float(row[key]) for key in ("latitude", "longitude", "sstMask")))
    ys = sorted({row[0] for row in rows})
    xs = sorted({row[1] for row in rows})
    value = {(lat, lon): temp for lat, lon, temp in rows}
    grid = np.array([[value[lat, lon] for lon in xs] for lat in ys])
    colors = ["#28476d", "#437e91", "#78b5a6", "#e1d787", "#d46d47", "#9d2f38"]
    color = LinearSegmentedColormap.from_list("ocean-temperature", colors)
    color.set_bad("#d0d4d6")
    fig, ax = new_plot((8.9, 5.5))
    mesh = ax.pcolormesh(xs, ys, grid, vmin=12, vmax=31, cmap=color, shading="nearest")
    for name, pair in (("A", (40.02083, -64.93749)), ("B", (40.89583, -68.14583))):
        lat, lon = pair
        print(name, f"{lat:.5f}, {lon:.5f}", f"{value[pair]:.3f} °C")
        ax.scatter(lon, lat, marker="o", s=47, color=INK, edgecolor="white", zorder=5)
        ax.text(lon+0.45, lat+0.65, name, fontweight="bold", color=INK,
                bbox=dict(boxstyle="round,pad=.2", fc="white", ec=INK, lw=.8), zorder=6)
    fig.colorbar(mesh, ax=ax, label="Sea-surface skin temperature (°C)",
                 extend="both", ticks=[12, 16, 20, 24, 28, 31], fraction=.068)
    ax.set(xlim=(-81, -49), ylim=(25, 46), ylabel="Latitude", xlabel="Longitude")
    ax.xaxis.set_major_locator(MultipleLocator(5))
    ax.yaxis.set_major_locator(MultipleLocator(5))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{-value:g}°W"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}°N"))
    ax.set_title("July 2023 sea-surface temperature", loc="left", fontsize=18, fontweight="bold", pad=23)
    ax.text(0, 1.023, "Aqua MODIS monthly mean · gray is land or no valid retrieval",
            transform=ax.transAxes, fontsize=10, color=TEAL)
    fig.savefig(target, facecolor="white")
    plt.close(fig)


def combine_ceres(shortwave, longwave, font_file, target):
    plate = Image.new("RGB", (2860, 3854), "white")
    draw = ImageDraw.Draw(plate)
    font = ImageFont.truetype(font_file, 59)
    for i, (source, title) in enumerate(zip(
        (shortwave, longwave), ("A · Reflected shortwave", "B · Outgoing longwave")
    )):
        with Image.open(source) as image:
            if image.size != (3300, 2550):
                raise ValueError(f"Unexpected CERES image dimensions: {source}")
            plate.paste(image.crop((220, 415, 3080, 2250)), (0, i * 1927 + 92))
        draw.text((21, i * 1927 + 8), title, fill=INK, font=font)
    plate.save(target, optimize=True)


def compose_cloudsat(source, font_file, target):
    with Image.open(source) as image:
        if image.size != (1728, 1108):
            raise ValueError("Unexpected PIA12179 dimensions")
        plan = image.crop((0, 0, 866, 859))
        plan.thumbnail((425, 425), Image.Resampling.LANCZOS)
        curtain = image.crop((0, 863, 866, 1108))
    canvas = Image.new("RGB", (866, 690), "white")
    canvas.paste(plan, (0, 0))
    canvas.paste(curtain, (0, 445))
    draw = ImageDraw.Draw(canvas)
    title = ImageFont.truetype(font_file, 25)
    note = ImageFont.truetype(font_file, 20)
    draw.text((457, 108), "Aqua MODIS infrared", fill=INK, font=title)
    draw.text((457, 153), "Red line: CloudSat track", fill=INK, font=note)
    draw.text((457, 254), "CloudSat radar curtain", fill=INK, font=title)
    draw.text((457, 299), "Echo strength in dBZ", fill=INK, font=note)
    draw.text((457, 339), "South at left · North at right", fill=INK, font=note)
    canvas.save(target, optimize=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--waves", type=Path, required=True)
    parser.add_argument("--temperature", type=Path, required=True)
    parser.add_argument("--cloudsat", type=Path, required=True)
    parser.add_argument("--shortwave", type=Path, required=True)
    parser.add_argument("--longwave", type=Path, required=True)
    parser.add_argument("--bold-font", required=True, help="Path to the bold sans-serif used for plate labels")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    plot_wave(args.waves, args.output / "jason3-wave-track.png")
    plot_sst(args.temperature, args.output / "aqua-sst-jul23.png")
    compose_cloudsat(args.cloudsat, args.bold_font, args.output / "bill-cloudsat-aqua.png")
    combine_ceres(args.shortwave, args.longwave, args.bold_font, args.output / "ceres-aqua-flux-20110318.png")


if __name__ == "__main__":
    main()
