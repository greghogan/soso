"""Half-size section of a sloping panel with a through window. Units mm."""
from math import hypot
import cadquery as cq

TOP = 260.0
THROAT = 90.0
RISE = 120.0
SCALE = 0.5
DEPTH = 10.0
RIM = 3.2
RELIEF = 1.5                # Blunt the thin ends, preserving slope.

run = (TOP - THROAT) * SCALE / 2
h = RISE * SCALE
k = 1 - RIM * hypot(run, h) / (run * h)
assert min(run, h) * k > 2 * RIM and 0 < RELIEF < RIM
outline = [(0, 0), (run * (1 - RELIEF / h), 0),
           (run * (1 - RELIEF / h), RELIEF), (RELIEF, h * (1 - RELIEF / run)),
           (0, h * (1 - RELIEF / run))]
window = [(RIM, RIM), (run * (k - RIM / h), RIM), (RIM, h * (k - RIM / run))]
part = (cq.Workplane("XY").polyline(outline).close().extrude(DEPTH)
        .cut(cq.Workplane("XY").polyline(window).close().extrude(DEPTH)
             .edges("|Z").fillet(2)))
