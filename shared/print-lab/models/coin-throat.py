"""Two independent bench checks for a coin-trigger prototype. Millimetres."""
import cadquery as cq

quarter_gap = 22.5         # between the two open fingers
slot_length = 25.5         # entry slot in the handle
slot_width = 2.6           # cheek spacing to test with practice coins
finger_length = 14.0
finger_width = 6.0
handle = 16.0
thickness = 4.0
width = quarter_gap + 2 * finger_width
assert width - slot_length > 4 and handle - slot_width > 4
left, right = finger_width, finger_width + quarter_gap
end = handle + finger_length
outline = [(0, 0), (width, 0), (width, end), (right, end),
           (right, handle), (left, handle), (left, end), (0, end)]
part = (cq.Workplane("XY").polyline(outline).close().extrude(thickness)
        .faces(">Z").workplane().center(width/2, handle/2)
        .rect(slot_length, slot_width).cutThruAll())
