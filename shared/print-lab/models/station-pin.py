"""Index A shoulder pin. Millimetres."""
import cadquery as cq
from workshop_geometry import STATION_PIN

head, stem, depth = 14, STATION_PIN, 14
part = cq.Workplane("XY").circle(head/2).extrude(5).faces(">Z").workplane().circle(stem/2).extrude(depth)
