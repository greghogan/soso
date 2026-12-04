"""Use two matched bench cradles with a 6 mm shaft. All dimensions in mm."""
import cadquery as cq

diameter = 6.0
axis_height = 14.0
width, depth, height = 28.0, 14.0, 16.0
root = axis_height - (diameter/2)*2**0.5
reach = height-root
assert 2 < root < height and reach < width/2 and axis_height < height
profile = [(-width/2,0),(width/2,0),(width/2,height),(reach,height),
           (0,root),(-reach,height),(-width/2,height)]
part = cq.Workplane("XZ").polyline(profile).close().extrude(depth)
