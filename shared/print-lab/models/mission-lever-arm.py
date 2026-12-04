"""One flat pivoting strip with drill stations for all three lever classes."""
import cadquery as cq

# mm. Distances along the arm from the center of the large bearing bore.
LEFT, RIGHT, WIDTH = 50.0, 80.0, 12.0
THICK, BORE = 4.0, 7.5
EYE = 3.4
STATIONS = [-35.0, 25.0, 30.0, 65.0, 70.0]
assert min(STATIONS) > -LEFT+WIDTH/2 and max(STATIONS) < RIGHT-WIDTH/2
assert all(b-a >= EYE+1.5 for a, b in zip(STATIONS, STATIONS[1:]))
assert WIDTH - BORE > 4.0

part = cq.Workplane("XY").center((RIGHT-LEFT)/2, 0).slot2D(LEFT+RIGHT, WIDTH).extrude(THICK)
part = part.cut(cq.Workplane("XY").circle(BORE/2).extrude(THICK+1))
part = part.cut(cq.Workplane("XY").pushPoints([(x, 0) for x in STATIONS])
                .circle(EYE/2).extrude(THICK+1))
# Relief slots leave a solid section around the central bearing and every station.
for x, length in [(-19, 19), (14, 12), (47.5, 22)]:
    part = part.cut(cq.Workplane("XY").center(x, 0).slot2D(length, 4.0).extrude(THICK+1))
