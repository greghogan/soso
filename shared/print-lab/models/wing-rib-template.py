"""Trace a repeatable camber datum for the Wright Stuff C practice wing."""
import cadquery as cq

# mm. Bottom of the tool runs parallel to the chord. Top edge is the tracing line.
CHORD, PEAK_X, RISE = 100.0, 40.0, 3.5
BASE, THICK = 17.0, 2.4
SAMPLES = 32
assert 10 < PEAK_X < CHORD - 10 and 0 < RISE < BASE / 2
assert SAMPLES >= 20

# Two parabolic arcs share a horizontal tangent at the crest.
def profile(x):
    arm = PEAK_X if x <= PEAK_X else CHORD - PEAK_X
    return BASE + RISE * (1 - ((x - PEAK_X) / arm) ** 2)

xs = [CHORD - (CHORD - PEAK_X) * i / SAMPLES for i in range(SAMPLES)]
xs += [PEAK_X * (1 - i / SAMPLES) for i in range(SAMPLES + 1)]
part = (cq.Workplane("XY").polyline([(0, 0), (CHORD, 0)] + [(x, profile(x)) for x in xs])
        .close().extrude(THICK))
part = part.cut(cq.Workplane("XY").center(CHORD/2, BASE/2)
                .slot2D(CHORD - 18, 7).extrude(THICK + 1))
# Center this notch on the measured crest station before tracing.
notch = [(PEAK_X-2, -1), (PEAK_X+2, -1), (PEAK_X, 2)]
part = part.cut(cq.Workplane("XY").polyline(notch).close().extrude(THICK + 1))
