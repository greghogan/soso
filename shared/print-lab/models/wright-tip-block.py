"""Wright Stuff C · camber-clear support for the leading and trailing members."""
import cadquery as cq

# All dimensions in mm. X = 0 is the wing joint, outside the printed footprint.
CHORD = 100.0
TIP_RUN = 40.0          # projected span of one tip from its joint
TIP_RISE = 18.0         # above board level, not an angle
ROOT_GAP = 10.0         # leave the joint accessible
OUTBOARD = 6.0          # level landing beyond the tip datum
RAIL_WIDTH = 4.0        # supports chord ends while leaving the rib clear
BASE_HEIGHT = 1.8
WEB = 4.5               # frame width alongside the central window
INDEX = 2.5             # depth on each end of the sight marks

assert 0 < ROOT_GAP < TIP_RUN and 0 < INDEX < min(OUTBOARD, WEB)
slope = TIP_RISE / TIP_RUN
assert 0 < BASE_HEIGHT < slope * ROOT_GAP
width = TIP_RUN + OUTBOARD - ROOT_GAP
assert width > 2 * WEB and CHORD > 2 * RAIL_WIDTH + 4 * WEB

# Low frame, with a long open window so the projected tip line remains visible.
part = (cq.Workplane("XY").box(width, CHORD, BASE_HEIGHT,
                               centered=(False, False, False))
        .translate((ROOT_GAP, 0, 0)))
slot = (cq.Workplane("XY").center(ROOT_GAP + width / 2, CHORD / 2)
        .slot2D(CHORD - 2 * (RAIL_WIDTH + WEB), width - 2 * WEB, angle=90)
        .extrude(BASE_HEIGHT + 1))
part = part.cut(slot)
# Both shoulders meet the tip line. The sloping approach avoids lifting the
# panel too high by propping the inboard end of a flat block under the wing.
section = [(ROOT_GAP, BASE_HEIGHT), (TIP_RUN + OUTBOARD, BASE_HEIGHT),
           (TIP_RUN + OUTBOARD, TIP_RISE), (TIP_RUN, TIP_RISE),
           (ROOT_GAP, ROOT_GAP * slope)]
for position in (0, CHORD - RAIL_WIDTH):
    rail = (cq.Workplane("XZ").polyline(section).close().extrude(-RAIL_WIDTH)
            .translate((0, position, 0)))
    part = part.union(rail)
# Open sight cuts point inward at the projected line near the two chord ends.
for center in (RAIL_WIDTH + WEB, CHORD - RAIL_WIDTH - WEB):
    notch = (cq.Workplane("XY").polyline([(TIP_RUN, center),
              (TIP_RUN + OUTBOARD, center - INDEX),
              (TIP_RUN + OUTBOARD, center + INDEX)])
             .close().extrude(BASE_HEIGHT + 1))
    part = part.cut(notch)
