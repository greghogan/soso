"""Draw a grayscale-safe track from NOAA/NHC best-track coordinates on Census boundaries."""
import csv
from html import escape
from pathlib import Path
import sys
import zipfile
import xml.etree.ElementTree as ET

archive, raw, out = map(Path, sys.argv[1:4])
with zipfile.ZipFile(archive) as z:
    source = ET.fromstring(z.read("cb_2024_us_state_20m.kml"))
ns = {"g": "http://www.opengis.net/kml/2.2"}
with raw.open() as handle:
    rows = [{**d, "lat": float(d["lat"]), "lon": float(d["lon"]), "wind": int(d["wind"])}
            for d in csv.DictReader(handle)]
assert len(rows) == 19 and rows[14]["utc"] == "27 0000"

def project(lon,lat):
    return 52+(lon+91)*31, 351-(lat-17)*14.5

def blank():
    return '<svg xmlns="http://www.w3.org/2000/svg" width="745" height="425" viewBox="0 0 745 425">'
pieces=[blank(), '<rect width="745" height="425" fill="white"/>',
        '<defs><clipPath id="map"><rect x="52" y="36" width="484" height="330"/></clipPath></defs>',
        '<rect x="52" y="36" width="484" height="330" fill="#f3f7fa"/>','<g clip-path="url(#map)">']
for mark in source.findall(".//g:Placemark", ns):
    name=mark.findtext("g:name",namespaces=ns).removeprefix("<at><openparen>").removesuffix("<closeparen>")
    if name not in {"Louisiana","Mississippi","Alabama","Georgia","Florida","South Carolina",
                    "North Carolina","Tennessee","Kentucky","Arkansas","Virginia","West Virginia"}:
        continue
    for poly in mark.findall(".//g:Polygon", ns):
        paths=[]
        for coords in poly.findall(".//g:coordinates", ns):
            pts=[project(*map(float,v.split(",")[:2])) for v in coords.text.split()]
            paths.append("M"+"L".join(f"{x:.1f},{y:.1f}" for x,y in pts)+"Z")
        pieces.append(f'<path d="{"".join(paths)}" fill-rule="evenodd" fill="#e4e9df" stroke="#48565b" stroke-width="0.8"/>')
for lat in (20,25,30,35):
    x,y=project(-91,lat)
    pieces.append(f'<path d="M{x},{y}H536" fill="none" stroke="#9fa9ae" stroke-dasharray="3 4"/>')
for lon in (-90,-85,-80,-76):
    x,y=project(lon,17)
    pieces.append(f'<path d="M{x},{y}V36" fill="none" stroke="#9fa9ae" stroke-dasharray="3 4"/>')
styles={"D":("#666666","1 4"),"TS":("#026083","8 5"),"HU":("#604d90",None),
        "MH":("#832238",None),"LOW":("#444444","10 3 2 3")}
names={"D":"Disturbance","TS":"Tropical storm","HU":"Hurricane","MH":"Major hurricane","LOW":"Post-tropical low"}
def segment(x1,y1,x2,y2,category):
    c,dash=styles[category]
    width=5 if category=="MH" else 2.9
    pattern="" if dash is None else f' stroke-dasharray="{dash}"'
    return f'<path d="M{x1:.1f},{y1:.1f}L{x2:.1f},{y2:.1f}" fill="none" stroke="{c}" stroke-width="{width}"{pattern}/>'
for a,b in zip(rows,rows[1:]):
    x1,y1=project(a["lon"],a["lat"]);x2,y2=project(b["lon"],b["lat"])
    midx,midy=(x1+x2)/2,(y1+y2)/2
    pieces.extend([segment(x1,y1,midx,midy,a["category"]),segment(midx,midy,x2,y2,b["category"])])
def label(x,y,s,px=14,anchor="start"):
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-family="Arial, sans-serif" font-size="{px}" fill="#172c3b">{escape(s)}</text>'
for row in rows:
    if row["label"]:
        x,y=project(row["lon"],row["lat"])
        offsets={"23 Sep":(12,6),"24 Sep":(12,3),"25 Sep":(-13,-1), "26 Sep":(-13,2),
                 "Landfall 27 Sep 0310 UTC":(-12,5), "27 Sep 1200 UTC":(12,3),"27 Sep 1800 UTC":(-12,-9)}
        dx,dy=offsets[row["label"]]
        pieces.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.4" fill="#ffffff" stroke="#18232b" stroke-width="1.4"/>')
        pieces.append(label(x+dx,y+dy,row["label"],14,"start" if dx>0 else "end"))
pieces.extend(['</g>','<rect x="52" y="36" width="484" height="330" fill="none" stroke="#5c6b75"/>'])
for lat in (20,25,30,35):
    x,y=project(-91,lat)
    pieces.append(label(x-7,y+4,f"{lat}°N",13,"end"))
for lon in (-90,-85,-80,-76):
    x,y=project(lon,17)
    pieces.append(label(x,382,f"{-lon}°W",13,"middle"))
pieces.extend([label(136,242,"GULF",16), label(365,221,"Florida"), label(309,159,"Georgia"), label(559,58,"Track intensity",16)])
for i,k in enumerate(("D","TS","HU","MH","LOW")):
    y=83+i*32
    pieces.extend([segment(560,y,594,y,k),label(602,y+4,names[k],13)])
pieces.extend([label(559,260,"Points shown in UTC.",13),label(559,279,"Line connects fixes;",13),
               label(559,297,"stage changes between",13),label(559,315,"fixes are schematic.",13),
               label(52,408,"Position and intensity data: NOAA/NHC Hurricane Helene Tropical Cyclone Report, Table 1.",13),"</svg>"])
out.write_text("\n".join(pieces)+"\n")
