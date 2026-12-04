"""Create credited lettered practice exhibits from the two original PDF sheets."""
from argparse import ArgumentParser
from hashlib import sha256
from math import dist
from pathlib import Path

import fitz
from PIL import Image, ImageDraw, ImageFont

SCALE = 3
NAPA_CLIP = (269, 25, 598, 266)
TOPO_CLIP = (490, 1040, 960, 1338)
RULER_CLIP = (714, 1787.5, 969, 1808)
RULER_KM = 117.5  # Points spanning 0–1 km on the source graphic scale.
SITES = {
    "A": ((573.5, 1205.5), (550, 1180), 2673),
    "B": ((882, 1101), (904, 1075), 2219),
    "C": ((878.5, 1294.5), (908, 1278), 2848),
}


def raster(page, clip):
    image = page.get_pixmap(matrix=fitz.Matrix(SCALE, SCALE), clip=fitz.Rect(clip), alpha=False)
    return Image.frombytes("RGB", (image.width, image.height), image.samples)


def make_topo(source, font_file):
    with fitz.open(source) as document:
        page = document[0]
        map_image = raster(page, TOPO_CLIP)
        ruler = raster(page, RULER_CLIP)
    image = Image.new("RGB", (map_image.width, map_image.height + 147), "white")
    image.paste(map_image, (0, 0))
    image.paste(ruler, ((image.width - ruler.width) // 2, map_image.height + 4))
    draw = ImageDraw.Draw(image)
    bold = ImageFont.truetype(font_file, 31)
    small = ImageFont.truetype(font_file, 22)
    ink = "#143647"
    for label, (point, badge, _) in SITES.items():
        x, y = tuple(round((v - shift) * SCALE) for v, shift in zip(point, TOPO_CLIP))
        bx, by = tuple(round((v - shift) * SCALE) for v, shift in zip(badge, TOPO_CLIP))
        draw.line((bx, by, x, y), fill="white", width=9)
        draw.line((bx, by, x, y), fill=ink, width=4)
        draw.ellipse((bx - 25, by - 25, bx + 25, by + 25), fill="white", outline=ink, width=4)
        draw.text((bx, by), label, fill=ink, font=bold, anchor="mm")
    draw.text(
        (image.width // 2, map_image.height + 93),
        "Contour interval 40 ft · National Geodetic Vertical Datum of 1929",
        fill=ink, font=small, anchor="mm",
    )
    draw.text(
        (image.width // 2, map_image.height + 125),
        "USGS and U.S. Forest Service · Kellogg West, Idaho · 1996 edition",
        fill=ink, font=small, anchor="mm",
    )
    return image


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--napa", type=Path, required=True, help="USGS Fact Sheet 2019–3067")
    parser.add_argument("--topo", type=Path, required=True, help="1996 Kellogg West sheet")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--bold-font", default="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with fitz.open(args.napa) as document:
        raster(document[1], NAPA_CLIP).save(args.output / "napa-afterslip.png", optimize=True)
    make_topo(args.topo, args.bold_font).save(args.output / "kellogg-west-topo.png", optimize=True)
    for source in (args.napa, args.topo):
        print(source.name, sha256(source.read_bytes()).hexdigest())
    for left, right in (("B", "A"), ("B", "C")):
        xy_left, _, ft_left = SITES[left]
        xy_right, _, ft_right = SITES[right]
        km = dist(xy_left, xy_right) / RULER_KM
        rise = ft_right - ft_left
        print(f"{left}–{right}: {km:.3f} km, {rise} ft gain, {rise * 0.3048 / (km * 10):.2f}% grade")


if __name__ == "__main__":
    main()
