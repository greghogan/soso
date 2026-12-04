"""Shoulder bushing around the steering pivot. Dimensions in mm."""
import cadquery as cq

OD = 10.0
PIVOT = 5.25            # Check actual M5 shoulder and thread
WEB_THICKNESS = 6.0
END_FLOAT = 0.2
FLANGE = 17.0
THICKNESS = 2.4
assert FLANGE > OD + 2 and OD > PIVOT + 2 and END_FLOAT > 0

part = (cq.Workplane("XY").circle(FLANGE/2).extrude(THICKNESS)
        .faces(">Z").workplane().circle(OD/2).extrude(WEB_THICKNESS + END_FLOAT))
part = part.cut(cq.Workplane("XY").circle(PIVOT/2)
                .extrude(THICKNESS + WEB_THICKNESS + END_FLOAT))
