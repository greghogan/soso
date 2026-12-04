#!/usr/bin/env python3
"""Draw the schematic pulmonary-function exhibit from its analytic curves."""

from html import escape
from math import exp, pi, sin
from pathlib import Path


def expiration(seconds, capacity, tau):
    """Return cumulative expired volume and expiratory flow in L and L/s."""
    scaled = seconds / tau
    decay = exp(-scaled)
    return capacity * (1 - (1 + scaled) * decay), capacity * scaled * decay / tau


def make_plot():
    ink = "#16333b"
    grid = "#c7d5d6"
    models = (
        ("Reference", 4.60, 0.35, 4.5, "#146775", ""),
        ("Slow", 4.40, 0.60, 3.8, "#a24434", "12 8"),
        ("Small", 2.70, 0.34, 3.1, "#494158", "3 6"),
    )
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 400" '
        'width="920" height="400" font-family="DejaVu Sans" role="img" aria-labelledby="title">',
        '<title id="title">Matched model volume–time and flow–volume graphs</title>',
        '<rect width="920" height="400" fill="#fbfdfb"/>',
    ]

    def label(x, y, value, size=20, anchor="start", bold=False):
        weight = ' font-weight="700"' if bold else ""
        parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" '
            f'fill="{ink}"{weight}>{escape(value)}</text>'
        )

    def line(x1, y1, x2, y2, color=grid, width=1):
        parts.append(
            f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" fill="none" '
            f'stroke="{color}" stroke-width="{width}"/>'
        )

    def curve(points, color, dash):
        coordinates = " L".join(f"{x:.1f} {y:.1f}" for x, y in points)
        pattern = f' stroke-dasharray="{dash}"' if dash else ""
        parts.append(
            f'<path d="M{coordinates}" fill="none" stroke="{color}" '
            f'stroke-width="4.2" stroke-linecap="round"{pattern}/>'
        )

    def dot(x, y, color):
        parts.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="#fbfdfb" '
            f'stroke="{color}" stroke-width="2.5"/>'
        )

    label(40, 31, "Expired volume (L)", 23, bold=True)
    label(514, 31, "Flow (L/s)", 23, bold=True)
    xtime = lambda t: 59 + 57.0 * t
    yvolume = lambda v: 291 - 45.2 * v
    xvolume = lambda v: 536 + 68 * v
    yflow = lambda q: 188 - 25.5 * q
    for tick in range(7):
        x = xtime(tick)
        line(x, yvolume(5), x, yvolume(0), ink if tick == 1 else grid)
        label(x, 314, str(tick), 19, "middle")
    for tick in range(6):
        y = yvolume(tick)
        line(xtime(0), y, xtime(6), y, ink if tick == 0 else grid)
        label(44, y+6, str(tick), 19, "end")
    for tick in range(6):
        x = xvolume(tick)
        line(x, yflow(5), x, yflow(-5))
        label(x, 336, str(tick), 19, "middle")
    for tick in (-4, -2, 0, 2, 4):
        y = yflow(tick)
        line(xvolume(0), y, xvolume(5), y, ink if tick == 0 else grid)
        label(522, y+6, str(tick).replace("-", "−"), 19, "end")
    label(230, 342, "Time after onset (s)", 21, "middle")
    label(705, 362, "Expired volume (L)", 21, "middle")
    label(870, 80, "Expiration", 17, "end")
    label(870, 309, "Inspiration", 17, "end")

    for index, (name, capacity, tau, inspiratory_peak, color, dash) in enumerate(models):
        values = [expiration(step / 40, capacity, tau) for step in range(241)]
        curve([(xtime(step / 40), yvolume(volume))
               for step, (volume, _) in enumerate(values)], color, dash)
        volume_at_one, _ = expiration(1, capacity, tau)
        dot(xtime(1), yvolume(volume_at_one), color)
        expiratory_limb = [(xvolume(v), yflow(q)) for v, q in values]
        expiratory_limb.append((xvolume(capacity), yflow(0)))
        inspiratory_limb = [
            (xvolume(capacity * (1 - u / 90)), yflow(-inspiratory_peak * sin(pi * u / 90)))
            for u in range(1, 91)
        ]
        curve(expiratory_limb + inspiratory_limb, color, dash)
        x = 56 + index * 139
        curve([(x, 372), (x + 32, 372)], color, dash)
        label(x + 39, 378, name, 18)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    Path(__file__).with_name("flow-volume-models.svg").write_text(make_plot())
