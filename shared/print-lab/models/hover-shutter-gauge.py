"""Hovercraft B and C · turn over to register on two edges of the guide card."""
import cadquery as cq

# All dimensions in mm. Card corner at X = Y = 0. Travel is along positive Y.
CARD_WIDTH = 70.0
CARD_LENGTH = 85.0
FIRST_MARK = 10.0       # suggested open-position reference from the short edge
PITCH = 5.0
COUNT = 4
SIDE_INSET = 5.0        # identical index lines along each long edge
END_MARGIN = 8.0
THICKNESS = 2.4
FENCE_WIDTH = 3.0
FENCE_RISE = 0.8        # use backing under thinner cards
HOLE_DIAMETER = 1.6     # guide a fine pencil tip
MOUTH_DIAMETER = 3.6    # wider print-bed opening faces up during marking
WINDOW_EDGE = 12.0      # keep both sets of index holes on solid material

last = FIRST_MARK + PITCH * (COUNT - 1)
depth = last + END_MARGIN
assert COUNT >= 2 and depth <= CARD_LENGTH
assert HOLE_DIAMETER < MOUTH_DIAMETER < min(PITCH, 2 * SIDE_INSET)
assert SIDE_INSET + MOUTH_DIAMETER / 2 < WINDOW_EDGE < CARD_WIDTH / 2
assert 0 < (MOUTH_DIAMETER - HOLE_DIAMETER) / 2 < THICKNESS

def slab(x, y, z, w, d, h):
    return (cq.Workplane("XY").box(w, d, h, centered=(False, False, False))
            .translate((x, y, z)))

# Two perpendicular fences on top of the print. No unsupported underside.
part = slab(-FENCE_WIDTH, -FENCE_WIDTH, 0, CARD_WIDTH + FENCE_WIDTH,
            depth + FENCE_WIDTH, THICKNESS)
part = part.union(slab(-FENCE_WIDTH, -FENCE_WIDTH, THICKNESS,
                       CARD_WIDTH + FENCE_WIDTH, FENCE_WIDTH, FENCE_RISE))
part = part.union(slab(-FENCE_WIDTH, 0, THICKNESS, FENCE_WIDTH, depth, FENCE_RISE))
opening = (cq.Workplane("XY").center(CARD_WIDTH / 2, depth / 2)
           .slot2D(CARD_WIDTH - 2 * WINDOW_EDGE, min(16.0, depth / 2))
           .extrude(THICKNESS + 1))
part = part.cut(opening)
# Viewed from underneath the printed plate, a 90 degree countersink guides
# the pencil into a short parallel bore against the card.
points = [(x, FIRST_MARK + i * PITCH)
          for x in (SIDE_INSET, CARD_WIDTH - SIDE_INSET) for i in range(COUNT)]
part = (part.faces("<Z").workplane(centerOption="ProjectedOrigin")
        .pushPoints([(x, -y) for x, y in points])
        .cskHole(HOLE_DIAMETER, MOUTH_DIAMETER, 90))
