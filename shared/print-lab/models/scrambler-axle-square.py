"""Reversible layout fence for the Scrambler deck. All dimensions in mm."""
import cadquery as cq

DECK_LENGTH = 365.0
DECK_WIDTH = 110.0
REAR_STATION = 45.0          # From the square rear end
FRONT_STATION = 285.0        # From that same rear end
PLATE = 2.0
LIP_THICKNESS = 2.8
LIP_HEIGHT = 6.0             # Below the plate when flipped onto a 9 mm deck
EXTENSION = 4.0              # Beyond both long edges of the deck
TRANSFER_SLOT = 8.0          # Mark along the edge farther from the locating lip
END_WEB = 6.0                # Connects the plate on each side of the slot
WINDOW_INSET = 5.0           # Material retained around each inspection window
WINDOW_RADIUS = 3.0

nose_offset = DECK_LENGTH - FRONT_STATION
width = DECK_WIDTH + 2 * EXTENSION
assert 0 < REAR_STATION - TRANSFER_SLOT < REAR_STATION < nose_offset
assert END_WEB > EXTENSION and END_WEB * 2 < width

# The inside face of the lip is x = 0. The opposite outer edge is x = 80.
part = (cq.Workplane("XY", origin=(-LIP_THICKNESS, 0, 0))
        .box(nose_offset + LIP_THICKNESS, width, PLATE, centered=(False, True, False)))
lip = (cq.Workplane("XY", origin=(-LIP_THICKNESS, 0, PLATE))
       .box(LIP_THICKNESS, width, LIP_HEIGHT, centered=(False, True, False)))
slot = (cq.Workplane("XY", origin=(REAR_STATION - TRANSFER_SLOT, 0, -1))
        .box(TRANSFER_SLOT, width - 2 * END_WEB, PLATE + 2, centered=(False, True, False)))
part = part.union(lip).cut(slot)
for near, far in ((0, REAR_STATION - TRANSFER_SLOT), (REAR_STATION, nose_offset)):
    length = far - near - 2 * WINDOW_INSET
    assert length > 2 * WINDOW_RADIUS
    window = (cq.Workplane("XY", origin=((near + far) / 2, 0, PLATE / 2))
              .box(length, width - 2 * WINDOW_INSET, PLATE + 2)
              .edges("|Z").fillet(WINDOW_RADIUS))
    part = part.cut(window)

part = part.solids()
