"""Removable square for the guide's generic classroom exercise, in mm."""
import cadquery as cq

inside = 20.0
arm = 8.0
thickness = 4.0
outside = inside + arm
assert min(inside, arm, thickness) > 0
points = [(0, 0), (outside, 0), (outside, arm), (arm, arm),
          (arm, outside), (0, outside)]
part = cq.Workplane("XY").polyline(points).close().extrude(thickness)
