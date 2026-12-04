"""Regenerate print/web figures from selected observations using Python's standard library."""
from collections import defaultdict
import csv
from datetime import datetime, timedelta
from html import escape
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parent / 'figures'
RUNTIME = HERE.parent / 'interactives' / 'runtime'
INK = '#152b34'
PAPER = '#fbfaf6'
GRID = '#d2d9da'
BLUE = '#176d90'
ORANGE = '#904723'


class SVG:
    def __init__(self, width, height, title, description):
        self.width, self.height = width, height
        self.items = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title description">',
                      f'<title id="title">{escape(title)}</title>',
                      f'<desc id="description">{escape(description)}</desc>',
                      f'<rect width="{width}" height="{height}" rx="6" fill="{PAPER}"/>']

    def add(self, element):
        self.items.append(element)

    def text(self, x, y, value, *, size=15, anchor='start', weight=400, extra=''):
        self.add(f'<text x="{x:.2f}" y="{y:.2f}" fill="{INK}" font-family="DejaVu Sans, sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" {extra}>{escape(str(value))}</text>')

    def line(self, points, *, stroke=INK, width=1.2, dash='', fill='none'):
        coords = ' '.join(f'{x:.2f},{y:.2f}' for x, y in points)
        style = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<polyline points="{coords}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"{style}/>')

    def dot(self, x, y, radius, *, fill=INK, stroke='none'):
        self.add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{radius}" fill="{fill}" stroke="{stroke}"/>')

    def save(self, name):
        (FIGURES / name).write_text('\n'.join([*self.items, '</svg>', '']))


def terrain(debug=False):
    data = json.loads((HERE / 'meadow-mountain.json').read_text())
    west, south, east, north = data['bounds_m']
    left, top, scale = 21, 24, 0.176
    width, height = (east-west)*scale, (north-south)*scale
    right, bottom = left+width, top+height

    def pt(easting, northing):
        return left + (easting-west)*scale, top + (north-northing)*scale

    fig = SVG(676, 580, 'Meadow Mountain topography and streams',
              'Projected contour and stream map showing valleys on either side of a ridge in Garrett County, Maryland.')
    fig.add(f'<defs><clipPath id="frame"><rect x="{left}" y="{top}" width="{width}" height="{height}"/></clipPath></defs>')
    fig.add('<g clip-path="url(#frame)">')
    fig.add(f'<rect x="{left}" y="{top}" width="{width}" height="{height}" fill="#fcfaf3"/>')
    for elevation, path in sorted(data['contours'], key=lambda c: c[0] % 100 == 0):
        index = elevation % 100 == 0
        fig.line([pt(*p) for p in path], stroke='#736455' if index else '#aba08d', width=1.25 if index else 0.76)
    for intermittent, name, paths in data['streams']:
        for path in paths:
            fig.line([pt(*p) for p in path], stroke=BLUE, width=2.1, dash='5 5' if intermittent else '')
    if debug:
        for x in range(131500, 134850, 250):
            px, _ = pt(x, north)
            fig.line([(px, top), (px, bottom)], stroke='#a5b5c3', width=0.65)
            fig.text(px, top+15, x, size=10, anchor='middle')
        for y in range(4384500, 4386850, 250):
            _, py = pt(west, y)
            fig.line([(left, py), (right, py)], stroke='#a5b5c3', width=0.65)
            fig.text(left+2, py-2, y, size=10)
        for elevation, path in data['contours']:
            if elevation % 100:
                continue
            for i in range(7, len(path), 28):
                x, y = pt(*path[i])
                fig.text(x, y, elevation, size=11, extra='paint-order="stroke" stroke="#fcfaf3" stroke-width="3"')
    else:
        for elevation, x0, y0 in MAP_LABELS:
            x, y = pt(x0, y0)
            fig.text(x, y+4, elevation, size=14, anchor='middle', extra='paint-order="stroke" stroke="#fcfaf3" stroke-width="4"')
        fig.line([pt(x,y) for _,x,y in MAP_MARKS], stroke='#63254a', width=1.8, dash='2 4')
        for name, easting, northing in MAP_MARKS:
            x, y = pt(easting, northing)
            fig.dot(x, y, 4.7, fill='#63254a', stroke=PAPER)
            fig.text(x+7, y-7, name, size=17, weight=700, extra='paint-order="stroke" stroke="#fcfaf3" stroke-width="4"')
        fig.text(*pt(133820, 4384280), 'Meadow Mountain Run', size=13, extra='paint-order="stroke" stroke="#fcfaf3" stroke-width="4"')
    fig.add('</g>')
    fig.add(f'<rect x="{left}" y="{top}" width="{width}" height="{height}" fill="none" stroke="{INK}" stroke-width="1.2"/>')
    nx, ny = 617, 74
    fig.line([(nx, ny+25), (nx, ny-15)], width=2)
    fig.line([(nx-6, ny-5), (nx, ny-15), (nx+6, ny-5)], width=2)
    fig.text(nx, ny-20, 'N', anchor='middle', weight=700, extra='paint-order="stroke" stroke="#fcfaf3" stroke-width="4"')
    fig.text(nx, ny+43, 'Grid', size=12, anchor='middle', extra='paint-order="stroke" stroke="#fcfaf3" stroke-width="4"')
    x1, y1, span = 25, 528, 500*scale
    fig.line([(x1, y1), (x1+span, y1)], width=2)
    for x in (x1, x1+span):
        fig.line([(x, y1-5), (x, y1+5)], width=1.5)
    fig.text(x1, y1+22, '0', size=13, anchor='middle')
    fig.text(x1+span, y1+22, '500 m', size=13, anchor='middle')
    fig.text(162, 533, '20 ft contour interval', weight=650)
    fig.text(162, 556, 'Garrett County, Maryland', size=14)
    fig.line([(425, 526), (469, 526)], stroke=BLUE, width=2)
    fig.text(480, 531, 'Perennial stream', size=14)
    fig.line([(425, 551), (469, 551)], stroke=BLUE, width=2, dash='5 5')
    fig.text(480, 556, 'Intermittent stream', size=14)
    fig.save('meadow-mountain.svg')


MAP_LABELS = [
    (2600, 131565, 4386610),
    (2700, 132275, 4386240),
    (2900, 134310, 4386495),
    (2700, 133165, 4385745),
    (2800, 133825, 4385310),
    (2800, 131470, 4384340),
    (2900, 133570, 4384890),
    (2600, 133860, 4384425),
    (2900, 134770, 4385090),
]
MAP_MARKS = [
    ('A', 133120, 4384510),
    ('B', 133930, 4384840),
]


def discharge():
    with (HERE / 'peachtree-discharge.csv').open(newline='') as source:
        rows = [(datetime.fromisoformat(row['local_time']), float(row['discharge_cfs']))
                for row in csv.DictReader(source)]
    start, stop = rows[0][0], rows[-1][0]
    fig = SVG(676, 306, 'Peachtree Creek discharge, September 26–29, 2024',
              'Two rises appear on September 26. The highest recorded reading is early September 27. Points are less frequent on part of September 27.')
    x0, x1, y0, y1 = 83, 653, 30, 236
    duration = (stop-start).total_seconds()

    def span(time):
        return x0 + (time-start).total_seconds()/duration*(x1-x0)

    def height(flow):
        return y1 - flow/22000*(y1-y0)

    for flow in range(0, 20001, 5000):
        y = height(flow)
        fig.line([(x0, y), (x1, y)], stroke=GRID)
        fig.text(x0-9, y+4, f'{flow:,}', size=13, anchor='end')
    for date in range(4):
        day = start + timedelta(days=date)
        x = span(day)
        fig.line([(x, y0), (x, y1)], stroke=GRID)
        fig.text(x, y1+23, f'Sep {day.day}', size=14, anchor='middle')
    fig.line([(x0, y0), (x0, y1), (x1, y1)], width=1.3)
    fig.text(19, 139, 'Discharge (ft³/s)', anchor='middle', size=14, weight=650, extra='transform="rotate(-90 19 139)"')
    fig.text((x0+x1)/2, 288, 'Local time (EDT)', anchor='middle', size=15, weight=650)
    segment = [rows[0]]
    for row in rows[1:]:
        if (row[0]-segment[-1][0]).total_seconds() > 15*60:
            fig.line([(span(t), height(q)) for t, q in segment], stroke=BLUE, width=1.9)
            segment = []
        segment.append(row)
    fig.line([(span(t), height(q)) for t, q in segment], stroke=BLUE, width=1.9)
    for time, flow in rows:
        fig.dot(span(time), height(flow), 1.5, fill=BLUE)
    time, flow = max(rows, key=lambda row: row[1])
    x, y = span(time), height(flow)
    fig.dot(x, y, 4.2, fill=ORANGE, stroke=PAPER)
    fig.line([(x+4, y), (x+23, y-11), (x+46, y-11)], stroke=ORANGE)
    fig.text(x+50, y-7, '20,000 ft³/s at 05:45 on Sep 27', weight=700)
    fig.save('peachtree-hydrograph.svg')


def profiles():
    with (HERE / 'deep-creek-profiles.csv').open(newline='') as source:
        groups = defaultdict(list)
        for row in csv.DictReader(source):
            groups[row['station'], row['date']].append([float(row[key]) for key in ('depth_m', 'temperature_c', 'dissolved_oxygen_mg_l')])
    series = {station: {day: sorted(groups[station, day]) for day in ('2018-08-07', '2018-10-25')}
              for station in ('DPR0021', 'DPR0056')}
    (RUNTIME / 'profiles-data.js').write_text('const profileObservations = ' + json.dumps(series, separators=(',', ':')) + ';\n')

    comparison = SVG(676, 508, 'Deep Creek Lake profiles at the dam and bridge',
                     'Both rows use equal scales. Temperature is on the left and oxygen on the right. August is shown as circles and October as squares.')
    dam = SVG(676, 356, 'Deep Creek Lake: dam profiles',
              'Temperature and dissolved oxygen by depth. August is a solid line with circles; October is dashed with squares.')
    draw_profile(dam, series['DPR0021'], 'DPR0021', 'Dam', 61, 287)
    profile_legend(dam, 334)
    dam.save('deep-creek-dam.svg')
    draw_profile(comparison, series['DPR0021'], 'DPR0021', 'Dam', 57, 201)
    draw_profile(comparison, series['DPR0056'], 'DPR0056', 'US 219 Bridge', 276, 420)
    profile_legend(comparison, 478)
    comparison.save('deep-creek-comparison.svg')


def draw_profile(fig, observations, station, name, y0, y1):
    def scale_y(depth):
        return y0 + depth / 21 * (y1-y0)
    fig.text(338, y0-34, f'{name} · {station}', anchor='middle', size=18, weight=700)
    for j, (left, right, maximum, ticks, title) in enumerate([
        (63, 312, 30, range(0, 31, 5), 'Temperature (°C)'),
        (407, 656, 10, range(0, 11, 2), 'Dissolved oxygen (mg/L)'),
    ], 1):
        scale_x = lambda value: left + value/maximum*(right-left)
        fig.text((left+right)/2, y0-13, title, anchor='middle', weight=650)
        for value in ticks:
            x = scale_x(value)
            fig.line([(x, y0), (x, y1)], stroke=GRID)
            fig.text(x, y1+22, value, anchor='middle', size=13)
        for depth in range(0, 21, 5):
            y = scale_y(depth)
            fig.line([(left, y), (right, y)], stroke=GRID)
            fig.text(left-9, y+4, depth, anchor='end', size=13)
        fig.line([(left, y0), (left, y1), (right, y1)], width=1.3)
        for day, rows in observations.items():
            summer = day.endswith('08-07')
            color = BLUE if summer else ORANGE
            points = [(scale_x(row[j]), scale_y(row[0])) for row in rows]
            fig.line(points, stroke=color, width=2.4, dash='' if summer else '6 5')
            for x, y in points:
                if summer:
                    fig.dot(x, y, 2.9, fill=BLUE, stroke=PAPER)
                else:
                    fig.add(f'<rect x="{x-2.7:.2f}" y="{y-2.7:.2f}" width="5.4" height="5.4" fill="{PAPER}" stroke="{ORANGE}" stroke-width="1.45"/>')
    mid_y = (y0+y1)/2
    for x in (18, 360):
        fig.text(x, mid_y, 'Depth (m)', anchor='middle', size=14, weight=650,
                 extra=f'transform="rotate(-90 {x} {mid_y})"')


def profile_legend(fig, y):
    fig.line([(132, y), (181, y)], stroke=BLUE, width=2.4)
    fig.dot(157, y, 3.3, fill=BLUE)
    fig.text(191, y+5, 'August 7', size=14)
    fig.line([(377, y), (426, y)], stroke=ORANGE, width=2.4, dash='6 5')
    fig.add(f'<rect x="398.5" y="{y-3}" width="6" height="6" fill="{PAPER}" stroke="{ORANGE}" stroke-width="1.45"/>')
    fig.text(436, y+5, 'October 25', size=14)


if __name__ == '__main__':
    import sys
    terrain(debug='--debug-map' in sys.argv)
    discharge()
    profiles()
