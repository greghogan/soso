"""Open keeper for the external syringe flange seat. Dimensions in mm."""
import cadquery as cq
from workshop_geometry import plate

WIDTH = 54.0
HEIGHT = 32.0
THICKNESS = 4.0
BOLT_SPACING = 44.0
BOLT_BORE = 3.4
PLUNGER_SPAN = 17.0         # Clear the stem, rear lip and full plunger motion.
SLOT_EXTRA = 2.0

slot = (PLUNGER_SPAN + SLOT_EXTRA) / 2
assert HEIGHT / 2 > slot + 3
assert slot + BOLT_BORE / 2 + 4 < BOLT_SPACING / 2
assert WIDTH - BOLT_SPACING - BOLT_BORE > 4
part = (plate(WIDTH, HEIGHT, THICKNESS)
        .edges("|Z").fillet(5))
opening = (cq.Workplane("XY").moveTo(-slot, HEIGHT).lineTo(-slot, 0)
           .threePointArc((0, -slot), (slot, 0)).lineTo(slot, HEIGHT)
           .close().extrude(THICKNESS))
part = part.cut(opening)
bolts = [(s * BOLT_SPACING/2, 0) for s in (-1, 1)]
part = part.cut(cq.Workplane("XY").pushPoints(bolts).circle(BOLT_BORE/2).extrude(THICKNESS))
