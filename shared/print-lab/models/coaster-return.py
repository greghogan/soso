"""Descending return, right side. Mirror across YZ for the other end. All mm."""
import cadquery as cq
from math import pi, sin, cos

RADIUS = 43.0
FLOOR_WIDTH = 22.0
WALL = 2.0
WALL_HEIGHT = 18.0
EXIT_FLOOR = 3.0
DROP = 6.0
TAB = 12.0
TAB_HEIGHT = 2.4
HOLE = 3.5
SECTIONS = 17
assert RADIUS > FLOOR_WIDTH/2 + WALL and 0 < TAB_HEIGHT < EXIT_FLOOR
assert SECTIONS >= 9 and SECTIONS % 2 == 1 and DROP > 0
inner = RADIUS - FLOOR_WIDTH/2
outer = RADIUS + FLOOR_WIDTH/2

# Each vertical radial section has constant width and a level cross-slope.
wires = []
for index in range(SECTIONS):
    t = index / (SECTIONS - 1)
    u, v = sin(pi*t), -cos(pi*t)
    floor = EXIT_FLOOR + DROP * (1-t)
    lip = floor + WALL_HEIGHT
    profile = [(inner-WALL, 0), (outer+WALL, 0), (outer+WALL, lip), (outer, lip),
               (outer, floor), (inner, floor), (inner, lip), (inner-WALL, lip)]
    wires.append(cq.Wire.makePolygon([(u*r, v*r, z) for r,z in profile], close=True))
part = cq.Workplane("XY").add(cq.Solid.makeLoft(wires))
# Two end lugs and a third at the crown. Keep fasteners outside the trough.
lug = outer + WALL + 4.0
for x, y in [(TAB/2, -lug), (TAB/2, lug), (lug, 0)]:
    ear = (cq.Workplane("XY", origin=(x,y,0))
           .box(TAB, TAB, TAB_HEIGHT, centered=(True,True,False))
           .edges("|Z").fillet(2))
    part = part.union(ear).cut(cq.Workplane("XY", origin=(x,y,0))
                               .circle(HOLE/2).extrude(TAB_HEIGHT+1))
part = part.solids()
