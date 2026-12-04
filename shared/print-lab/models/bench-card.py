"""Reusable orientation marker. Millimetres."""
import cadquery as cq
from workshop_geometry import plate

width, height, thickness = 38, 30, 0.9
part = plate(width, height, thickness)
part = part.cut(cq.Workplane("XY").polyline([(-6,16),(0,9),(6,16)]).close().extrude(2))
