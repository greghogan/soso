"""Regenerate or verify the Chemistry Lab Boyle’s law figure (Eix, Fig. 3)."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
from statistics import mean
from xml.etree import ElementTree as ET

SVG = Path(__file__).with_name('boyle-nitrogen.svg')
AMBIENT_KPA = 101.1
GAUGE_ML = 4.3
# Transcribed from John Eix, Chem 13 News, University of Waterloo, September 2015.
# https://uwaterloo.ca/centre-advanced-science-education/news/different-way-do-gas-laws-part-1-pressure-volume
ROWS = list(zip(range(60, 29, -3), [0, 4, 9, 14, 23, 31, 38, 49, 60, 72, 74],
                [0.0, 3.0, 9.0, 14.0, 22.0, 29.0, 38.0, 47.0, 59.0, 71.0, 72.5]))


class Table(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows=[]
        self.row=None
        self.cell=None
    def handle_starttag(self, tag, attrs):
        if tag=='tr':
            self.row=[]
        if tag in ('td','th') and self.row is not None:
            self.cell=[]
    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)
    def handle_endtag(self, tag):
        if tag in ('td','th') and self.cell is not None:
            self.row.append(''.join(self.cell).strip())
            self.cell=None
        if tag=='tr' and self.row is not None:
            self.rows.append(self.row)
            self.row=None


def fit(x,y):
    xbar,ybar=mean(x),mean(y)
    slope=sum((i-xbar)*(j-ybar) for i,j in zip(x,y))/sum((i-xbar)**2 for i in x)
    intercept=ybar-slope*xbar
    return [slope,intercept,intercept/slope]


def audit(rows):
    volumes=[v for v,c,e in rows]
    pressures=[AMBIENT_KPA+mean((c,e)) for v,c,e in rows]
    products=[(v+GAUGE_ML)*p/1000 for v,p in zip(volumes,pressures)]


    first=fit(volumes[:-1], [1/p for p in pressures[:-1]])
    all_rows=fit(volumes, [1/p for p in pressures])
    mean_product=mean(products[:-1])
    if (round(first[-1], 2), round(all_rows[-1], 2)) != (4.16, 6.50):
        raise ValueError('Inverse-pressure fit no longer matches the guide')
    if (round(mean_product, 2), round(products[-1], 2)) != (6.44, 5.98):
        raise ValueError('Pressure-volume products no longer match the guide')
    if (round(pressures[-1]), round(mean_product / .0343)) != (174, 188):
        raise ValueError('Final residual no longer matches the guide')
    return {
        'reading_pairs_used':len(rows), 'source_ambient_kPa':101.1, 'source_gauge_mL':4.3,
        'first_ten_PV_mean_kPa_L':mean_product, 'first_ten_PV_range_kPa_L':[min(products[:-1]),max(products[:-1])],
        'inverse_pressure_fit_first_ten':first, 'inverse_pressure_fit_all':all_rows,
        'final_observed_kPa':pressures[-1], 'final_predicted_kPa':mean_product/.0343,
        'final_residual_kPa':pressures[-1]-mean_product/.0343,
    }


def render_svg(rows):
    paired = [(v, mean((c, e)) + AMBIENT_KPA) for v, c, e in rows]
    paper, ink, grid, corrected, raw = '#f4f8f7', '#153440', '#afc4c5', '#006b69', '#a54029'
    a = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', width='760', height='284', viewBox='0 0 760 284', role='img', **{'aria-labelledby':'title description'})
    ET.SubElement(a, 'title', id='title').text = 'Nitrogen pressure times volume at each syringe setting'
    ET.SubElement(a, 'desc', id='description').text = 'Eleven pressure–volume products from John Eix’s student data. The full volume keeps PV near 6.44 kPa·L for ten settings, but the last point at 30 mL departs from the group.'

    def element(tag, **attrs):
        return ET.SubElement(a, tag, {key.replace('_','-'): ('%.2f' % v if isinstance(v,float) else str(v)) for key,v in attrs.items()})

    def line(x1, y1, x2, y2, color, width=1.4, dash=None):
        attrs = dict(x1=x1,y1=y1,x2=x2,y2=y2,stroke=color,stroke_width=width)
        if dash:
            attrs['stroke_dasharray'] = dash
        element('line', **attrs)

    def label(x, y, phrase, *, align='start', size=16):
        element('text', x=x, y=y, text_anchor=align, font_size=size, fill=ink,
                font_family='DejaVu Sans, sans-serif').text = phrase

    def diamond(x, y):
        element('polygon', points=f'{x:.2f},{y-5:.2f} {x+5:.2f},{y:.2f} {x:.2f},{y+5:.2f} {x-5:.2f},{y:.2f}', fill=paper, stroke=raw, stroke_width=2.3)

    def circle(x, y):
        element('circle', cx=x, cy=y, r=4.5, fill=corrected)

    left, right, top, bottom = 85, 736, 62, 227

    def x(value):
        return 102 + (value - 30) / 30 * (719 - 102)

    def y(value):
        return bottom - (value - 5.1) / 1.6 * (bottom - top)

    element('rect', width=760, height=284, fill=paper)
    circle(100,20)
    label(112,25,'Syringe plus gauge')
    diamond(307,20)
    label(320,25,'Syringe only')
    line(491,20,527,20,corrected,1.9,'6 4')
    label(535,25,'First ten corrected, mean')
    label(85,51,'PV (kPa·L)',size=18)
    for tick in (5.2,5.6,6.0,6.4,6.6):
        height = y(tick)
        line(left,height,right,height,grid)
        label(left-13,height+5,f'{tick:.1f}',align='end')
    for tick in (30,36,42,48,54,60):
        position = x(tick)
        line(position,bottom,position,bottom+6,ink)
        label(position,bottom+23,str(tick),align='middle')
    line(left,top,left,bottom,ink,1.8)
    line(left,bottom,right,bottom,ink,1.8)
    stable = mean((v+GAUGE_ML)*p/1000 for (v,p) in paired[:-1])
    line(left,y(stable),right,y(stable),corrected,1.9,'6 4')
    for v,p in paired:
        circle(x(v),y((v+GAUGE_ML)*p/1000))
        diamond(x(v),y(v*p/1000))
    label(410,274,'Indicated syringe volume (mL)',align='middle',size=18)
    ET.indent(a, space='  ')
    return (ET.tostring(a, encoding='unicode') + '\n').encode('utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-html', type=Path, help='Check against the saved Waterloo article')
    parser.add_argument('--output', type=Path, help='Write the generated SVG instead of checking the committed figure')
    args = parser.parse_args()
    if args.source_html:
        source = Table()
        source.feed(args.source_html.read_text(encoding='utf-8'))
        source.close()
        rows = [tuple(float(row[i]) for i in (2, 4, 5))
                for row in source.rows if len(row) == 11 and row[0].isdigit()]
        if rows != ROWS:
            parser.exit(1, 'Waterloo table does not match the stored transcription.\n')
    summary = audit(ROWS)
    generated = render_svg(ROWS)
    if args.output:
        args.output.write_bytes(generated)
    elif SVG.read_bytes() != generated:
        parser.exit(1, 'Generated SVG differs from the checked-in figure.\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
