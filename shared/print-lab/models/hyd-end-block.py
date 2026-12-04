"""One of two rigid rail supports. Print with rod tunnels vertical. Units mm."""
from math import sqrt
import cadquery as cq

ROD_OD = 6.0
ROD_ALLOWANCE = 0.2
ROD_PITCH = 20.0
SUPPORT_WIDTH = 36.0
HEIGHT_BELOW_RAIL = 16.0
HEIGHT_ABOVE_RAIL = 7.0
LENGTH = 14.0
MOUNT_BORE = 4.4            # Through the center and down into the boom.

r = (ROD_OD + ROD_ALLOWANCE) / 2
height = HEIGHT_ABOVE_RAIL + HEIGHT_BELOW_RAIL
assert ROD_PITCH + 2 * r + 6 < SUPPORT_WIDTH
assert ROD_PITCH / 2 - r > MOUNT_BORE / 2 + 2
part = (cq.Workplane("XY").center(0, HEIGHT_ABOVE_RAIL - height/2)
        .box(SUPPORT_WIDTH, height, LENGTH, centered=(True, True, False))
        .edges("|Z").fillet(2))
bores = [(s * ROD_PITCH / 2, 0) for s in (-1, 1)]
part = part.cut(cq.Workplane("XY").pushPoints(bores).circle(r).extrude(LENGTH))
v = MOUNT_BORE / (2 * sqrt(2))
drill = (cq.Workplane("XZ", origin=(0, HEIGHT_ABOVE_RAIL, LENGTH/2))
         .moveTo(-v, v).threePointArc((0, -MOUNT_BORE/2), (v, v)).lineTo(0, 2*v)
         .close().extrude(height))
part = part.cut(drill)
