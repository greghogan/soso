"""Index A practice base. Millimetres."""
from workshop_geometry import plate, clearance, STATION_PIN, STATION_PLAY

stem, play = STATION_PIN, STATION_PLAY
part = plate(48, 40, 8).faces(">Z").workplane().hole(clearance(stem, play))
