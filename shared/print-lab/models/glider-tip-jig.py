"""Elastic Launched Glider B · print two and turn one 180 degrees on the board."""
import math

import cadquery as cq

# All lengths in mm. The origin lies under the joint at the front of the jig.
TIP_LENGTH = 36.0       # measured along the tilted underside
DIHEDRAL_DEG = 18.0     # angle from the level center panel
CHORD_SUPPORT = 34.0    # narrower than the 38 mm tip chord
INBOARD = 18.0          # flat shelf extends this far toward the wing center
SHELF_HEIGHT = 4.0      # match any separate center support to this thickness
GLUE_GAP = 6.0          # relief centered on the glue joint
FLOOR_HEIGHT = 2.4
WINDOW_WIDTH = 21.0     # through the jig, between the two bearing strips
END_WEB = 5.0
INDEX_DEPTH = 2.5       # side notches point at the joint centerline

angle = math.radians(DIHEDRAL_DEG)
run = TIP_LENGTH * math.cos(angle)
rise = TIP_LENGTH * math.sin(angle)
gap = GLUE_GAP / 2
assert 0 < FLOOR_HEIGHT < SHELF_HEIGHT
assert 0 < gap < min(INBOARD, run)
assert CHORD_SUPPORT > WINDOW_WIDTH + 2 * INDEX_DEPTH
assert run + INBOARD > 2 * END_WEB + WINDOW_WIDTH

# Positive X points outboard. A recessed floor keeps the seam off the plastic.
profile = [
    (-INBOARD, 0), (run, 0), (run, SHELF_HEIGHT + rise),
    (gap, SHELF_HEIGHT + gap * math.tan(angle)), (gap, FLOOR_HEIGHT),
    (-gap, FLOOR_HEIGHT), (-gap, SHELF_HEIGHT), (-INBOARD, SHELF_HEIGHT),
]
part = cq.Workplane("XZ").polyline(profile).close().extrude(-CHORD_SUPPORT)
window = (cq.Workplane("XY").center((run - INBOARD) / 2, CHORD_SUPPORT / 2)
          .slot2D(run + INBOARD - 2 * END_WEB, WINDOW_WIDTH)
          .extrude(SHELF_HEIGHT + rise + 1))
part = part.cut(window)
for edge, tip in [(0, INDEX_DEPTH), (CHORD_SUPPORT, CHORD_SUPPORT - INDEX_DEPTH)]:
    notch = (cq.Workplane("XY").polyline([(-gap, edge), (0, tip), (gap, edge)])
             .close().extrude(SHELF_HEIGHT + 1))
    part = part.cut(notch)
