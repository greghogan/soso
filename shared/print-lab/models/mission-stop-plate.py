"""Mount vertically behind a lever. Paired bosses limit either sense of rotation."""
import cadquery as cq

# mm. The pivot bolt center is the origin in the panel plane.
LENGTH, HEIGHT, BASE = 48.0, 52.0, 3.2
STOP_X, STOP_Y = 19.0, 14.6
STOP_DIAMETER, RISE = 5.6, 5.0
BOLT_D, MOUNT_X, MOUNT_Y = 3.5, 11.0, 20.0
assert 2 * STOP_X + STOP_DIAMETER < LENGTH
assert STOP_Y - STOP_DIAMETER / 2 > 6.0
assert MOUNT_X + STOP_DIAMETER < STOP_X
assert HEIGHT > 2 * MOUNT_Y + BOLT_D + 5

part = (cq.Workplane("XY").rect(LENGTH, HEIGHT).extrude(BASE)
        .edges("|Z").fillet(6))
points = [(0, 0)]
for sign in [-1, 1]:
    points.append((sign*MOUNT_X, -MOUNT_Y))
    points.append((sign*MOUNT_X, MOUNT_Y))
    stem = (cq.Workplane("XY", origin=(sign*STOP_X, STOP_Y, BASE))
            .circle(STOP_DIAMETER/2).extrude(RISE))
    part = part.union(stem)
# Both posts stand above the arm. Only one is contacted in each direction.
part = part.cut(cq.Workplane("XY").pushPoints(points).circle(BOLT_D/2).extrude(BASE+1))
# Taper to a narrow waist below the stops. Leave 5 mm for each mounting land.
for side in (-1, 1):
    shoulder = [(16, -30), (28, -30), (28, 6), (24, 6), (16, -2)]
    relief = (cq.Workplane("XY").polyline([(side*x, y) for x, y in shoulder])
              .close().extrude(BASE + 1))
    part = part.cut(relief)
part = part.edges("|Z").fillet(1.5)

# The center web and four lands bear directly on the backing panel.
for y in (-14, 14):
    part = part.cut(cq.Workplane("XY").center(0, y)
                    .slot2D(16, 10, 90).extrude(BASE + 1))
