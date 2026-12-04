"""Two seat gaps in one removable dry-fit gauge. All dimensions in mm."""
from workshop_geometry import plate

B_CENTERS = 38.0           # Proposed Division B rail center spacing
C_CENTERS = 36.0           # Proposed Division C rail center spacing
LEFT_RAIL = 4.0            # Actual rail widths at the loading block
RIGHT_RAIL = 4.0
THICKNESS = 7.0            # Grip projects above the rails
GRIP_DIAMETER = 14.0       # Lift the gauge vertically through the center
MARK_DIAMETER = 3.0        # One hole faces each B rail, two face each C rail
MARK_INSET = 4.0
DOUBLE_HALF_SPACING = 5.0
CORNER_RADIUS = 1.5
BED_RELIEF = 0.4           # Remove the first-layer flare from the datum edges

rail_allowance = (LEFT_RAIL + RIGHT_RAIL) / 2
gap_b = B_CENTERS - rail_allowance
gap_c = C_CENTERS - rail_allowance
assert min(gap_b, gap_c) > GRIP_DIAMETER + 2 * (MARK_INSET + MARK_DIAMETER)
assert 0 < BED_RELIEF < CORNER_RADIUS < THICKNESS

part = (plate(gap_b, gap_c, THICKNESS)
        .edges("|Z").fillet(CORNER_RADIUS)
        .edges("<Z").chamfer(BED_RELIEF))

marks = [(s * (gap_b / 2 - MARK_INSET), 0) for s in (-1, 1)]
marks += [(x * DOUBLE_HALF_SPACING, y * (gap_c / 2 - MARK_INSET))
          for x in (-1, 1) for y in (-1, 1)]
part = (part.faces(">Z").workplane().hole(GRIP_DIAMETER)
        .faces(">Z").workplane().pushPoints(marks).hole(MARK_DIAMETER))

part = part.solids()
