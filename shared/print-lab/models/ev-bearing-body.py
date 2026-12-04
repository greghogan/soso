"""Axle plate with a recessed seat for a metal bearing. Dimensions in mm."""
from workshop_geometry import plate

BEARING_OD = 17.0          # Measure your 6 mm ID bearing before sizing the pocket.
BEARING_WIDTH = 6.0
DIAMETRAL_PLAY = 0.30
AXIAL_PLAY = 0.20
CAP_PILOT = 1.0            # Match ev-bearing-cap.
SHOULDER = 2.0
OPENING = 13.6             # Expose the inner ring and seal.
WIDTH = 38.0
HEIGHT = 30.0
CORNER = 4.0
BOLT_X, BOLT_Y = 26.0, 18.0
BOLT_HOLE = 3.5

depth = BEARING_WIDTH + AXIAL_PLAY + CAP_PILOT
total = depth + SHOULDER
seat = BEARING_OD + DIAMETRAL_PLAY
assert 0 < OPENING < BEARING_OD - 2
assert min(WIDTH - BOLT_X, HEIGHT - BOLT_Y) > BOLT_HOLE + 4
assert BOLT_X > seat + BOLT_HOLE + 2 and HEIGHT > seat + 4
assert min(AXIAL_PLAY, CAP_PILOT, SHOULDER, DIAMETRAL_PLAY) > 0

part = (plate(WIDTH, HEIGHT, total)
        .edges("|Z").fillet(CORNER)
        .faces(">Z").workplane().circle(seat / 2).cutBlind(-depth)
        .faces(">Z").workplane().circle(OPENING / 2).cutThruAll())
holes = [(i*BOLT_X/2, j*BOLT_Y/2) for i in (-1, 1) for j in (-1, 1)]
part = part.faces(">Z").workplane().pushPoints(holes).hole(BOLT_HOLE)
