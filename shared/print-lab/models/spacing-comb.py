"""Flat home practice ruler, open V indexes on one edge. Millimetres."""
import cadquery as cq

pitch = 50.0
intervals = 2
margin = 8.0
depth = 15.0
thickness = 3.0
notch = 3.0
assert 2*notch < pitch and notch < min(depth,margin) and intervals >= 1
length = intervals*pitch + 2*margin
part = cq.Workplane("XY").box(length,depth,thickness,centered=(False,False,False))
for i in range(intervals+1):
    x = margin + i*pitch
    triangle = [(x-notch,depth),(x,depth-notch),(x+notch,depth)]
    part = part.cut(cq.Workplane("XY").polyline(triangle).close().extrude(thickness))
