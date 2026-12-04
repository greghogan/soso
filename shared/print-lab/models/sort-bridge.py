"""Window deck bench support. Millimetres."""
import cadquery as cq
from workshop_geometry import plate

deck, play, height = 40.75, .55, 24
part = plate(6, 52, height)
for sign in [-1,1]:
    part = part.union(plate(6, 4, 3).translate((0,sign*((deck+play)/2+2),height)))

# Open from the bed. Short 45 degree shoulders close each notch without a roof span.
for center in (-11.5, 11.5):
    notch = [(-9,-1), (9,-1), (9,10), (0,19), (-9,10)]
    part = part.cut(cq.Workplane("YZ", origin=(-4, center, 0))
                    .polyline(notch).close().extrude(8))
