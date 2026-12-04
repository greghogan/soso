"""Low pusher with two mounting holes. Same coordinates as hyd-carriage. Units mm."""
import cadquery as cq

RAIL_CENTER_HEIGHT = 87.0
GAP = 7.0
THICKNESS = 6.0              # Along the rail.
WIDTH = 8.0
HEAD_WIDTH = 19.0
MOUNT_SPACING = 10.8
MOUNT_Y = -7.0
MOUNT_BORE = 3.4
HALF_HEAD = 3.6

drop = RAIL_CENTER_HEIGHT - GAP
top = MOUNT_Y + HALF_HEAD
base = MOUNT_Y - HALF_HEAD
assert top <= -3.3 and MOUNT_BORE + 3 < 2 * HALF_HEAD
assert WIDTH < HEAD_WIDTH and HEAD_WIDTH > MOUNT_SPACING + MOUNT_BORE + 3
assert drop > 35 and THICKNESS >= 4
profile = [(-HEAD_WIDTH/2, top), (HEAD_WIDTH/2, top), (HEAD_WIDTH/2, base),
           (WIDTH/2, base - 6), (WIDTH/2, -drop), (-WIDTH/2, -drop),
           (-WIDTH/2, base - 6), (-HEAD_WIDTH/2, base)]
part = (cq.Workplane("XY").polyline(profile).close().extrude(THICKNESS)
        .edges("|Z").fillet(1.4).edges(">Z or <Z").fillet(0.6))
bores = [(s * MOUNT_SPACING / 2, MOUNT_Y) for s in (-1, 1)]
part = part.cut(cq.Workplane("XY").pushPoints(bores).circle(MOUNT_BORE / 2).extrude(THICKNESS))
