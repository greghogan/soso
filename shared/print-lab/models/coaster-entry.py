"""Short approach from a lined straight to the high end of the return. All mm."""
import cadquery as cq

LENGTH = 36.0
HIGH_SEAM = 9.0           # Return exit floor plus drop
GRADE = 0.04
WIDTH = 22.0
WALL = 2.0
HEIGHT = 18.0
FLANGE = 10.0
FOOT = 2.4
HOLE = 3.5
assert 0 < FOOT < HIGH_SEAM and FLANGE > HOLE + 4
# The origin is at the seam on the build plate. Negative X extends upstream.
rails = []
for x, z in [(-LENGTH, HIGH_SEAM + LENGTH*GRADE),(0, HIGH_SEAM)]:
    i = WIDTH/2
    o = i + WALL
    w = o + FLANGE
    profile = [(-w,0),(w,0),(w,FOOT),(o,FOOT),(o,z+HEIGHT),(i,z+HEIGHT),
               (i,z),(-i,z),(-i,z+HEIGHT),(-o,z+HEIGHT),(-o,FOOT),(-w,FOOT)]
    rails.append(cq.Wire.makePolygon([(x,y,h) for y,h in profile], close=True))
part = cq.Workplane("XY").add(cq.Solid.makeLoft(rails, ruled=True))
slots = cq.Workplane("XY").pushPoints([(-LENGTH/2, s*(o+FLANGE/2)) for s in (-1,1)])
part = part.cut(slots.slot2D(8, HOLE).extrude(FOOT))
