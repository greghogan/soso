"""Card pattern creasing fence. Flat on bed, raised stop at the rear. Units mm."""
import cadquery as cq

LENGTH = 110.0
TAB = 8.0                  # Exposed shelf from leading edge to stop face.
BASE = 2.4
BACK = 14.0
STEP = 5.0
RELIEF = 0.8
BORE = 5.0
END_MARGIN = 12.0

assert 0 < RELIEF < min(BASE, TAB) / 2
assert min(BACK, END_MARGIN) > BORE + 5 and LENGTH > 2 * END_MARGIN + BORE
# Print with the crease edge along X. Only the upper leading edge gets a radius.
part = (cq.Workplane("XY").box(LENGTH, TAB + BACK, BASE, centered=(True, False, False))
        .edges("|X and <Y and >Z").fillet(RELIEF))
stop = (cq.Workplane("XY", origin=(0, TAB, BASE))
        .box(LENGTH, BACK, STEP, centered=(True, False, False)))
holes = [(side * (LENGTH / 2 - END_MARGIN), TAB + BACK / 2) for side in (-1, 1)]
part = part.union(stop).cut(cq.Workplane("XY").pushPoints(holes).circle(BORE / 2).extrude(BASE + STEP))

# Leave a continuous crease edge, a 3 mm fence and both full mounting pads.
window = (cq.Workplane("XY").center(0, TAB + BACK / 2)
          .rect(LENGTH - 2 * (END_MARGIN + BORE / 2 + 3), BACK - 6)
          .extrude(BASE + STEP + 1).edges("|Z").fillet(2))
part = part.cut(window)
