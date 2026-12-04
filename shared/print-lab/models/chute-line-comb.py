"""Print twice. Lay out eight suspension lines between the two slot mouths."""
import cadquery as cq

# mm. The flat unslotted ends sit outside the 280 mm measuring span.
COUNT, PITCH = 8, 8.0
WIDTH, DEPTH = 1.6, 12.0
THICK, SPINE = 3.0, 12.0
FIXING = 3.6            # clearance for a measured 3 mm fastener
assert COUNT >= 2 and 0 < WIDTH < PITCH - 2
assert FIXING+4 < SPINE and DEPTH > 4
length = (COUNT + 1) * PITCH
part = (cq.Workplane("XY").center(0, (DEPTH+SPINE)/2)
        .rect(length, DEPTH+SPINE).extrude(THICK).edges("|Z").fillet(2))
for i in range(COUNT):
    x = PITCH * (i - (COUNT-1)/2)
    r = WIDTH/2
    # Flare each entrance by 1 mm per side. The front face is the length datum.
    path = [(x-r-2, -1), (x-r, 1), (x-r, DEPTH), (x+r, DEPTH),
            (x+r, 1), (x+r+2, -1)]
    part = part.cut(cq.Workplane("XY").polyline(path).close().extrude(THICK+1))
for x in [-length/2+PITCH, length/2-PITCH]:
    part = part.cut(cq.Workplane("XY").center(x, DEPTH+SPINE/2)
                    .circle(FIXING/2).extrude(THICK+1))
