"""Two-way label foot. Millimetres."""
from workshop_geometry import plate

slot, height = 1.2, 10
# Two crossing ribs support both slots along their entire lengths.
part = (plate(42, 6, height)
        .union(plate(6, 32, height)))
part = part.cut(plate(46, slot, 8).translate((0,0,3)))
part = part.cut(plate(slot, 36, 8).translate((0,0,3)))
