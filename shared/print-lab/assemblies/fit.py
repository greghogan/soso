"""Assemble the supplied STEP parts and check nominal clearances with CadQuery 2.6.1.

Run in this directory or from the full extracted workshop ZIP. These assemblies
are for inspection in CAD. Slice individual STLs instead of the assemblies.
"""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import cadquery as cq

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def component(name):
    path = ROOT / 'solids' / (name + '.step')
    if not path.exists():
        path = ROOT / name / (name + '.step')
    parts = cq.importers.importStep(str(path)).solids().vals()
    if not (len(parts) == 1 and parts[0].isValid()):
        raise ValueError(f"component: expected len(parts) == 1 and parts[0].isValid()")
    return path, parts[0]


def write(name, parts, sources, directory):
    assembly = cq.Assembly(name=name)
    for label, (shape, color) in parts.items():
        assembly.add(shape, name=label, color=cq.Color(*color))
    # Faces intentionally touch at the shoulder, saddle and straight seam.
    for (a, _), (b, _) in combinations(parts.values(), 2):
        if not (a.intersect(b).Volume() < 1e-6):
            raise ValueError(f"write: expected a.intersect(b).Volume() < 1e-6")
    target = directory / (name + '.step')
    assembly.export(str(target))
    target.write_bytes(re.sub(rb"'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d'",
                              b"'2026-12-11T00:00:00'", target.read_bytes(), count=1))
    imported = cq.importers.importStep(str(target)).solids().vals()
    if not (len(imported) == len(parts)):
        raise ValueError(f"write: expected len(imported) == len(parts)")
    if not (all(s.isValid() for s in imported)):
        raise ValueError(f"write: expected all(s.isValid() for s in imported)")
    if not (abs(sum(s.Volume() for s in imported) - sum(s.Volume() for s, _ in parts.values())) < 1e-4):
        raise ValueError(f"write: expected abs(sum(s.Volume() for s in imported) - sum(s.Volume() for s, _ in parts.values())) < 1e-4")
    print(name, len(parts), 'solids, no overlapping material')
    return {p.name: sha256(p.read_bytes()).hexdigest() for p in [*sources, target]}


def coaster(directory):
    base_file, base = component('coaster-joint-saddle')
    track_file, track = component('coaster-track-coupon')
    half_length = track.BoundingBox().xlen / 2
    seat = 3.2
    left = track.translate((-half_length, 0, seat))
    right = track.rotate((0, 0, 0), (0, 0, 1), 180).translate((half_length, 0, seat))
    for x in [-30, -0.1, 0, 0.1, 30]:
        ball = cq.Solid.makeSphere(8, (x, 0, seat + 2 + 8), angleDegrees1=-90)
        for piece in (left, right, base):
            if not (piece.intersect(ball).Volume() < 1e-6):
                raise ValueError(f"coaster: expected piece.intersect(ball).Volume() < 1e-6")
        if not (min(ball.distance(left), ball.distance(right)) < 1e-5):
            raise ValueError(f"coaster: expected min(ball.distance(left), ball.distance(right)) < 1e-5")
    return write('track-joint', {'Saddle': (base, (.10,.27,.36)),
                                'Left-track': (left, (.08,.63,.61)),
                                'Right-track': (right, (.95,.56,.21))},
                 [base_file, track_file], directory)


def clearance(directory):
    gauge=json.loads((ROOT/"models/workshop_geometry/interfaces.json").read_text())["gauge"]
    x,y=1.5*gauge["pitch_mm"],gauge["width_mm"]/2
    radial=gauge["allowances_mm"][1]/2
    plate_file, plate = component('bore-ladder')
    pin_file, pin = component('cross-pin')
    # Invert from print orientation. Use the second bore from the clipped end.
    plate_height = plate.BoundingBox().zmax
    pin = pin.rotate((0, 0, 0), (1, 0, 0), 180).translate((x, y, plate_height + gauge["head_height_mm"]))
    if not (pin.distance(plate) < 1e-6):
        raise ValueError(f"clearance: expected pin.distance(plate) < 1e-6")
    test = cq.Solid.makeCylinder(gauge["pin_mm"]/2, plate_height - .2, (x, y, .1))
    if not (abs(test.distance(plate) - radial) < 1e-5):
        raise ValueError(f"clearance: expected abs(test.distance(plate) - radial) < 1e-5")
    return write('pin-fit', {'Bore-ladder': (plate, (.08,.53,.58)), 'Cross-pin': (pin, (.95,.56,.21))},
                 [plate_file, pin_file], directory)


if __name__ == '__main__':
    with TemporaryDirectory(dir=HERE) as tmp:
        output = Path(tmp)
        hashes = {**coaster(output), **clearance(output)}
        (output / 'checksums.json').write_text(json.dumps(hashes, sort_keys=True, indent=2) + '\n')
        for file in output.iterdir():
            file.replace(HERE / file.name)
