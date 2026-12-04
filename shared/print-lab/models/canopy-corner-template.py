"""Ping Pong Parachute B and C · dry layout aid for the flat canopy pattern."""
import math

import cadquery as cq

# All sizes in mm. Each leg follows one edge of the starting square.
SQUARE = 360.0          # cut film width, retained across opposite flats
SETBACK = 105.0         # length along each edge in the guide's rounded pattern
BORDER = 12.0           # measured perpendicular to each of the three sides
THICKNESS = 2.4
WINDOW_RADIUS = 4.0     # smooth finger opening for lifting the stencil

assert 0 < SETBACK < SQUARE / 2
# Along the hypotenuse, an offset of BORDER changes x + y by sqrt(2) * BORDER.
inner_end = SETBACK - BORDER * (1 + math.sqrt(2))
assert inner_end - BORDER > WINDOW_RADIUS * (2 + math.sqrt(2))
outer = [(0, 0), (SETBACK, 0), (0, SETBACK)]
inner = [(BORDER, BORDER), (inner_end, BORDER), (BORDER, inner_end)]
part = cq.Workplane("XY").polyline(outer).close().extrude(THICKNESS)
window = (cq.Workplane("XY").polyline(inner).close().extrude(THICKNESS + 1)
          .edges("|Z").fillet(WINDOW_RADIUS))
part = part.cut(window)
