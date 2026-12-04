"""One of two caps for a non-rotating front shaft. Dimensions in mm."""
import cadquery as cq
from workshop_geometry import plate

WIDTH = 30.0
DEPTH = 16.0
HEIGHT = 8.0
GROOVE = 6.1
NIP = 0.25                # Raise groove center above top to leave a clamp gap
SCREW_SPAN = 18.0
SCREW_CLEAR = 3.5
assert 0 < NIP < GROOVE/4 and HEIGHT > NIP + GROOVE/2 + 3
assert GROOVE + SCREW_CLEAR + 4 < SCREW_SPAN < WIDTH - SCREW_CLEAR - 4

part = (plate(WIDTH, DEPTH, HEIGHT)
        .edges("|Z").fillet(2))
# Center above the top face leaves a shallower trough and avoids a printed undercut.
groove = cq.Solid.makeCylinder(GROOVE/2, DEPTH+2, (0, -DEPTH/2-1, HEIGHT+NIP), (0, 1, 0))
part = part.cut(groove)
part = part.cut(cq.Workplane("XY").pushPoints([(-SCREW_SPAN/2, 0), (SCREW_SPAN/2, 0)])
                .circle(SCREW_CLEAR/2).extrude(HEIGHT))
