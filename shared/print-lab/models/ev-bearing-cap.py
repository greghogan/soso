"""Reversible print orientation for a piloted bearing retainer. All sizes in mm."""
import cadquery as cq
from workshop_geometry import plate

PILOT_OD = 16.9            # 0.20 mm radial clearance inside 17.3 mm seat
PILOT_HEIGHT = 1.0
OPENING = 13.6
THICKNESS = 3.0
WIDTH = 38.0
HEIGHT = 30.0
TIP_CUT = 4.0
BOLT_X, BOLT_Y = 26.0, 18.0
BOLT_HOLE = 3.5
assert 0 < OPENING < PILOT_OD - 2
assert BOLT_X > PILOT_OD + BOLT_HOLE + 2
assert min(WIDTH - BOLT_X, HEIGHT - BOLT_Y) > TIP_CUT + BOLT_HOLE

part = (plate(WIDTH, HEIGHT, THICKNESS)
        .edges("|Z").chamfer(TIP_CUT)
        .faces(">Z").workplane().circle(PILOT_OD/2).extrude(PILOT_HEIGHT))
bores = cq.Workplane("XY").circle(OPENING/2).extrude(THICKNESS + PILOT_HEIGHT)
holes = [(i*BOLT_X/2, j*BOLT_Y/2) for i in (-1, 1) for j in (-1, 1)]
part = part.cut(bores).cut(cq.Workplane("XY").pushPoints(holes)
                           .circle(BOLT_HOLE/2).extrude(THICKNESS))
