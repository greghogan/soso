"""Draw the two jig views for the synthetic six-landmark practice."""
from pathlib import Path

LANDMARKS = [(0, 0, 0), (2, 0, 0), (2, 2, 0), (2, 2, 2), (0, 2, 2), (0, 4, 2)]
INK = "#172e39"
BLUE = "#12677c"
RULE = "#8a9bab"
PAPER = "#f3f6f6"


def draw_view(title, projection, dx, dy, annotations):
    scale = 41
    points = [projection(x, y, z) for x, y, z in LANDMARKS]
    drawn = [(dx + x * scale, dy - y * scale) for x, y in points]
    outline = " ".join(f"{x:g},{y:g}" for x, y in drawn)
    elements = [
        f'<text x="{dx}" y="46" class="heading">{title}</text>',
        f'<path d="M{dx-12},{dy+19}H{dx+200}" stroke="{RULE}" stroke-width="1"/>',
        f'<polyline points="{outline}" fill="none" stroke="{BLUE}" stroke-width="7"'
        ' stroke-linecap="round" stroke-linejoin="round"/>',
    ]
    for index, label, offset_x, offset_y in annotations:
        x, y = drawn[index]
        elements.append(f'<circle cx="{x:g}" cy="{y:g}" r="5" fill="white" stroke="{INK}" stroke-width="2"/>')
        elements.append(f'<text x="{x+offset_x:g}" y="{y+offset_y:g}">{label}</text>')
    return elements


def main():
    body = draw_view(
        "Front · x and z", lambda x, y, z: (x, z), 62, 176,
        [(0, "A", -20, 23), (1, "B/C", 12, 22), (3, "D", 12, -10), (4, "E/F", -13, -14)],
    )
    body += draw_view(
        "Side · y and z", lambda x, y, z: (y, z), 293, 176,
        [(0, "A/B", -34, 23), (2, "C", 13, 23), (3, "D/E", -21, -15), (5, "F", 12, -12)],
    )
    body += draw_view(
        "Oblique view", lambda x, y, z: (x + 0.6 * y, z + 0.28 * y), 553, 190,
        [(0, "A", -20, 20), (1, "B", 1, 27), (2, "C", 9, 17),
         (3, "D", 11, 8), (4, "E", -27, -11), (5, "F", 12, 4)],
    )
    header = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 790 245" fill="{INK}">'
        '<style>text{font-family:DejaVu Sans,sans-serif;font-size:21px;font-weight:600}'
        '.heading{font-size:22px;font-weight:700}</style>'
        f'<rect x="1" y="1" width="788" height="243" rx="11" fill="{PAPER}"/>'
    )
    path = Path(__file__).with_name("figures") / "six-landmark-views.svg"
    path.write_text("\n".join([header, *body, "</svg>"]) + "\n")


if __name__ == "__main__":
    main()
