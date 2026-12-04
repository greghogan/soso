"""Plot equal-area peak comparisons from two approved USGS discharge series."""
from datetime import datetime
from html import escape
from pathlib import Path
import csv
import sys

HERE = Path(__file__).resolve().parent
START = datetime.fromisoformat('2024-09-26T18:00:00-04:00')
STOP = datetime.fromisoformat('2024-09-27T06:45:00-04:00')
YMAX = 450


def samples(path):
    with path.open(newline='') as source:
        result = []
        for row in csv.DictReader(source):
            time = datetime.fromisoformat(row['local_time'])
            if START <= time <= STOP:
                if row['qualifier'] != 'A':
                    raise ValueError(f'Unexpected qualifier at {time} in {path}')
                result.append((time, float(row['discharge_cfs'])))
    if len(result) != 52 or any((b[0] - a[0]).total_seconds() != 900 for a, b in zip(result, result[1:])):
        raise ValueError(f'Expected two endpoints and a continuous 15-minute series in {path}')
    return result


def chart(peachtree, proctor, destination):
    x0, x1, y0, y1 = 84, 652, 29, 238
    width_seconds = (STOP - START).total_seconds()

    def x(time):
        return x0 + (time - START).total_seconds() / width_seconds * (x1 - x0)

    def y(flow):
        return y1 - flow / YMAX * (y1 - y0)

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 676 337" role="img" aria-labelledby="title desc">',
        '<title id="title">Area-normalized discharge at two Atlanta gages</title>',
        '<desc id="desc">Proctor Creek has the earlier and larger crest per square mile. Peachtree Creek rises more slowly and peaks later.</desc>',
        '<rect width="676" height="337" rx="6" fill="#fbfaf6"/>',
    ]

    def line(points, color='#152b34', width=1.2, dash=''):
        coords = ' '.join(f'{px:.2f},{py:.2f}' for px, py in points)
        pattern = f' stroke-dasharray="{dash}"' if dash else ''
        parts.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round"{pattern}/>')

    def text(px, py, value, size=14, anchor='start', weight=400, transform=''):
        parts.append(f'<text x="{px:.2f}" y="{py:.2f}" fill="#152b34" font-family="DejaVu Sans, sans-serif" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" {transform}>{escape(value)}</text>')

    for q in range(0, 401, 100):
        py = y(q)
        line([(x0, py), (x1, py)], '#d0d8d8')
        text(x0-9, py+5, str(q), anchor='end')
    for day, hh in [(26, 18), (26, 21), (27, 0), (27, 3), (27, 6)]:
        tick = datetime(2024, 9, day, hh, tzinfo=START.tzinfo)
        px = x(tick)
        line([(px, y0), (px, y1)], '#d0d8d8')
        text(px, 260, f'{hh:02}:00', anchor='middle')
        if hh in (18, 0):
            text(px, 280, f'Sep {day}', anchor='middle', size=13)
    line([(x0, y0), (x0, y1), (x1, y1)])
    text(22, 134, 'Discharge per area (ft³/s per mi²)', size=14, anchor='middle',
         weight=650, transform='transform="rotate(-90 22 134)"')
    text(635, 280, '2024 · EDT', anchor='end', size=13)

    series = [
        ('Proctor Creek · 13.4 mi²', proctor, 13.4, '#824525', '7 5', 121),
        ('Peachtree Creek · 86.8 mi²', peachtree, 86.8, '#17688b', '', 374),
    ]
    for label, rows, area, color, dash, legend_x in series:
        line([(x(time), y(flow/area)) for time, flow in rows], color, 2.5, dash)
        peak = max(rows, key=lambda row: row[1])
        px, py = x(peak[0]), y(peak[1]/area)
        if dash:
            parts.append(f'<rect x="{px-4:.2f}" y="{py-4:.2f}" width="8" height="8" fill="{color}" stroke="#fbfaf6"/>')
        else:
            parts.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" r="4.3" fill="{color}" stroke="#fbfaf6"/>')
        text(px-10, py-9, peak[0].strftime('%H:%M'), anchor='end', weight=700)
        line([(legend_x, 311), (legend_x+37, 311)], color, 2.5, dash)
        text(legend_x+46, 316, label)
    destination.write_text('\n'.join([*parts, '</svg>', '']))


if __name__ == '__main__':
    peachtree_data = (HERE.parents[3] / 'dynamic-planet-b/2027/source/observations/peachtree-discharge.csv'
                      if len(sys.argv) == 1 else Path(sys.argv[1]))
    chart(samples(peachtree_data), samples(HERE/'proctor-discharge.csv'), HERE.parent/'figures/atlanta-unit-discharge.svg')
