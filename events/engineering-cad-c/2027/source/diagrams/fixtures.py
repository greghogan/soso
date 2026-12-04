"""Editable solid models for the four SOSO Engineering CAD practice fixtures."""

import json
from math import pi
from pathlib import Path

import cadquery as cq

DENSITIES = {"Aluminum": 2700, "Steel": 7850, "Brass": 8500, "ABS": 1040}


def block(dx, dy, dz):
    return cq.Workplane("XY").box(dx, dy, dz, centered=(False, False, False))


def cylinder(diameter, depth, x=0, y=0, z=0):
    return cq.Workplane("XY").circle(diameter / 2).extrude(depth).translate((x, y, z))


def pin(stem_height):
    return cylinder(8, stem_height).union(cylinder(12, 4, z=stem_height))


# The drawing plates and these solids share the station schedule.
STATIONS = json.loads(Path(__file__).with_name("stations.json").read_text())


def timed_fixtures():
    cases = {}
    for title, case in STATIONS.items():
        base = block(*case["base"])
        level = case["base"][2]
        pieces = []
        for row in case["stations"]:
            letter, (x, y), (a, b, h) = row["letter"], row["axis"], row["pad"]
            d, (head, cap), recess, depth = row["stem"], row["head"], row["seat"], row["insert"]
            assert depth < level and d < head < min(a, b) - 2 and 0 <= recess < cap
            base = base.cut(cylinder(d, level, x, y))
            pad = block(a, b, h).cut(cylinder(d, h, a/2, b/2))
            if recess:
                pad = pad.cut(cylinder(head + 2, recess, a/2, b/2, h - recess))
            length = h - recess + depth
            stem = cylinder(d, length).union(cylinder(head, cap, z=length))
            if title == "Bridge":
                stem = stem.cut(cylinder(4, 3, z=length + cap - 3))
            pieces.append(("Pad " + letter, pad, "Aluminum", (x-a/2, y-b/2, level)))
            pieces.append(("Pin " + letter, stem, "Steel" if title == "Index" else "Brass", (x, y, level-depth)))
        cases[title + " Fixture"] = [(title + " Base", base, "Aluminum", (0, 0, 0)), *pieces]
    return cases


def fixtures():
    locator_base = block(84, 60, 8)
    for x, y in ((18, 24), (44, 34), (66, 40)):
        locator_base = locator_base.cut(cylinder(8, 8, x, y))
    locator_plate = (
        block(42, 30, 6).cut(cylinder(8, 6, 8, 12)).cut(cylinder(8, 6, 34, 22))
        .cut(cylinder(14, 2, 8, 12, 4))
    )
    stop_block = (
        block(20, 14, 18).cut(block(6, 14, 6).translate((0, 0, 12)))
        .cut(cylinder(8, 18, 12, 7))
    )
    gauge_base = block(112, 72, 10).cut(cylinder(8, 10, 82, 49)).cut(cylinder(8, 10, 56, 58))
    guide_rail = (
        block(68, 18, 12).cut(block(40, 8, 5).translate((14, 5, 7)))
        .cut(cylinder(6, 8, 8, 9, 4))
    )
    bushing = cylinder(20, 5).union(cylinder(14, 13, z=5)).cut(cylinder(8, 18))
    wedge_outline = cq.Wire.makePolygon([cq.Vector(x, 0, z) for x, z in ((0, 0), (32, 0), (32, 3), (0, 7))], close=True)
    wedge = cq.Workplane("XY").add(cq.Solid.extrudeLinear(wedge_outline, [], cq.Vector(0, 8, 0)))
    key = wedge.cut(cylinder(4, 7, 8, 4))
    weight = block(28, 22, 20).cut(block(16, 10, 9).translate((5, 5, 11))).cut(cylinder(6, 20, 14, 18.5))
    return {
        **timed_fixtures(),
        "Locator Fixture": [
            ("Fixture Base", locator_base, "Aluminum", (0, 0, 0)),
            ("Locator Plate", locator_plate, "Aluminum", (10, 12, 8)),
            ("Shoulder Pin", pin(10), "Steel", (18, 24, 2)),
            ("Stop Block", stop_block, "Steel", (54, 33, 8)),
        ],
        "Gauge Fixture": [
            ("Gauge Base", gauge_base, "Aluminum", (0, 0, 0)),
            ("Guide Rail", guide_rail, "Steel", (15, 12, 10)),
            ("Flanged Bushing", bushing, "Brass", (82, 49, 10)),
            ("Key", key, "ABS", (33, 17, 17)),
            ("Weight Block", weight, "Steel", (10, 43, 10)),
            ("Cross Pin", pin(20), "Steel", (82, 49, 8)),
        ],
    }


def analytic_properties():
    """Return independent volume and first-moment calculations in millimeters."""
    def box(dx, dy, dz, x=0, y=0, z=0):
        return dx * dy * dz, (x + dx / 2, y + dy / 2, z + dz / 2)

    def disk(diameter, dz, x=0, y=0, z=0):
        return pi * (diameter / 2) ** 2 * dz, (x, y, z + dz / 2)

    def removed(primitive):
        volume, center = primitive
        return -volume, center

    def composite(*primitives):
        volume = sum(quantity for quantity, _ in primitives)
        center = tuple(sum(quantity * centroid[axis] for quantity, centroid in primitives) / volume for axis in range(3))
        return volume, center

    hole_area = 4 * pi
    wedge_volume = 1280
    wedge_x_moment = 8 * (7 * 32**2 / 2 - 32**3 / 24)
    wedge_z_moment = 4 * (49 * 32 - 7 * 32**2 / 8 + 32**3 / 192)
    hole_volume = 6 * hole_area
    hole_x_moment = hole_area * (8 * 6 - 1 / 8)
    hole_z_moment = hole_area * (6**2 + 1 / 64) / 2
    timed = {}
    for title, case in STATIONS.items():
        t = case["base"][2]
        base = [box(*case["base"])]
        for station in case["stations"]:
            name = station["letter"]
            a, b, h = station["pad"]
            d, s = station["stem"], station["seat"]
            diameter, height = station["head"]
            base.append(removed(disk(d, t, *station["axis"])))
            # Drill the narrow portion and subtract the wide upper portion only once.
            timed["Pad " + name] = composite(box(a, b, h), removed(disk(d, h-s, a/2, b/2)),
                                            removed(disk(diameter+2, s, a/2, b/2, h-s)))
            length = h - s + station["insert"]
            pin_parts = [disk(d, length), disk(diameter, height, z=length)]
            if title == "Bridge":
                pin_parts.append(removed(disk(4, 3, z=length+height-3)))
            timed["Pin " + name] = composite(*pin_parts)
        timed[title + " Base"] = composite(*base)
    return {
        **timed,
        "Fixture Base": composite(box(84, 60, 8), *(removed(disk(8, 8, x, y)) for x, y in ((18, 24), (44, 34), (66, 40)))),
        "Locator Plate": composite(box(42, 30, 6), removed(disk(8, 6, 8, 12)), removed(disk(8, 6, 34, 22)), removed(disk(14, 2, 8, 12, 4)), disk(8, 2, 8, 12, 4)),
        "Shoulder Pin": composite(disk(8, 10), disk(12, 4, z=10)),
        "Stop Block": composite(box(20, 14, 18), removed(box(6, 14, 6, z=12)), removed(disk(8, 18, 12, 7))),
        "Gauge Base": composite(box(112, 72, 10), removed(disk(8, 10, 82, 49)), removed(disk(8, 10, 56, 58))),
        "Guide Rail": composite(box(68, 18, 12), removed(box(40, 8, 5, 14, 5, 7)), removed(disk(6, 8, 8, 9, 4))),
        "Flanged Bushing": composite(disk(20, 5), disk(14, 13, z=5), removed(disk(8, 18))),
        "Key": composite(
            (wedge_volume, (wedge_x_moment / wedge_volume, 4, wedge_z_moment / wedge_volume)),
            (-hole_volume, (hole_x_moment / hole_volume, 4, hole_z_moment / hole_volume)),
        ),
        "Weight Block": composite(box(28, 22, 20), removed(box(16, 10, 9, 5, 5, 11)), removed(disk(6, 20, 14, 18.5))),
        "Cross Pin": composite(disk(8, 20), disk(12, 4, z=20)),
    }


def verified_answers():
    from itertools import combinations
    from math import isclose

    analytic = analytic_properties()
    answers = {}
    for case, parts in fixtures().items():
        translated_solids = []
        part_results = []
        for name, part, material, offset in parts:
            solid = part.val()
            assert solid.isValid() and len(solid.Solids()) == 1, name
            volume, centroid = analytic[name]
            assert isclose(volume, solid.Volume(), abs_tol=1e-6), name
            assert all(isclose(a, b, abs_tol=1e-6) for a, b in zip(centroid, solid.Center().toTuple())), name
            translated_solids.append((name, part.translate(offset).val()))
            part_results.append({
                "name": name,
                "material": material,
                "density_kg_m3": DENSITIES[material],
                "volume_mm3": volume,
                "mass_g": volume * DENSITIES[material] / 1e6,
                "center_mm": [position + translation for position, translation in zip(centroid, offset)],
                "offset_mm": offset,
            })
        for (first_name, first), (second_name, second) in combinations(translated_solids, 2):
            overlap = first.intersect(second).Volume()
            assert abs(overlap) < 1e-6, (first_name, second_name, overlap)
        mass = sum(part["mass_g"] for part in part_results)
        center = [sum(part["mass_g"] * part["center_mm"][axis] for part in part_results) / mass for axis in range(3)]
        answers[case] = {"parts": part_results, "mass_g": mass, "center_mm": center}
    return answers


def export_practice(output):
    """Regenerate the neutral files from the editable solid definitions."""
    from math import isclose
    import re

    def normalize(path):
        data = path.read_bytes()
        path.write_bytes(re.sub(
            rb"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}", b"2026-11-30T00:00:00", data, count=1
        ))

    output.mkdir(parents=True, exist_ok=True)
    answers = verified_answers()
    for case, parts in fixtures().items():
        directory = output / case
        directory.mkdir(exist_ok=True)
        assembly = cq.Assembly(name=case.replace(" ", "_"))
        for name, solid, _, offset in parts:
            path = directory / f"{name}.step"
            cq.exporters.export(solid, str(path))
            reimported = cq.importers.importStep(str(path)).val()
            assert reimported.isValid() and len(reimported.Solids()) == 1
            assert isclose(reimported.Volume(), solid.val().Volume(), abs_tol=1e-6), name
            normalize(path)
            assembly.add(solid, name=name.replace(" ", "_"), loc=cq.Location(cq.Vector(*offset)))

        path = directory / f"{case}.step"
        assembly.export(str(path), mode="default")
        imported_solids = cq.importers.importStep(str(path)).solids().vals()
        quantity = sum(part["volume_mm3"] for part in answers[case]["parts"])
        assert len(imported_solids) == len(parts)
        assert isclose(sum(solid.Volume() for solid in imported_solids), quantity, abs_tol=1e-5)
        normalize(path)
    (output / "answers.json").write_text(json.dumps(answers, indent=2) + "\n")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    export_practice(parser.parse_args().output)
