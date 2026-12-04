"""Two rounded contacts on one flat base for balancing a fixed wing glider."""
import cadquery as cq

# mm. X lies along the wingspan. Both contact centers lie on Y = 0.
PITCH = 64.0
HEIGHT = 46.0
FOOT, THICK = 58.0, 2.0
WIDTH, POST, FLAT = 7.0, 8.0, 4.0
RADIUS = 1.8
assert 2 * RADIUS < FLAT <= POST < FOOT / 2
assert HEIGHT > THICK + POST and PITCH > 3 * WIDTH

part = (cq.Workplane("XY").rect(PITCH + 2 * WIDTH, FOOT).extrude(THICK)
        .edges("|Z").fillet(5))
part = part.cut(cq.Workplane("XY").rect(PITCH - 2 * WIDTH, FOOT - 10)
                .extrude(THICK + 1).edges("|Z").fillet(5))
for x in [-PITCH / 2, PITCH / 2]:
    # Narrow only near the top. Radius leaves a small flat to protect soft balsa.
    section = [(-POST/2, THICK), (POST/2, THICK), (POST/2, HEIGHT-POST),
               (FLAT/2, HEIGHT), (-FLAT/2, HEIGHT), (-POST/2, HEIGHT-POST)]
    post = (cq.Workplane("YZ", origin=(x-WIDTH/2, 0, 0))
            .polyline(section).close().extrude(WIDTH)
            .edges("|X and >Z").fillet(RADIUS))
    part = part.union(post)
