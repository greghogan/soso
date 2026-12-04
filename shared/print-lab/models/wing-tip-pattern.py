"""Elastic Launched Glider B. Reversible template for a pair of flat tip blanks."""
import cadquery as cq

# All lengths in mm. Origin at the leading edge of the root.
SPAN, ROOT, TIP = 36.0, 54.0, 38.0
PLATE, BORDER = 2.4, 7.0
TAPER_FRACTION = 0.20
WIDTH, MARGIN = 1.6, 3.0
assert ROOT >= TIP > 3 * BORDER
assert SPAN > 2 * BORDER
assert TAPER_FRACTION * TIP > WIDTH / 2 + 2
assert TAPER_FRACTION * ROOT + WIDTH / 2 + 2 < 2 * BORDER

def chord(x):
    return ROOT + (TIP - ROOT) * x / SPAN

def profile(points, depth):
    return cq.Workplane("XY").polyline(points).close().extrude(depth)

part = profile([(0, 0), (SPAN, 0), (SPAN, TIP), (0, ROOT)], PLATE)
a, b = BORDER, SPAN - BORDER
window = profile([(a, a), (b, a), (b, chord(b) - 2 * BORDER),
                  (a, chord(a) - 2 * BORDER)], PLATE + 1).edges("|Z").fillet(2.5)
# The center of the narrow pencil slot follows the boundary of the rear fifth.
a, b = MARGIN, SPAN - MARGIN
ya, yb = (chord(x) * (1 - TAPER_FRACTION) for x in (a, b))
r = WIDTH / 2
slot = profile([(a, ya-r), (b, yb-r), (b, yb+r), (a, ya+r)], PLATE + 1)
part = part.cut(window).cut(slot)
