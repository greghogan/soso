"""Removable sorting bin. Millimetres."""
from workshop_geometry import plate

side, depth, wall = 42, 15, 1.2
part = plate(72, side, depth).faces(">Z").shell(-wall)
