"""Home trial of the alternative flat sorting deck. Millimetres."""
import cadquery as cq

window_widths = (19.55, 22.75)  # first opening, then second
length = 65.0
web = 8.0
rail = 9.0
thickness = 3.0
width = max(window_widths) + 2 * rail
span = len(window_widths) * (length + web) + web
assert min(window_widths) > 0 and web >= 3 and rail >= 4
part = cq.Workplane("XY").box(span, width, thickness, centered=(False,False,False))
for i, gap in enumerate(window_widths):
    cutter = (cq.Workplane("XY").box(length, gap, thickness + 2)
              .translate((web + length/2 + i*(length + web), width/2, thickness/2)))
    part = part.cut(cutter)
# Clipped corner identifies the inlet, even after the sample is flipped.
part = part.cut(cq.Workplane("XY").polyline([(0,0),(0,web/2),(web/2,0)]).close().extrude(thickness))
