"""Removable side gauge for dry-fitting two Wright Stuff wing posts."""
import cadquery as cq

# mm. The nose is at X = 0 on the paper plan.
FRONT, REAR = 109.0, 189.0
POST = 2.0              # replace with measured fore-aft width
ALLOWANCE = 0.3         # total extra width
DEPTH, HEIGHT, THICK = 9.0, 18.0, 3.2
OVERHANG = 9.0
SLOT = POST + ALLOWANCE
assert 0 < POST < SLOT < OVERHANG
assert DEPTH < HEIGHT - 4 and REAR - FRONT > 40

part = (cq.Workplane("XY").center((FRONT+REAR)/2, HEIGHT/2)
        .rect(REAR-FRONT+2*OVERHANG, HEIGHT).extrude(THICK)
        .edges("|Z").fillet(2.0))
for x in (FRONT, REAR):
    part = part.cut(cq.Workplane("XY").center(x, (DEPTH-1)/2)
                    .rect(SLOT, DEPTH+1).extrude(THICK+1))
    index = [(x-2, HEIGHT+1), (x+2, HEIGHT+1), (x, HEIGHT-2)]
    part = part.cut(cq.Workplane("XY").polyline(index).close().extrude(THICK+1))
# Long witness window keeps the spar or stick datum visible.
part = part.cut(cq.Workplane("XY").center((FRONT+REAR)/2, HEIGHT/2)
                .slot2D(REAR-FRONT-18, 8).extrude(THICK+1))
