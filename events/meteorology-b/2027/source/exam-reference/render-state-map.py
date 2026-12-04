"""Render a full-name map from the pinned Census cartographic boundary file."""
from html import escape
from pathlib import Path
import math
import sys
import xml.etree.ElementTree as ET
import zipfile

src, out = map(Path, sys.argv[1:3])
with zipfile.ZipFile(src) as z:
    dataset = ET.fromstring(z.read("cb_2024_us_state_20m.kml"))
ns = {"kml": "http://www.opengis.net/kml/2.2"}
states = {}
for mark in dataset.findall(".//kml:Placemark", ns):
    name = mark.findtext("kml:name", namespaces=ns)
    name = name.removeprefix("<at><openparen>").removesuffix("<closeparen>")
    polygons = []
    for polygon in mark.findall(".//kml:Polygon", ns):
        paths = []
        for coords in polygon.findall(".//kml:coordinates", ns):
            paths.append([tuple(map(float, v.split(",")[:2])) for v in coords.text.split()])
        polygons.append(paths)
    states[name] = polygons

centers = {
    "Washington":(-120.5,47.5), "Oregon":(-120.2,43.9), "California":(-119.6,37.1),
    "Nevada":(-117,39.3), "Idaho":(-114.8,44.4), "Montana":(-109.9,47),
    "Wyoming":(-107.6,43), "Utah":(-111.6,39.5), "Colorado":(-105.6,39),
    "Arizona":(-111.9,34.4), "New Mexico":(-106.1,34.4), "North Dakota":(-100.3,47.5),
    "South Dakota":(-100.2,44.5), "Nebraska":(-99.6,41.6), "Kansas":(-98.6,38.45),
    "Oklahoma":(-97.6,35.7), "Texas":(-99.1,31.1), "Minnesota":(-94.2,46.6),
    "Iowa":(-93.4,42.1), "Missouri":(-92.5,38.5), "Arkansas":(-92.4,34.8),
    "Louisiana":(-92.5,30.95), "Wisconsin":(-90.15,43.85), "Illinois":(-89.6,40.1),
    "Michigan":(-84.55,44.55), "Indiana":(-86.1,39.6), "Ohio":(-82.8,40.35),
    "Kentucky":(-85.35,37.15), "Tennessee":(-85.8,35.7), "Mississippi":(-89.85,32.85),
    "Alabama":(-86.7,31.77), "Georgia":(-83.45,32.6), "Florida":(-81.5,28.1),
    "South Carolina":(-80.9,33.6), "North Carolina":(-79.4,35.15), "Virginia":(-79,37.2),
    "West Virginia":(-80.8,38.55), "Pennsylvania":(-77.85,41.05), "New York":(-75.6,43.05),
    "Maine":(-69.3,45.4), "Vermont":(-72.6,44.1), "New Hampshire":(-71.55,43.75),
    "Massachusetts":(-71.85,42.3), "Rhode Island":(-71.45,41.65), "Connecticut":(-72.7,41.55),
    "New Jersey":(-74.6,40.05), "Delaware":(-75.5,39.0), "Maryland":(-76.7,39.12),
    "Alaska":(-150,64), "Hawaii":(-156.5,20.7),
}
assert len(centers) == 50 and set(centers) <= states.keys()
W,H=960,580
lines = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>']
def albers(lon,lat):
    theta=math.radians(lon+96)
    lat=math.radians(lat)
    n=(math.sin(math.radians(29.5))+math.sin(math.radians(45.5)))/2
    c=math.cos(math.radians(29.5))**2+2*n*math.sin(math.radians(29.5))
    r=(c-2*n*math.sin(lat))**0.5/n
    r0=(c-2*n*math.sin(math.radians(37.5)))**0.5/n
    return 410+920*r*math.sin(n*theta), 260+920*(r*math.cos(n*theta)-r0)
def alaska(lon,lat):
    return 28+3.3*((lon if lon<0 else lon-360)+190), 549-5.2*(lat-51)
def hawaii(lon,lat): return 284+17.5*(lon+161), 546-18*(lat-18.5)
for x,y,w,h in [(15,430,220,131),(263,450,154,111)]:
    lines.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#f9fafb" stroke="#536672" rx="5"/>')
for name in centers:
    proj = alaska if name=="Alaska" else hawaii if name=="Hawaii" else albers
    d=[]
    for paths in states[name]:
        for path in paths:
            coords=[proj(*p) for p in path]
            if len(coords)<3: continue
            d.append('M'+'L'.join(f'{x:.1f},{y:.1f}' for x,y in coords)+'Z')
    lines.append(f'<path d="{"".join(d)}" fill="#eef4f5" stroke="#536672" stroke-width="1.2" fill-rule="evenodd"/>')
callout = {"Vermont":66,"New Hampshire":87,"Massachusetts":111,"Rhode Island":137,"Connecticut":161,
           "New Jersey":193,"Delaware":216,"Maryland":237}
for name,(lon,lat) in centers.items():
    if name in callout:
        x,y=albers(lon,lat)
        dy=callout[name]
        lines.append(f'<path d="M{x:.1f},{y:.1f} L807,{dy} H820" fill="none" stroke="#536672" stroke-width="0.8"/>')
        lines.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="#173b52"/>')
        tx,ty,anchor=827,dy+4,"start"
    elif name=="Alaska": tx,ty,anchor=35,450,"start"
    elif name=="Hawaii": tx,ty,anchor=279,470,"start"
    else:
        tx,ty=albers(lon,lat)
        anchor="middle"
    lines.append(f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anchor}" font-family="Arial, sans-serif" font-size="12.7" font-weight="600" fill="#163448">{escape(name)}</text>')
lines.append('<text x="485" y="539" font-family="Arial, sans-serif" font-size="13" fill="#163448">Alaska and Hawaii insets use different scales.</text>')
out.write_text("\n".join([*lines, "</svg>"])+"\n")
