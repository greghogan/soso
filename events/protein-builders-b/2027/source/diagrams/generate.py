"""Draw original Protein Builders teaching diagrams from the practice cases and PDB 1LYZ."""

import argparse
from collections import Counter
from html import escape
import json
from math import cos, sin, pi, dist
from pathlib import Path

EVENT = Path(__file__).resolve().parents[2]
INK, TEAL, WATER, GOLD, PALE = "#163648", "#18716d", "#dcefeb", "#975424", "#f2e2c9"
BLUE, RED, SLATE = "#225d78", "#943b4c", "#536a71"


def label(x, y, value, size=19, anchor="start", color=INK, bold=False):
    return (f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" fill="{color}" '
            f'font-size="{size}" font-family="DejaVu Sans, sans-serif" font-weight="{700 if bold else 400}">'
            f'{escape(str(value))}</text>')


def line(first, second, color=INK, width=2, dash=False):
    pattern = ' stroke-dasharray="7 5"' if dash else ""
    return (f'<path d="M{first[0]:.2f} {first[1]:.2f}L{second[0]:.2f} {second[1]:.2f}" '
            f'fill="none" stroke="{color}" stroke-linecap="round" stroke-width="{width}"{pattern}/>')


def rect(x, y, width, height, fill, stroke=INK, radius=0):
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'


def dot(x, y, r, fill, stroke=INK):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'


def chain(points, color=INK, width=4):
    coords = ' '.join(f'{x:.2f},{y:.2f}' for x, y in points)
    return f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>'


def poly(points, fill, color):
    coords = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    return f'<polygon points="{coords}" fill="{fill}" stroke="{color}" stroke-width="2"/>'


def sheet_arrow(x, y, reversed_direction=False):
    values = [(0,11),(132,11),(132,2),(169,24),(132,46),(132,37),(0,37)]
    values = [(x+(169-dx if reversed_direction else dx), y+dy) for dx,dy in values]
    return poly(values,WATER,TEAL)


def save(output, name, title, items, height=274):
    artwork = "\n".join(items)
    (output / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{height}" viewBox="0 0 720 {height}" role="img">'
        f'<title>{escape(title)}</title>\n{artwork}\n</svg>\n')


def teach(output):
    linear = [(75+101*index,84) for index in range(5)]
    bent = [(78,213),(180,178),(285,178),(374,213),(489,212)]
    shapes = [label(19,26,"PRIMARY ORDER",bold=True), chain(linear), label(19,155,"THE SAME CHAIN BENT",bold=True), chain(bent)]
    for sites in (linear,bent):
        for index,(x,y) in enumerate(sites,1):
            shapes += [dot(x,y,14,WATER),label(x,y+5,index,15,"middle",bold=True)]
        shapes.extend([label(sites[0][0]-25,sites[0][1]+6,"N",16,"end"),label(sites[-1][0]+25,sites[-1][1]+6,"C",16)])
    shapes.extend([label(564,84,"Sequence",18,bold=True),label(564,113,"1 → 2 → 3 → 4 → 5",16),
                   label(564,200,"Order retained.",17),label(564,227,"Positions move.",17)])
    save(output,"levels","Sequential positions stay in order as one chain bends",shapes)

    helix = [(36+i*4.7,117+32*sin(i*pi/13)) for i in range(55)]
    shapes = [label(20,24,"ALPHA HELIX",bold=True),label(368,24,"ANTIPARALLEL BETA SHEET",bold=True),
              chain(helix,TEAL,5),line((357,30),(357,243),"#9eb4b4"),
              sheet_arrow(409,54),sheet_arrow(409,142,True)]
    for x in (439,474,509,544):
        shapes.append(line((x,96),(x,155),GOLD,2,True))
    shapes.extend([label(34,184,"Backbone repeats i → i + 4.",17),label(34,216,"Side chains project outward.",17),
                   label(401,215,"Opposite N-to-C directions",17),label(401,242,"Dashed lines · backbone H bonds",16)])
    save(output,"helix-sheet","Typical helix and antiparallel sheet diagrams",shapes)

    shapes = [label(25,27,"SOLUBLE GLOBULAR FOLD",bold=True),label(371,27,"WET FACE AND PACKING FACE",bold=True)]
    shapes += [rect(33,54,270,136,WATER,TEAL,30),rect(101,83,138,74,PALE,GOLD,27),label(170,126,"Nonpolar core",18,"middle",GOLD,True)]
    for x,y in [(48,94),(286,108),(123,66),(245,172)]:
        shapes.append(dot(x,y,7,"white",TEAL))
    shapes += [label(168,220,"Polar groups can face water.",17,"middle"),rect(371,51,315,64,WATER,TEAL,9),
               rect(371,119,315,72,PALE,GOLD,9),chain([(388,117),(458,108),(520,127),(598,110),(663,119)],INK,4),
               label(525,85,"Water-facing",18,"middle",TEAL,True),label(525,173,"Nonpolar packing side",18,"middle",GOLD,True),
               label(530,220,"The given interface sets the goal.",17,"middle")]
    save(output,"context","Compare bulk aqueous and surface-segment contexts",shapes,height=253)

    shapes = [label(23,26,"MEASURE ON A STRAIGHT PRACTICE TIE",bold=True),
              line((58,106),(658,106),INK,5),label(58,80,"N end",16,"middle"),label(658,80,"C end",16,"middle"),
              line((58,182),(658,182),TEAL,2)]
    for index in range(0,101,5):
        x=58+6*index
        if index%10==0:
            shapes.extend([line((x,166),(x,183),TEAL,2),label(x,208,index,15,"middle")])
        else:
            shapes.append(line((x,173),(x,183),TEAL,1.4))
    for index in range(15):
        x=58+6*(15+5*index)
        shapes.extend([dot(x,106,10,PALE,GOLD),label(x,111,index+1,12,"middle",bold=True)])
    shapes.extend([label(148,143,"15",16,"middle",GOLD,True),label(568,143,"85",16,"middle",GOLD,True),
                   label(355,239,"Distance along tie (cm)",17,"middle")])
    save(output,"spacing","Fifteen clips five centimeters apart between 15 and 85 centimeters",shapes,height=260)


def scenarios(output, data):
    first, second = data["cases"]
    assert len(first["sites"]) == len(first["sequence"]) == 15
    assert all(dist(a,b)==1 for a,b in zip(first["sites"],first["sites"][1:]))
    assert len({tuple(item) for item in first["sites"]}) == 15
    assert dist(first["sites"][2], first["sites"][11]) == dist(first["sites"][4], first["sites"][7]) == 1
    projected = [(120+x*123+y*26+z*70, 233-y*58-z*73+x*8) for x,y,z in first["sites"]]
    shapes = [label(18,26,"TWO-LAYER PRACTICE ROUTE",bold=True),
              label(530,54,"UPPER · 9–15",18,color=TEAL,bold=True),
              label(530,83,"LOWER · 1–8",18,bold=True),
              line(projected[2],projected[11],GOLD,4,True),line(projected[4],projected[7],RED,4,True),
              chain(projected[:8],INK,5),line(projected[7],projected[8],SLATE,5),chain(projected[8:],TEAL,5)]
    for index,(x,y) in enumerate(projected,1):
        fill = WATER if index>8 else "#e8eef1"
        if index in (3,12):
            fill=PALE
        if index in (5,8):
            fill="#f3e2e9"
        shapes.extend([dot(x,y,15,fill),label(x,y+5,index,14,"middle",bold=True)])
    shapes.extend([label(73,235,"N",20,bold=True),label(projected[-1][0]-21,projected[-1][1]-13,"C",20,"end",bold=True),
                   line((526,123),(560,123),GOLD,3,True),label(573,129,"Cys3–Cys12",17,color=GOLD),
                   line((526,164),(560,164),RED,3,True),label(573,170,"Asp5–Lys8",17,color=RED),
                   label(526,216,"Point several nonpolar",16),label(526,241,"clip tips inward.",16)])
    save(output,"aqueous-fold","Three-dimensional route across two layers of clips",shapes,height=282)

    assert len(second["sequence"]) == 12
    points=[(68,105),(141,106),(216,114),(291,119),(352,109),(418,103),
            (474,118),(510,154),(475,194),(398,209),(320,213),(241,210)]
    shapes = [label(20,25,"SURFACE SEGMENT · OBLIQUE VIEW",bold=True),
              rect(33,47,608,53,WATER,TEAL,12),rect(49,231,572,45,PALE,GOLD,12),
              label(624,80,"Water-facing region",18,"end",TEAL,True),
              label(75,260,"Packing toward the neighboring protein interior",17,color=GOLD,bold=True),
              chain(points,INK,4),line(points[6],points[9],RED,3,True),
              label(541,189,"Asp7–Arg10",17,color=RED,bold=True)]
    for index,(x,y) in enumerate(points,1):
        if index in (1,3,6,12):
            shapes.append(line((x,y),(x-5,y-29),TEAL,3))
        elif index in (2,4,11):
            shapes.append(line((x,y),(x-5,y+28),GOLD,3))
        shapes.extend([dot(x,y,14,WATER if index in (1,3,6,12) else PALE), label(x,y+5,index,14,"middle",bold=True)])
    shapes.extend([label(39,133,"N",18,bold=True),label(207,205,"C",18,bold=True)])
    save(output,"surface-fold","Open practice route with wet side and a packing side",shapes,height=296)


def coordinates():
    atoms={}
    for row in (EVENT/"assets/data/1LYZ.pdb").read_text().splitlines():
        if row.startswith("ATOM  ") and row[21]=="A" and row[16] in (" ","A"):
            atoms[(int(row[22:26]),row[12:16].strip())]=[float(row[i:i+8]) for i in (30,38,46)]
    return atoms


def lysozyme(output, atoms):
    ca=[atoms[index,"CA"] for index in range(1,130)]
    center=[sum(p[i] for p in ca)/len(ca) for i in range(3)]

    def projection(coords, origin, scale):
        x,y,z = (a-b for a,b in zip(coords,center))
        return (origin[0]+scale*(.793*x-.609*y),
                origin[1]-scale*(.433*x+.564*y+.704*z))

    points=[projection(p,(260,158),5.65) for p in ca]
    shapes=[label(22,25,"CHAIN A · 1LYZ",bold=True), chain(points,"#8ba3a5",2.4)]
    for a,b in ((6,127),(64,80),(76,94)):
        left,right=(projection(atoms[n,"SG"],(260,158),5.65) for n in (a,b))
        shapes.append(line(left,right,GOLD,4.4))
    pointer_positions={6:(41,47),127:(45,71),64:(369,32),80:(412,69),76:(453,127),94:(449,187)}
    for residue,(x,y) in pointer_positions.items():
        point=points[residue-1]
        shapes.extend([line((x+10,y-5),point,SLATE,1.3),dot(*point,4.4,PALE,GOLD),label(x,y,residue,15,bold=True)])
    shapes.extend([label(507,74,"129 residues",18,bold=True),
                   label(507,105,"Cα backbone trace",16),
                   label(507,135,"Selected S–S bonds",16,color=GOLD),
                   line((512,146),(544,146),GOLD,3.6),
                   label(507,186,"Near in a projection",15),
                   label(507,209,"can mean far in depth.",15),
                   label(507,252,"See the measured spans.",15,color=TEAL)])
    save(output,"lysozyme","Projected lysozyme alpha-carbon trace and selected deposited sulfur bonds",shapes,height=291)

    dark="#0f2d3c"
    shapes=[rect(0,0,720,932,dark,dark)]
    for grid_y in range(225,758,38):
        shapes.append(line((60,grid_y),(659,grid_y),"#274c5a",1))
    for grid_x in range(60,660,38):
        shapes.append(line((grid_x,218),(grid_x,746),"#274c5a",1))
    points=[projection(p,(352,466),12.7) for p in ca]
    for index in range(len(points)-1):
        first,second=points[index:index+2]
        col = "#8acabc" if index in range(5,115) else "#eace9d"
        shapes.append(line(first,second,col,4))
    for index in [6,30,64,76,80,94,115,127]:
        shapes.append(dot(*points[index-1],6,"#f2d6aa",dark))
    save(output,"study-cover","Coordinate-derived lysozyme backbone cover",shapes,height=932)


def build_cover(output,case):
    dark="#152e47"
    shapes=[rect(0,0,720,932,dark,dark)]
    points=[(162+146*x+21*y+42*z,562-74*y-99*z+14*x) for x,y,z in case["sites"]]
    for y in range(203,739,38):
        shapes.append(line((45,y),(675,y),"#30536a",1))
    for x in range(45,676,42):
        shapes.append(line((x,198),(x,740),"#30536a",1))
    shapes.extend([chain(points[:8],"#7aa9c3",10),line(points[7],points[8],"#b2c0cc",10),chain(points[8:],"#9bd0bf",10)])
    for index,(x,y) in enumerate(points,1):
        shapes.append(dot(x,y,10 if index in (1,15) else 7,"#f2d6a7" if index in (1,3,12,15) else "#d6eae9",dark))
    save(output,"build-cover","Two-layer physical model over a grid",shapes,height=932)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    output=parser.parse_args().output
    output.mkdir(parents=True,exist_ok=True)
    data=json.loads((EVENT/"source/practice-cases.json").read_text())
    teach(output)
    scenarios(output,data)
    lysozyme(output,coordinates())
    build_cover(output,data["cases"][0])
