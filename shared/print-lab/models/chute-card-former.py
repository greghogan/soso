"""Folding block for a passive paper cradle. Remove before any tests."""
import cadquery as cq

# mm. The open end lines up with the pair of alignment notches.
WIDTH, LENGTH, LIP = 62.0, 64.0, 8.0
WALL = 6.0
assert 0 < LIP and 4 * WALL < min(WIDTH-2*LIP, LENGTH-LIP)
x, y = WIDTH - 2 * LIP, LENGTH - LIP
part = (cq.Workplane("XY").rect(x, y).extrude(LIP).edges("|Z").fillet(1))
window = (cq.Workplane("XY").rect(x-2*WALL, y-2*WALL)
          .extrude(LIP+1).edges("|Z").fillet(4))
part = part.cut(window)
for u in [-x/4, x/4]:
    notch = [(u-2, y/2+1), (u+2, y/2+1), (u, y/2-2)]
    part = part.cut(cq.Workplane("XY").polyline(notch).close().extrude(LIP+1))
