import csv
from html import escape
from math import cos, exp, log, radians, sin
from pathlib import Path

folder = Path(__file__).resolve().parents[1] / 'figures'
ink = '#20363b'
muted = '#465b62'
blue = '#096875'
light = '#d9eaed'
paper = '#f6f4ee'
amber = '#b3652d'
rule = '#a8babd'

class Chart:
    def __init__(self, name, width=800, height=315, background=paper):
        self.name, self.width, self.height = name, width, height
        self.items = []
        self.rect(0,0,width,height,background,'none', radius=10)
    def rect(self,x,y,w,h,fill='none',stroke=ink,sw=2,radius=0, extra=''):
        self.items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" rx="{radius}" {extra}/>')
    def line(self,a,b,stroke=ink,sw=2,dash='', arrow=False):
        style=f'stroke-dasharray="{dash}"' if dash else ''
        if arrow:
            style+=' marker-end="url(#arrow)"'
        self.items.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{stroke}" stroke-width="{sw}" {style}/>')
    def ellipse(self,x,y,rx,ry,fill,stroke=ink):
        self.items.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
    def path(self, d, fill='none', stroke=ink, sw=2, dash='none'):
        self.items.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{dash}"/>')
    def lab(self,x,y,value,size=22, align='start', color=ink, bold=False):
        weight='700' if bold else '400'
        self.items.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{align}" fill="{color}">{escape(value)}</text>')
    def save(self):
        data=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" font-family="DejaVu Sans, sans-serif"><defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="3.5" orient="auto" markerUnits="userSpaceOnUse"><path d="M0 0L8 3.5L0 7Z" fill="{ink}"/></marker></defs>'
        (folder/(self.name+'.svg')).write_text(data+'\n'+'\n'.join(self.items)+'\n</svg>\n')


with Path(__file__).with_name('selected-soundings.csv').open(newline='') as file:
    observations = list(csv.DictReader(file))


def rows(station):
    return [row for row in observations if row['station'] == station]


def point_path(c, points, color, dashed=False):
    coordinates = ' L'.join(','.join(f'{value:.2f}' for value in point) for point in points)
    c.path('M'+coordinates, 'none', color, 3.5, '7 4' if dashed else 'none')


def profile(c, station, rectangle, limits, degrees, title, labels):
    left,top,right,bottom=rectangle
    cold,warm=limits
    def x(t):return left+(t-cold)/(warm-cold)*(right-left)
    def y(p):
        kap=287.05/1004
        return top+(p**kap-500**kap)/(1040**kap-500**kap)*(bottom-top)
    c.rect(left,top,right-left,bottom-top,'#fff',rule)
    for p in (500,600,700,850,925,1000):
        c.line((left,y(p)),(right,y(p)),rule,1,'4 4')
        if labels:c.lab(left-7,y(p)+6,str(p),17,'end',muted)
    for t in degrees:
        c.line((x(t),top),(x(t),bottom),ink if t==0 else rule,1.6 if t==0 else 1)
        c.lab(x(t),bottom+23,str(t),17,'middle',muted)
    for key,color,dashed in [('dew_point_c',muted,True),('temperature_c',blue,False)]:
        values=[(x(float(row[key])),y(float(row['pressure_hpa']))) for row in rows(station)]
        point_path(c,values,color,dashed)
    c.lab((left+right)/2,top-19,title,22,'middle',bold=True)
    c.lab((left+right)/2,bottom+46,'Temperature (°C)',18,'middle')
    return x,y


def legend(c,y):
    c.line((170,y-6),(210,y-6),blue,4);c.lab(220,y,'Temperature',18)
    c.line((405,y-6),(445,y-6),muted,3,'7 4');c.lab(455,y,'Dew point',18)


chart=Chart('met-lincoln-stuve',820,455)
x,y=profile(chart,'KILX',(110,76,744,358),(-25,26),range(-20,26,5),'Lincoln, Illinois · June 22, 2026 · 00 UTC',True)
chart.lab(110,25,'Pressure (hPa)',19,bold=True)
for p,t,td in ((850,14.6,13.6),(700,5.8,4.5)):
    chart.ellipse(x(t),y(p),3.8,3.8,blue,blue)
    chart.ellipse(x(td),y(p),3,3,'#fff',muted)
    chart.line((x(t)+4,y(p)),(640,y(p)),muted,1.2)
    chart.lab(652,y(p)+6,f'{t:g} / {td:g}',17,color=ink)
legend(chart,435)
chart.save()

chart=Chart('met-gulf-winter',820,455)
profile(chart,'KLIX',(88,77,398,347),(-45,10),(-40,-30,-20,-10,0,10),'KLIX · Slidell area',True)
x,y=profile(chart,'KJAX',(465,77,775,347),(-45,10),(-40,-30,-20,-10,0,10),'KJAX · Jacksonville',True)
chart.lab(22,27,'Pressure (hPa)',19,bold=True)
chart.lab(796,27,'Jan 22, 2025 · 00 UTC',19,'end',bold=True)
chart.ellipse(x(6.2),y(905),4,4,blue,blue)
chart.line((x(6.2)-5,y(905)),(651,y(905)-25),ink,1.4)
chart.lab(645,y(905)-25,'6.2 °C',18,'end',bold=True)
legend(chart,428)
chart.save()

chart=Chart('met-lincoln-hodograph',820,450)
plot=(87,65,739,344)
scale=10
origin=(249,219)
left,top,right,bottom=plot
chart.rect(left,top,right-left,bottom-top,'#fff',rule)
for u in (-10,0,10,20,30,40):
    x=origin[0]+u*scale
    chart.line((x,top),(x,bottom),ink if u==0 else rule,2 if u==0 else 1)
    chart.lab(x,bottom+24,str(u),17,'middle')
for v in (-10,0,10):
    y=origin[1]-v*scale
    chart.line((left,y),(right,y),ink if v==0 else rule,2 if v==0 else 1)
    chart.lab(left-10,y+5,str(v),17,'end')
chart.lab(410,407,'Eastward wind u (kt)',20,'middle',bold=True)
chart.lab(88,47,'Northward wind v (kt)',19,bold=True)
chart.lab(735,47,'KILX · 00 UTC June 22, 2026',19,'end',bold=True)
selected={985:('Surface',-101,-9),925:('925 hPa',-68,-18),850:('850 hPa',-44,52),
          700:('700 hPa',-28,-20),500:('500 hPa',-35,39)}
paths=[]
for p,(label,xoff,yoff) in selected.items():
    row,=[item for item in rows('KILX') if float(item['pressure_hpa'])==p]
    bearing=radians(float(row['wind_from_deg']))
    speed=float(row['wind_kt'])
    tip=(origin[0]-scale*speed*sin(bearing),origin[1]+scale*speed*cos(bearing))
    paths.append((tip,label,xoff,yoff))
chart.line(paths[0][0],paths[2][0],muted,2,'7 6',True)
point_path(chart,[t[0] for t in paths],blue)
for (x,y),label,dx,dy in paths:
    chart.ellipse(x,y,5,5,blue)
    chart.lab(x+dx,y+dy,label,20,bold=True)
chart.lab(411,435,'Dashed arrow: surface to 850 hPa shear',18,'middle',muted)
chart.save()

chart=Chart('met-cover',800,420,'#193039')
chart.lab(59,56,'Severe Weather & Storms',35,color='#f6f4ee',bold=True)
chart.path('M60 240C100 201 138 179 193 179C248 179 270 221 300 223C325 225 353 202 344 180C334 158 309 163 299 177','none','#8ad2d9',12)
chart.path('M56 266C134 239 206 224 238 252C280 289 326 293 366 248','none','#c6dcdb',4)
for x in range(480,733,63):
    chart.line((x,106),(x,300),'#8ca9ad',1)
for y in range(106,301,48):
    chart.line((466,y),(736,y),'#8ca9ad',1)
chart.path('M647 300L624 251L636 236L603 186L550 143L509 106','none','#8ad2d9',5)
chart.path('M622 300L597 251L606 237L571 185L518 142L487 106','none','#ecc99e',4)
chart.lab(219,366,'Radar evidence',26,'middle','#f6f4ee',True)
chart.lab(605,366,'Sounding evidence',26,'middle','#f6f4ee',True)
chart.save()

chart=Chart('met-surface-lcl',820,420)
p0,t0,td0 = 985, 20.6, 19.4
left,top,right,bottom = 90,71,746,325

def skew_y(pressure):
    return top+log(pressure/900)/log(1000/900)*(bottom-top)

def skew_x(temperature,pressure):
    return 130+(temperature-9)*26+(bottom-skew_y(pressure))*.78

def dry_temperature(pressure):
    return (t0+273.15)*(pressure/p0)**(287.05/1004)-273.15

def mixing_dew_point(pressure):
    vapor=6.112*exp(17.67*td0/(td0+243.5))*pressure/p0
    ratio=log(vapor/6.112)
    return 243.5*ratio/(17.67-ratio)

low,high=940,p0
for _ in range(32):
    p=(low+high)/2
    if dry_temperature(p)>mixing_dew_point(p):
        high=p
    else:
        low=p
lcl=(low+high)/2
chart.rect(left,top,right-left,bottom-top,'#fff',rule)
for p in (900,925,950,975,1000):
    y=skew_y(p)
    chart.line((left,y),(right,y),rule,1,'5 5')
    chart.lab(left-8,y+5,str(p),17,'end')
for t in (10,15,20,25):
    x=skew_x(t,1000)
    chart.line((x,bottom),(skew_x(t,900),top),rule,1.5)
    chart.lab(x,bottom+26,f'{t}°',18,'middle')
for fn,color,dashed in ((dry_temperature,blue,False),(mixing_dew_point,amber,True)):
    levels=list(range(943,986))
    point_path(chart,[(skew_x(fn(p),p),skew_y(p)) for p in levels],color,dashed)
x,y=skew_x(dry_temperature(lcl),lcl),skew_y(lcl)
chart.ellipse(x,y,6,6,paper,ink)
chart.line((x+8,y),(560,y),ink,2)
chart.lab(570,y+5,f'LCL ≈ {lcl:.0f} hPa',19,bold=True)
chart.lab(89,26,'Near-surface Skew-T coordinates',24,bold=True)
chart.lab(90,55,'Pressure (hPa)',17,bold=True)
chart.line((117,387),(158,387),blue,4)
chart.lab(168,393,'Surface parcel temperature',18)
chart.line((452,387),(492,387),amber,3,'7 4')
chart.lab(504,393,'Constant mixing ratio',18)
chart.save()

chart = Chart('met-idf', 820, 416)
plot = (102, 77, 732, 310)
left, top, right, bottom = plot
durations = (15, 30, 60, 120)
positions = dict(zip(durations, (141, 322, 503, 684)))

def idf_x(minutes):
    return positions[minutes]

def idf_y(rate):
    return bottom - (rate / 6) * (bottom - top)

chart.lab(102, 31, 'Rainfall intensity and duration', 24, bold=True)
chart.lab(102, 61, 'Mean intensity (in/h)', 18)
chart.rect(left, top, right-left, bottom-top, '#fff', rule)
for rate in range(0, 7):
    y = idf_y(rate)
    chart.line((left, y), (right, y), rule, 1)
    chart.lab(left-10, y+6, str(rate), 18, 'end')
for minutes in durations:
    x = idf_x(minutes)
    chart.line((x, top), (x, bottom), rule, 1, '5 5')
    chart.lab(x, bottom+26, str(minutes), 18, 'middle')
for rates, color, dashed in (
    ((4.9, 3.7, 2.8, 1.7), blue, False),
    ((3.4, 2.4, 1.6, 1.0), amber, True),
):
    points = [(idf_x(minutes), idf_y(rate)) for minutes, rate in zip(durations, rates)]
    point_path(chart, points, color, dashed)
    for x, y in points:
        chart.ellipse(x, y, 4, 4, '#fff', color)
chart.lab(420, 359, 'Duration (min, logarithmic scale)', 19, 'middle', bold=True)
chart.line((146, 391), (178, 391), blue, 4)
chart.lab(189, 397, '1% annual exceedance', 18)
chart.line((450, 391), (484, 391), amber, 4, '7 4')
chart.lab(494, 397, '10% annual exceedance', 18)
chart.save()
