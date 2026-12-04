"""Practice ruler end stop. Millimetres."""
from workshop_geometry import plate

width, play, length = 26, .6, 26
part = plate(length, width+6, 3)
for sign in (-1,1):
    part = part.union(plate(length, 2, 4).translate((0,sign*((width+play)/2+1),3)))
part = part.union(plate(3, width+6, 4).translate((-(length-3)/2,0,3)))
