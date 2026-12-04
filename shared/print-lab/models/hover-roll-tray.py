"""Intact roll tray, long axis parallel to travel. A keeper spans the bosses."""
import cadquery as cq

# Dimensions in mm. Revise the matching keeper pitch if the roll width changes.
LENGTH, WIDTH = 96.0, 28.0
WALL, FLOOR, LIP = 1.6, 1.6, 14.0
HEADROOM = 24.0         # distance from floor surface to underside of keeper
BOSS_D = 10.0
PITCH = WIDTH + BOSS_D + 1
PILOT = 2.5             # M3 x 0.5 starting size, measure and finish after cooling
DEPTH = 13.0
assert WIDTH < PITCH - BOSS_D < WIDTH + 2 * WALL
assert HEADROOM > LIP and 0 < DEPTH < HEADROOM
assert BOSS_D >= PILOT + 4 and LENGTH > 2 * WIDTH

part = (cq.Workplane("XY").rect(WIDTH+2*WALL, LENGTH+2*WALL)
        .extrude(FLOOR+LIP).edges("|Z").fillet(2.4))
inside = (cq.Workplane("XY", origin=(0, 0, FLOOR)).rect(WIDTH, LENGTH)
          .extrude(LIP+1).edges("|Z").fillet(1))
part = part.cut(inside)
# Keep the underside solid so the fasteners do not enter the deck.
height = FLOOR + HEADROOM
for x in [-PITCH/2, PITCH/2]:
    boss = cq.Workplane("XY").center(x, 0).circle(BOSS_D/2).extrude(height)
    bore = (cq.Workplane("XY", origin=(x, 0, height-DEPTH))
            .circle(PILOT/2).extrude(DEPTH+1))
    part = part.union(boss).cut(bore)

# Keep the deck contact rim, tower roots, end stops and three crossbars.
# U-shaped side cutouts open upward so no long bridges need support.
for station in (-35, -12, 12, 35):
    relief = (cq.Workplane("XY").center(0, station).rect(WIDTH - 5, 18)
              .extrude(FLOOR + 1).edges("|Z").fillet(2))
    part = part.cut(relief)
for station in (-28, 28):
    notch = (cq.Workplane("YZ", origin=(-WIDTH, station, FLOOR + 4 + LIP / 2))
             .rect(30, LIP).extrude(2 * WIDTH).edges("|X").fillet(3))
    part = part.cut(notch)
