"""Index A recessed pad. Millimetres."""
from workshop_geometry import plate, clearance, STATION_PIN, STATION_PLAY

stem, play, seat, height = STATION_PIN, STATION_PLAY, 2, 12
part = plate(36, 28, height)
part = part.faces(">Z").workplane().cboreHole(clearance(stem, play), 16, seat)
