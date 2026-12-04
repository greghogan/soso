"""Hydrometer stem slip-fit coupon. All lengths are in millimetres."""
import cadquery as cq

STEM_OD = 7.0                  # Measure the straight tube along its length.
CLEARANCES = (0.1, 0.3, 0.5)  # Added to diameter, not to radius.
THICKNESS = 12.0               # Same guide length as water-stem-jig.
PITCH = 14.0
WIDTH = 20.0
BORE_Y = 2.0
DOT_Y = -6.0
DOT_PITCH = 3.2
DOT_DIAMETER = 2.0
DOT_DEPTH = 0.8
CORNER_RADIUS = 2.0

assert STEM_OD > 0 and 0 < DOT_DEPTH < THICKNESS
assert STEM_OD + max(CLEARANCES) <= PITCH - 3
assert BORE_Y + (STEM_OD + max(CLEARANCES)) / 2 <= WIDTH / 2 - 2

part = (
    cq.Workplane("XY")
    .box(PITCH * len(CLEARANCES), WIDTH, THICKNESS, centered=(True, True, False))
    .edges("|Z").fillet(CORNER_RADIUS)
)
for i, clearance in enumerate(CLEARANCES):
    x = PITCH * (i - (len(CLEARANCES) - 1) / 2)
    hole = cq.Workplane("XY").center(x, BORE_Y).circle((STEM_OD + clearance) / 2)
    part = part.cut(hole.extrude(THICKNESS))
    # Recesses identify the hole without labels that depend on local fonts.
    dots = [(x + (j - i / 2) * DOT_PITCH, DOT_Y) for j in range(i + 1)]
    marks = cq.Workplane("XY", origin=(0, 0, THICKNESS)).pushPoints(dots)
    part = part.cut(marks.circle(DOT_DIAMETER / 2).extrude(-DOT_DEPTH))
