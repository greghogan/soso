"""External actuator flange seat. No printed parts inside the fluid circuit. Units mm."""
import cadquery as cq
from workshop_geometry import plate

BARREL_OD = 20.0
BORE_EXTRA = 0.5
FLANGE_WIDTH = 34.0
FLANGE_HEIGHT = 23.0
FLANGE_THICKNESS = 2.5
POCKET_EXTRA = 0.8
AXIAL_EXTRA = 0.3
SEAT_DEPTH = 10.0
WIDTH = 54.0
HEIGHT = 32.0
BOLT_SPACING = 44.0
BOLT_BORE = 3.4

z = SEAT_DEPTH + FLANGE_THICKNESS + AXIAL_EXTRA
assert BOLT_SPACING - BOLT_BORE > FLANGE_WIDTH + POCKET_EXTRA + 4
assert HEIGHT - FLANGE_HEIGHT - POCKET_EXTRA > 4
assert FLANGE_WIDTH > BARREL_OD + BORE_EXTRA + 6
assert WIDTH - BOLT_SPACING - BOLT_BORE > 4
part = (plate(WIDTH, HEIGHT, z)
        .edges("|Z").fillet(5))
part = part.cut(cq.Workplane("XY").circle((BARREL_OD + BORE_EXTRA) / 2).extrude(z))
# Ease the junction of the barrel and the wider flange.
r = (BARREL_OD + BORE_EXTRA) / 2
part = part.cut(cq.Solid.makeCone(r, r + 1.0, 1.0, cq.Vector(0, 0, SEAT_DEPTH - 1.0)))
pocket = (cq.Workplane("XY", origin=(0, 0, SEAT_DEPTH))
          .rect(FLANGE_WIDTH + POCKET_EXTRA, FLANGE_HEIGHT + POCKET_EXTRA).extrude(z))
part = part.cut(pocket)
bolts = [(s * BOLT_SPACING/2, 0) for s in (-1, 1)]
part = part.cut(cq.Workplane("XY").pushPoints(bolts).circle(BOLT_BORE/2).extrude(z))
