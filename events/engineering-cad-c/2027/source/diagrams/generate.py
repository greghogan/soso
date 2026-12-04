"""Generate Engineering CAD orthographic practice plates and explanatory diagrams."""

import argparse
from html import escape
from pathlib import Path

INK = "#153448"
MUTED = "#536773"
TEAL = "#126365"
BLUE = "#dbebed"
GOLD = "#945421"
SAND = "#f8e9d5"


def label(x, y, words, size=18, anchor="start", color=INK, weight="normal"):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-family="DejaVu Sans,sans-serif" '
            f'font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(words)}</text>')


def line(x, y, x2, y2, color=INK, dashed=False):
    pattern = ' stroke-dasharray="6 5"' if dashed else ""
    return f'<path d="M{x} {y}L{x2} {y2}" stroke="{color}" stroke-width="1.7"{pattern}/>'


def rectangle(x, y, width, height, fill=BLUE, stroke=INK, dashed=False):
    pattern = ' stroke-dasharray="6 5"' if dashed else ""
    return (f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="2"{pattern}/>')


def circle(x, y, radius, fill="white", stroke=INK, dashed=False):
    pattern = ' stroke-dasharray="6 5"' if dashed else ""
    return (f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="2"{pattern}/>')


def poly(points, fill=BLUE, stroke=INK):
    coords = " ".join(f"{x},{y}" for x, y in points)
    return f'<polygon points="{coords}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'


def dim_h(start, end, y, value):
    return [
        line(start, y, end, y, MUTED), line(start, y - 5, start, y + 5, MUTED),
        line(end, y - 5, end, y + 5, MUTED),
        label((start + end) / 2, y + 21, str(value), 17, "middle"),
    ]


def bore(x, y, radius):
    return [
        circle(x, y, radius), line(x - radius - 5, y, x + radius + 5, y, TEAL, True),
        line(x, y - radius - 5, x, y + radius + 5, TEAL, True),
    ]


def save(directory, name, title, parts, width=720, height=360):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" role="img"><title>{escape(title)}</title>\n'
           + "\n".join(parts) + "\n</svg>\n")
    (directory / f"{name}.svg").write_text(svg)


def plate(directory, name, title, dims, *, holes=(), pocket=None, blind_depth=0, notch=False, wedge=False, note=()):
    dx, dy, dz = dims
    scale = min(6, 350 / dx, 136 / dy, 95 / dz)
    left, floor_top, floor_front = 100, 184, 319
    px = lambda x: left + scale * x
    py = lambda y: floor_top - scale * y
    pz = lambda z: floor_front - scale * z
    shapes = [
        label(18, 24, "TOP · XY", weight="bold"),
        label(18, 216, "FRONT · XZ", weight="bold"),
        rectangle(left, py(dy), dx * scale, dy * scale),
    ]
    if pocket:
        x, y, width, depth, _ = pocket
        shapes.append(rectangle(px(x), py(y + depth), width * scale, depth * scale, SAND, GOLD))
    if notch:
        shapes.append(line(px(6), py(dy), px(6), floor_top, GOLD))
    for x, y, diameter, counterbore in holes:
        if counterbore:
            shapes.append(circle(px(x), py(y), counterbore * scale / 2, SAND, GOLD))
        shapes.extend(bore(px(x), py(y), diameter * scale / 2))
    if wedge:
        shapes.append(poly([(px(0), pz(0)), (px(dx), pz(0)), (px(dx), pz(3)), (px(0), pz(7))]))
    elif notch:
        shapes.append(poly([(px(0), pz(0)), (px(dx), pz(0)), (px(dx), pz(dz)), (px(6), pz(dz)), (px(6), pz(12)), (px(0), pz(12))]))
    else:
        shapes.append(rectangle(left, pz(dz), dx * scale, dz * scale))
    if pocket:
        x, _, width, _, depth = pocket
        shapes.extend([
            line(px(x), pz(dz), px(x), pz(dz-depth), MUTED, True),
            line(px(x+width), pz(dz), px(x+width), pz(dz-depth), MUTED, True),
            line(px(x), pz(dz-depth), px(x+width), pz(dz-depth), MUTED, True),
        ])
    for x, _, diameter, counterbore in holes:
        lower = dz - blind_depth if blind_depth else 0
        radius = diameter / 2
        for edge in (x-radius, x+radius):
            upper = 7-edge/8 if wedge else dz-2 if counterbore else dz
            shapes.append(line(px(edge), pz(lower), px(edge), pz(upper), MUTED, True))
        if blind_depth:
            shapes.append(line(px(x-radius), pz(lower), px(x+radius), pz(lower), MUTED, True))
        if counterbore:
            for left_edge, right_edge in ((x-counterbore/2, x-radius), (x+counterbore/2, x+radius)):
                outer = left_edge if left_edge < x else right_edge
                shapes.extend([
                    line(px(outer), pz(dz), px(outer), pz(dz-2), MUTED, True),
                    line(px(left_edge), pz(dz-2), px(right_edge), pz(dz-2), MUTED, True),
                ])
    shapes.extend(dim_h(left, px(dx), 336, dx))
    shapes += [
        line(left, floor_top, left - 30, floor_top, TEAL),
        line(left, floor_top, left, floor_top + 12, TEAL),
        label(left - 10, floor_top - 7, "0", 16, "end", TEAL),
        label(498, 69, f"Overall X × Y × Z", weight="bold"),
        label(498, 99, f"{dx} × {dy} × {dz} mm", 21),
    ]
    for index, words in enumerate(note):
        shapes.append(label(498, 143 + 26 * index, words, 17))
    save(directory, name, title, shapes)


def axial(directory, name, title, bands, bore_diameter=0):
    cx, y_top, y_bottom = 242, 85, 320
    zoom = 5.2
    shapes = [
        label(18, 24, "TOP · XY", weight="bold"),
        label(18, 176, "FRONT · XZ", weight="bold"),
        
    ]
    visible_diameters = {diameter for diameter, _ in bands} if bore_diameter else {bands[-1][0]}
    for diameter in sorted(visible_diameters, reverse=True):
        shapes.append(circle(cx, y_top, diameter * zoom / 2, BLUE))
    if bore_diameter:
        shapes.append(circle(cx, y_top, bore_diameter * zoom / 2))
    shapes.extend([line(cx, 25, cx, 143, TEAL, True), line(cx - 65, y_top, cx + 65, y_top, TEAL, True)])
    segments = []
    z = 0
    for diameter, height in bands:
        segments.append((z, z + height, diameter))
        z += height
    right = [(cx + diameter * zoom / 2, y_bottom - distance * zoom)
             for low, high, diameter in segments for distance in (low, high)]
    left = [(2 * cx - x, y) for x, y in reversed(right)]
    shapes.append(poly(right + left))
    shapes.extend([line(cx, y_bottom - z * zoom - 13, cx, y_bottom + 17, TEAL, True),
                   label(cx - 11, y_bottom + 24, "z = 0", 16, "end", TEAL)])
    for index, (low, high, diameter) in enumerate(segments):
        shapes.append(label(442, 195 + 32 * index, f"Ø{diameter}  ·  z {low}–{high} mm", 19))
    if bore_diameter:
        for side in (-1, 1):
            x = cx + side * bore_diameter * zoom / 2
            shapes.append(line(x, y_bottom - z * zoom, x, y_bottom, MUTED, True))
        shapes.append(label(442, 296, f"Ø{bore_diameter} through", 19))
    save(directory, name, title, shapes)


def layout(directory, name, title, dx, dy, holes, blocks, concentric, notes):
    left, bottom = 64, 296
    scale = min(235 / dy, 416 / dx)
    sx = lambda x: left + x * scale
    sy = lambda y: bottom - y * scale
    art = [
        label(22, 27, "ASSEMBLED PLAN · TOP VIEW", weight="bold"),
        rectangle(left, sy(dy), dx * scale, dy * scale, "#f6f8f8"),
        line(left, bottom + 24, left + 57, bottom + 24, TEAL),
        line(left - 24, bottom, left - 24, bottom - 54, TEAL),
        label(left + 65, bottom + 30, "+X", 17, color=TEAL),
        label(left - 46, bottom - 62, "+Y", 17, color=TEAL),
    ]
    for x, y, width, depth, key in blocks:
        art.append(rectangle(sx(x), sy(y + depth), width * scale, depth * scale, BLUE if key != "C" else SAND))
        art.append(label(sx(x + 2), sy(y + depth - 4), key, 16, weight="bold"))
    for x, y in holes:
        art.extend(bore(sx(x), sy(y), 4 * scale))
    for x, y, diameter, key in concentric:
        art.append(circle(sx(x), sy(y), diameter * scale / 2, SAND, GOLD))
        art.append(label(sx(x), sy(y) + 6, key, 16, "middle", INK, "bold"))
    for i, (key, description) in enumerate(notes):
        y = 86 + i * 39
        art.append(label(524, y, key, 17, weight="bold"))
        art.append(label(555, y, description, 17))
    save(directory, name, title, art)


def teaching(directory):
    save(directory, "datum", "Projected faces and an aligned bore axis", [
        label(24, 31, "TOP · XY", weight="bold"), rectangle(104, 51, 276, 101),
        *bore(171, 101, 18), *bore(311, 101, 18), circle(171, 101, 29, "none", GOLD),
        *[line(x, 133, x, 214, MUTED, True) for x in (171, 311)],
        label(24, 208, "FRONT · XZ", weight="bold"), rectangle(104, 228, 276, 40),
        line(153, 228, 153, 268, MUTED, True), line(189, 228, 189, 268, MUTED, True),
        line(293, 228, 293, 268, MUTED, True), line(329, 228, 329, 268, MUTED, True),
        label(420, 92, "Concentric top circles"), label(420, 118, "share an X–Y axis."),
        label(420, 223, "Hidden edges show the"), label(420, 248, "bore below the entry face."),
        line(104, 289, 162, 289, TEAL), label(170, 295, "+X", 17, color=TEAL),
        line(84, 266, 84, 234, TEAL), label(68, 226, "+Z", 17, color=TEAL),
    ], height=312)
    save(directory, "seat", "Counterbore shoulder contacts the floor at assembly Z equals 12", [
        label(23, 28, "SECTION THROUGH THE SHOULDER PIN", weight="bold"),
        poly([(61,160),(220,160),(220,141),(191,141),(191,116),(61,116)]),
        poly([(282,160),(441,160),(441,116),(311,116),(311,141),(282,141)]),
        rectangle(61,160,159,65,"#f1f5f5"), rectangle(282,160,159,65,"#f1f5f5"),
        poly([(196,97),(306,97),(306,141),(282,141),(282,207),(220,207),(220,141),(196,141)],SAND,GOLD),
        line(251,73,251,244,TEAL,True), line(308,141,485,141,GOLD),
        label(493,146,"Seat at global Z = 12",17),
        line(441,160,485,176,MUTED), label(493,182,"Top of base · Z = 8",17),
        label(61,263,"The shank shares the bore axis. The underside of the head sets height.",16),
    ], height=286)
    save(directory, "moments", "Equal volumes with different densities move a center of mass", [
        label(24, 30, "SAME GEOMETRY", weight="bold"),
        label(46, 74, "Equal mass", 18), rectangle(190, 52, 62, 43), rectangle(522, 52, 62, 43),
        line(221, 111, 553, 111, MUTED), circle(387, 111, 6, TEAL, TEAL),
        label(387, 139, "x = 30 mm", 17, "middle"),
        label(46, 194, "Right mass × 3", 18), rectangle(190, 172, 62, 43), rectangle(522, 172, 62, 43,SAND,GOLD),
        label(553, 199, "3m", 17, "middle", GOLD, "bold"), label(221, 199, "m", 17, "middle"),
        line(221, 231, 553, 231, MUTED), circle(470, 231, 6, TEAL, TEAL),
        label(470, 257, "x = 40 mm", 17, "middle"),
        label(221, 257, "x = 10 mm", 17, "middle"), label(580, 257, "x = 50 mm", 17, "middle"),
    ], height=277)


def covers(directory):
    # Each visible face is projected from the same isometric frame.
    for name, color in (("study-cover", "#12323e"), ("packet-cover", "#163c45")):
        shapes = [rectangle(0, 0, 720, 932, color, color)]
        px = lambda x, y, z: (338 + 4.4 * x - 4.4 * y, 425 + 2.26 * x + 2.26 * y - 4.55 * z)
        def box(x, y, z, dx, dy, dz, top, side):
            a, b, c, d = (px(u, v, z + dz) for u, v in ((x,y),(x+dx,y),(x+dx,y+dy),(x,y+dy)))
            corner = px(x+dx,y+dy,z)
            return [
                poly([b,c,corner,px(x+dx,y,z)],side,"#132d37"),
                poly([d,c,corner,px(x,y+dy,z)],side,"#132d37"),
                poly([a,b,c,d],top,"#132d37"),
            ]
        def stack(x, y, z, radius, height, top, side):
            import math
            ring = lambda level: [px(x+radius*math.cos(a*math.pi/18), y+radius*math.sin(a*math.pi/18), level) for a in range(36)]
            upper, lower = ring(z + height), ring(z)
            return [poly(upper[33:] + upper[:13] + list(reversed(lower[33:] + lower[:13])),side,"#132d37"), poly(upper,top,"#132d37")]
        for step in range(-70, 106, 14):
            shapes += [line(*px(step,-70,0),*px(step,110,0),"#315663"),
                       line(*px(-70,step,0),*px(110,step,0),"#315663")]
        shapes += box(0,0,4,76,61,8,"#a7ccd1","#4b8891")
        if name == "study-cover":
            shapes += box(15,11,12,40,27,8,"#e5e9df","#8eb1ae")
            shapes += stack(31,26,20,7,14,"#f6dfb0","#a77043")
            shapes += box(49,35,12,21,18,18,"#dce9e4","#819f9b")
        else:
            shapes += box(15,11,12,40,18,9,"#dce9e4","#819f9b")
            shapes += stack(58,40,12,10,5,"#e6b978","#a77043")
            shapes += stack(58,40,17,7,15,"#f6dfb0","#a77043")
            shapes += box(10,38,12,20,19,14,"#dce9e4","#819f9b")
        shapes += [line(*px(-9,-6,3),*px(17,-6,3),"#dedeb9"),
                   line(*px(-9,-6,3),*px(-9,16,3),"#dedeb9"),
                   line(*px(-9,-6,3),*px(-9,-6,31),"#dedeb9")]
        save(directory, name, "Isometric fixture illustration", shapes, height=932)


def timed_plans(directory):
    """Matching top view and cut through the first axis of each timed fixture."""
    import json
    for name, spec in json.loads(Path(__file__).with_name("stations.json").read_text()).items():
        x, y, thickness = spec["base"]
        scale = 192/y
        elements = [label(26, 19, "TOP   +Y up   +X right", 17, weight="bold"),
                    rectangle(26, 32, x*scale, 192, "#f1f4f4"),
                    label(26, 245, "Origin at lower left", 17)]
        for row in spec["stations"]:
            cx, cy = 26 + scale*row["axis"][0], 224 - scale*row["axis"][1]
            w, h = [scale*v for v in row["pad"][:2]]
            r = scale*row["head"][0]/2
            elements.append(rectangle(cx-w/2, cy-h/2, w, h))
            if row["seat"]:
                elements.append(circle(cx, cy, r+scale))
            elements.append(circle(cx, cy, r, SAND))
            if name == "Bridge":
                elements.append(circle(cx, cy, 2*scale))
            edge = cx - w/2
            elements.append(label((edge + cx - r - (scale if row["seat"] else 0))/2, cy+6, row["letter"], 17, "middle", INK, "bold"))
        row = spec["stations"][0]
        head, cap = row["head"]
        width, _, height = row["pad"]
        r, step = row["stem"]/2, row["seat"]
        depth = row["insert"]
        letter = row["letter"]
        elements.extend([line(381, 10, 381, 242, MUTED),label(405,19,"SECTION   "+letter+"   +Z up",17,weight="bold")])
        k = 146/(height+thickness+cap-step)
        center = 519
        z = 204
        level = z - thickness*k
        top = level - height*k
        seat = top + step*k
        left, right = center-width*k/2, center+width*k/2
        for sign in [-1,1]:
            edge = center+sign*width*k/2
            wall = center+sign*r*k
            recess = center+sign*(head/2+1)*k
            elements.append(poly([(edge,level),(edge,top),(recess,top),(recess,seat),(wall,seat),(wall,level)]))
            elements.append(rectangle(min(center+sign*117,wall),level,117-r*k,thickness*k,"#f1f4f4"))
        elements.extend([rectangle(center-r*k,seat,2*r*k,level+depth*k-seat,SAND),
                         rectangle(center-head*k/2,seat-cap*k,head*k,cap*k,SAND)])
        if name == "Bridge":
            elements.append(rectangle(center-2*k,seat-cap*k,4*k,3*k,"white"))
        elements.extend([line(center,34,center,215,MUTED,True),
                         line(center+head*k/2,seat,658,seat,MUTED),
                         label(664,seat+5,"Seat",17),
                         line(center+2,level+depth*k,658,level+depth*k,MUTED,True),
                         label(664,level+depth*k+5,"Tip",17),
                         label(405,245,"Pin extends into base",17)])
        save(directory, name.lower()+"-stations", name+" Fixture station locations and section", elements, 720, 252)


def generate(directory):
    directory.mkdir(parents=True, exist_ok=True)
    plate(directory,"locator-plate","Locator Plate top and front views",(42,30,6),
          holes=[(8,12,8,14),(34,22,8,0)], note=["2 × Ø8 through", "Ø14 × 2 deep", "at (8, 12) only"])
    plate(directory,"stop-block","Stop Block top and front views",(20,14,18),
          holes=[(12,7,8,0)],notch=True,note=["Ø8 through","Step 6 mm along X","and 6 mm down"])
    plate(directory,"guide-rail","Guide Rail top and front views",(68,18,12),
          holes=[(8,9,6,0)],pocket=(14,5,40,8,5),blind_depth=8,note=["40 × 8 pocket","Pocket depth 5","Ø6 depth 8"])
    plate(directory,"key","Key top and front views",(32,8,7),wedge=True,holes=[(8,4,4,0)],
          note=["Left height 7 mm","Right height 3 mm","Vertical Ø4 through"])
    plate(directory,"weight-block","Weight Block top and front views",(28,22,20),
          holes=[(14,18.5,6,0)],pocket=(5,5,16,10,9),note=["16 × 10 pocket","Pocket depth 9","Ø6 through"])
    axial(directory, "shoulder-pin", "Shoulder Pin elevation and diameters", [(8,10),(12,4)])
    axial(directory, "flanged-bushing", "Bushing elevation, diameters and through bore", [(20,5),(14,13)], 8)
    axial(directory, "cross-pin", "Cross Pin elevation and diameters", [(8,20),(12,4)])
    layout(directory,"locator-plan","Locator Fixture assembled plan",84,60,[(18,24),(44,34),(66,40)],
           [(10,12,42,30,"A"),(54,33,20,14,"C")],[(18,24,12,"B")],
           [("A","Locator Plate"),("B","Shoulder Pin"),("C","Stop Block")])
    layout(directory,"gauge-plan","Gauge Fixture assembled plan",112,72,[(56,58)],
           [(15,12,68,18,"A"),(33,17,32,8,"C"),(10,43,28,22,"D")],[(82,49,20,"B/E")],
           [("A","Guide Rail"),("B","Flanged Bushing"),("C","Key"),("D","Weight Block"),("E","Cross Pin")])
    timed_plans(directory)
    teaching(directory)
    covers(directory)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    generate(parser.parse_args().output)
