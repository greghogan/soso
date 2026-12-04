"""Temporary layout jig for both bearing pads. Remove before testing. All mm."""
import cadquery as cq
from workshop_geometry import plate

HALF_SPANS = (19.0, 56.0)  # Division B inner pair, Division C outer pair
PAD_X, PAD_Y = 10.0, 12.0
ALLOWANCE = 0.2           # Per side
HEIGHT = 26.0
LENGTH = 142.0
THICKNESS = 3.0
SIGHT = 2.0
assert max(HALF_SPANS) + PAD_X/2 + ALLOWANCE < LENGTH/2 - 4
assert min(HALF_SPANS) > PAD_X/2 + ALLOWANCE + 6
assert HEIGHT > PAD_Y + 2*ALLOWANCE + 6

part = (plate(LENGTH, HEIGHT, THICKNESS)
        .edges("|Z").fillet(3))
for span in HALF_SPANS:
    for sign in (-1, 1):
        x = sign*span
        # Relief in the window corners for square-cut wood.
        a,b = PAD_X/2 + ALLOWANCE, PAD_Y/2 + ALLOWANCE
        window = cq.Workplane("XY", origin=(x,0,0)).rect(2*a,2*b).extrude(THICKNESS)
        corners = [(x+i*a,j*b) for i in (-1,1) for j in (-1,1)]
        relief = cq.Workplane("XY").pushPoints(corners).circle(0.9).extrude(THICKNESS)
        part = part.cut(window).cut(relief)
# Sight centerline from both long edges and align depth through the outer slots.
for sign in (-1,1):
    part = part.cut(cq.Workplane("XY", origin=(0,sign*(HEIGHT/2-2),0))
                    .rect(SIGHT,6).extrude(THICKNESS))
    part = part.cut(cq.Workplane("XY", origin=(sign*(LENGTH/2-2),0,0))
                    .rect(6,SIGHT).extrude(THICKNESS))
part = part.cut(cq.Workplane("XY").circle(2.5).extrude(THICKNESS))
