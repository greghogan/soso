"""Render the original Junkyard Challenge build drawings as SVG."""
import argparse
from html import escape
from pathlib import Path

EVENT = Path(__file__).resolve().parents[2]
INK, TEAL, GOLD = "#123246", "#226866", "#865429"
PALE, BLUE, SKY = "#f5e8d8", "#e1edef", "#dbeeed"
DARK, LIGHT, WHITE = "#102b3d", "#bfe4df", "#f2f8f6"


def text(x, y, value, size=17, color=INK, align="start", bold=False):
    weight = ' font-weight="700"' if bold else ""
    return (f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
            f'text-anchor="{align}"{weight}>{escape(value)}</text>')


def line(x1, y1, x2, y2, color=INK, width=2, dashed=False, arrow=False):
    dash = ' stroke-dasharray="7 5"' if dashed else ""
    tip = ' marker-end="url(#arrow)"' if arrow else ""
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{color}" stroke-width="{width}"{dash}{tip}/>')


def rect(x, y, width, height, fill=BLUE, stroke=INK, radius=0):
    return (f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="2"/>')


def circle(x, y, radius, fill=WHITE, stroke=INK):
    return f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'


def shape(points, fill, stroke=INK, width=2):
    coordinates = " ".join(f"{x},{y}" for x, y in points)
    return f'<polygon points="{coordinates}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round"/>'


def draw(output, name, title, height, elements):
    output.mkdir(parents=True, exist_ok=True)
    defs = ('<defs><marker id="arrow" viewBox="0 0 10 8" markerWidth="6" markerHeight="6" '
            'refX="9" refY="4" orient="auto"><path d="M0 0 L10 4 L0 8Z" fill="context-stroke"/>'
            '</marker></defs>')
    data = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 740 {height}" role="img" '
        'font-family="DejaVu Sans, sans-serif">'
        f'<title>{escape(title)}</title>{defs}' + "".join(elements) + "</svg>\n"
    )
    (output / f"{name}.svg").write_text(data, encoding="utf-8")


def torque(output):
    items = [
        text(25, 26, "READ THE SLIDER AT ONE LEVEL MARK", 21, bold=True),
        line(143, 97, 677, 97, INK, 10),
        shape([(335, 98), (300, 147), (370, 147)], BLUE),
        circle(335, 97, 7, WHITE),
        line(188, 97, 188, 168, TEAL, 3),
        line(188, 163, 153, 197, TEAL, 3),
        line(188, 163, 223, 197, TEAL, 3),
        shape([(139, 194), (154, 235), (222, 235), (237, 194)], SKY, TEAL),
        rect(575, 61, 34, 43, PALE, GOLD, 3),
        line(592, 109, 592, 154, GOLD, 3, arrow=True),
        line(188, 237, 188, 270, TEAL, 3, arrow=True),
        line(335, 141, 335, 230, INK, 1, dashed=True),
        line(400, 112, 400, 219, TEAL, 2, dashed=True),
        line(493, 112, 493, 219, TEAL, 2, dashed=True),
        line(592, 157, 592, 219, TEAL, 2, dashed=True),
        line(336, 213, 676, 213, INK, 2, arrow=True),
        text(188, 217, "Cradle", 16, align="middle", bold=True),
        text(335, 170, "Pivot", 15, align="middle", bold=True),
        text(400, 244, "Empty", 16, align="middle"),
        text(493, 244, "Check mass", 16, align="middle"),
        text(592, 244, "Unknown", 16, align="middle"),
        text(676, 274, "Slider position →", 17, align="end", bold=True),
        text(37, 272, "Load force", 16, TEAL, bold=True),
        text(627, 58, "Captive", 15, GOLD, bold=True),
        text(627, 77, "slider", 15, GOLD, bold=True),
    ]
    draw(output, "torque", "Suspended load, beam pivot and three slider readings", 294, items)


def frame(output):
    items = [
        text(22, 27, "ELEVATION ALONG THE BEAM", 19, bold=True),
        text(432, 27, "TOP VIEW AT THE CRADLE", 19, bold=True),
        line(400, 37, 400, 321, TEAL, 1),
        rect(42, 282, 318, 12),
        rect(284, 65, 21, 217),
        shape([(300, 63), (212, 63), (297, 120)], BLUE),
        line(90, 70, 354, 70, INK, 6),
        circle(212, 70, 7, PALE),
        line(184, 70, 184, 122, TEAL, 2),
        line(184, 121, 123, 257, TEAL, 3),
        line(184, 121, 246, 257, TEAL, 3),
        rect(107, 99, 153, 157, SKY, TEAL, 5),
        line(101, 257, 267, 257, TEAL, 5),
        text(183, 171, "Maximum", 15, align="middle", bold=True),
        text(183, 191, "250 mm tall", 15, align="middle"),
        line(70, 72, 70, 281, TEAL, 1),
        text(58, 101, "365", 15, TEAL, "end"),
        text(48, 270, "45", 15, TEAL, "end"),
        line(142, 301, 288, 301, INK, 1),
        text(215, 323, "Tower stays on reference side", 15, align="middle"),
        rect(460, 113, 236, 124, "none", INK, 2),
        rect(504, 53, 82, 246, SKY, TEAL, 5),
        rect(638, 125, 13, 13, PALE, GOLD),
        rect(638, 213, 13, 13, PALE, GOLD),
        line(460, 175, 691, 175, INK, 2, dashed=True),
        circle(574, 175, 6, PALE),
        line(608, 89, 608, 262, TEAL, 1, dashed=True),
        text(545, 161, "Up to", 15, align="middle"),
        text(545, 198, "1000 mm", 15, align="middle", bold=True),
        text(535, 321, "Payload crosses the beam", 15, TEAL, align="middle"),
        text(682, 274, "Tower posts", 15, GOLD, "end"),
        line(681, 256, 649, 226, GOLD, 2, arrow=True),
    ]
    draw(output, "mass-frame", "Braced cantilever clears a long suspended object in two views", 344, items)


def gates(output):
    base, scale = 236, 7
    limit_dime = base - 19.5 * scale
    limit_nickel = base - 22.7 * scale
    items = [
        text(24, 27, "DIAMETER AT THE ROLLING SURFACE", 20, bold=True),
        line(59, base, 687, base, INK, 3),
    ]
    for x, name, diameter, fill in [
        (175, "Dime", 17.91, SKY), (362, "Nickel", 21.21, BLUE), (553, "Quarter", 24.26, PALE)
    ]:
        radius = diameter * scale / 2
        items.extend([
            circle(x, base - radius, radius, fill),
            text(x, base - radius + 5, name, 19, align="middle", bold=True),
            text(x, 264, f"{diameter:.2f} mm", 18, align="middle"),
        ])
    items.extend([
        line(55, limit_dime, 681, limit_dime, TEAL, 2, dashed=True),
        line(55, limit_nickel, 681, limit_nickel, GOLD, 2, dashed=True),
        text(684, limit_dime + 16, "19.5", 15, TEAL, "end", True),
        text(684, limit_nickel - 9, "22.7", 15, GOLD, "end", True),
    ])
    draw(output, "coin-gates", "Mint coin diameters compared with the two nominal window heights", 285, items)


def track(output):
    items = [
        text(24, 27, "DOWNHILL ALONG THE BACKING", 20, bold=True),
        text(575, 27, "CROSS-SECTION", 18, bold=True),
        rect(75, 63, 420, 104, BLUE, INK, 4),
        shape([(60, 96), (91, 96), (91, 126), (60, 126)], PALE, GOLD),
        rect(143, 131, 83, 37, WHITE, TEAL),
        rect(273, 125, 83, 43, WHITE, TEAL),
        line(75, 169, 503, 169, INK, 4),
        text(64, 83, "Hopper", 15, GOLD, bold=True),
        text(157, 116, "65 mm", 15, TEAL, bold=True),
        text(288, 109, "65 mm", 15, TEAL, bold=True),
        line(92, 200, 139, 200, TEAL, 2, arrow=True),
        text(112, 222, "55 mm", 14, TEAL, "middle"),
        line(225, 200, 271, 200, TEAL, 2, arrow=True),
        text(248, 222, "36 mm", 14, TEAL, "middle"),
        line(186, 144, 186, 250, TEAL, 2, arrow=True),
        line(315, 143, 315, 250, TEAL, 2, arrow=True),
        line(495, 170, 495, 250, TEAL, 2, arrow=True),
        line(506, 107, 532, 107, INK, 2, arrow=True),
        rect(142, 257, 87, 36, SKY, TEAL, 4),
        rect(271, 257, 87, 36, SKY, TEAL, 4),
        rect(451, 257, 87, 36, PALE, GOLD, 4),
        text(184, 281, "DIMES", 14, align="middle", bold=True),
        text(314, 281, "NICKELS", 14, align="middle", bold=True),
        text(494, 281, "QUARTERS", 13, align="middle", bold=True),
        line(560, 51, 560, 288, TEAL, 1),
        line(615, 151, 639, 54, INK, 5),
        line(614, 151, 625, 201, TEAL, 1, dashed=True),
        line(594, 201, 627, 201, INK, 5),
        line(600, 198, 625, 97, GOLD, 7),
        line(641, 151, 670, 151, TEAL, 2, arrow=True),
        text(647, 111, "Backing", 14, bold=True),
        text(584, 229, "Rolling ledge", 15, bold=True),
        text(586, 259, "Open discharge", 15, TEAL),
        text(586, 279, "behind backing", 15, TEAL),
    ]
    draw(output, "coin-track", "Coin route with two windows and a cross section through the rail", 314, items)


def cover(output):
    items = [
        rect(0, 0, 740, 740, DARK, DARK),
        *[line(x, 130, x, 645, "#24475a", 1) for x in range(46, 701, 51)],
        *[line(46, y, 699, y, "#24475a", 1) for y in range(130, 646, 51)],
        shape([(351, 316), (288, 415), (424, 415)], "#224c5d", LIGHT, 3),
        line(86, 314, 647, 314, LIGHT, 10),
        circle(351, 314, 14, WHITE, "#23585a"),
        rect(527, 259, 60, 62, "#d9b486", LIGHT, 5),
        line(168, 314, 168, 375, LIGHT, 3),
        line(168, 370, 113, 443, LIGHT, 3),
        line(168, 370, 226, 443, LIGHT, 3),
        shape([(88, 449), (108, 500), (225, 500), (244, 449)], "#34696c", LIGHT, 3),
        shape([(288, 456), (674, 527), (674, 549), (288, 478)], "#365b6a", LIGHT, 2),
        circle(317, 442, 20, "#dbc4a7", LIGHT),
        circle(417, 451, 27, "#dce8e7", LIGHT),
        circle(555, 466, 33, "#dbc4a7", LIGHT),
        line(354, 487, 354, 548, LIGHT, 3, True),
        line(488, 509, 488, 564, LIGHT, 3, True),
        line(644, 546, 644, 580, LIGHT, 3, True),
        rect(313, 550, 81, 48, "#376769", LIGHT, 4),
        rect(447, 566, 81, 48, "#376769", LIGHT, 4),
        rect(603, 582, 81, 48, "#8b663f", LIGHT, 4),
    ]
    draw(output, "build-cover", "Mechanical balance above an inclined three-bin coin track", 740, items)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=EVENT / "assets/diagrams")
    output = parser.parse_args().output
    for render in (cover, frame, gates, torque, track):
        render(output)


if __name__ == "__main__":
    main()
