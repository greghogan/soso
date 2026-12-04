"""Flush run-out from the low end of the return to the next straight. All mm."""
import cadquery as cq

LENGTH = 32.0
LOW_SEAM = 3.0
GRADE = 0.04
WIDTH = 22.0
WALL = 2.0
HEIGHT = 18.0
FOOT = 1.6
FLANGE = 10.0
HOLE = 3.5
assert 0 < FOOT < LOW_SEAM - LENGTH*GRADE and FLANGE > HOLE + 4
# Flow is from X = 0 toward negative X. Leave the thin tail fully supported.
rails = []
for x, z in [(-LENGTH, LOW_SEAM - LENGTH*GRADE),(0, LOW_SEAM)]:
    i = WIDTH/2
    o = i + WALL
    w = o + FLANGE
    profile = [(-w,0),(w,0),(w,FOOT),(o,FOOT),(o,z+HEIGHT),(i,z+HEIGHT),
               (i,z),(-i,z),(-i,z+HEIGHT),(-o,z+HEIGHT),(-o,FOOT),(-w,FOOT)]
    rails.append(cq.Wire.makePolygon([(x,y,h) for y,h in profile], close=True))
part = cq.Workplane("XY").add(cq.Solid.makeLoft(rails, ruled=True))
# Long holes take up small alignment changes along the lane.
slots = cq.Workplane("XY").pushPoints([(-LENGTH/2, s*(o+FLANGE/2)) for s in (-1,1)])
part = part.cut(slots.slot2D(8, HOLE).extrude(FOOT))
