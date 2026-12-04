"""Open sample hull for an experimental unthreaded float. Dimensions in mm."""
import cadquery as cq

BODY_OD = 26.0
FULL_HEIGHT = 23.0
CAP_THICKNESS = 2.4        # Match water-float-cap.
WALL = 1.6
FLOOR = 1.6

height = FULL_HEIGHT - CAP_THICKNESS
inner = BODY_OD / 2 - WALL
assert 0 < FLOOR < height and inner > 0
part = (cq.Workplane("XY").circle(BODY_OD / 2).extrude(height)
        .cut(cq.Workplane("XY", origin=(0, 0, FLOOR)).circle(inner).extrude(height)))
