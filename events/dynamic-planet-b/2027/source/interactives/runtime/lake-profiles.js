'use strict';

const svgNS = 'http://www.w3.org/2000/svg';
const station = document.getElementById('station');
const date = document.getElementById('date');
const shallow = document.getElementById('shallow');
const deep = document.getElementById('deep');
const summerDate = '2018-08-07';
const fallDate = '2018-10-25';
const stationRows = () => profileObservations[station.value][date.value];

function svgNode(name, attrs, str) {
  const node = document.createElementNS(svgNS, name);
  Object.entries(attrs).forEach(([key, value]) => node.setAttribute(key, value));
  if (str !== undefined) node.textContent = str;
  return node;
}

function plot(id, metric, maxX, increment) {
  const root = document.getElementById(id);
  const left = 67, right = 378, top = 19, bottom = 267;
  const x = value => left + value / maxX * (right - left);
  const y = depth => top + depth / 21 * (bottom - top);
  const rangeStart = Number(shallow.value), rangeEnd = Number(deep.value);

  root.replaceChildren(svgNode('desc', {}, 'Depth starts at zero and increases downward. The shaded band identifies the selected depths. The data table provides exact observations.'));
  root.append(svgNode('rect', { x: left, y: y(rangeStart), width: right-left,
    height: y(rangeEnd)-y(rangeStart), fill: '#d7e8e6' }));
  for (let d = 0; d <= 20; d += 5) {
    root.append(svgNode('line', { x1: left, y1: y(d), x2: right, y2: y(d), stroke: '#c5d0ce' }),
      svgNode('text', { x: left-9, y: y(d)+5, fill: '#19323b', 'text-anchor': 'end' }, String(d)));
  }
  for (let v = 0; v <= maxX; v += increment) {
    root.append(svgNode('line', { x1: x(v), y1: top, x2: x(v), y2: bottom, stroke: '#c5d0ce' }),
      svgNode('text', { x: x(v), y: bottom+24, fill: '#19323b', 'text-anchor': 'middle' }, String(v)));
  }
  root.append(svgNode('path', { d: `M${left} ${top}V${bottom}H${right}`, fill: 'none', stroke: '#19323b' }),
    svgNode('text', { x: 20, y: 143, transform: 'rotate(-90 20 143)', fill: '#19323b', 'text-anchor': 'middle' }, 'Depth (m)'));

  for (const day of [summerDate, fallDate]) {
    const summer = day === summerDate;
    const color = summer ? '#176d90' : '#904723';
    const pts = profileObservations[station.value][day].map(row => [x(row[metric]), y(row[0])]);
    root.append(svgNode('polyline', { points: pts.map(point => point.join(',')).join(' '),
      stroke: color, 'stroke-width': day === date.value ? 3 : 2, fill: 'none',
      'stroke-dasharray': summer ? 'none' : '6 5', 'stroke-linejoin': 'round' }));
    for (const [px, py] of pts) {
      root.append(summer ? svgNode('circle', { cx: px, cy: py, r: 3.1, fill: color, stroke: '#fff' }) :
        svgNode('rect', { x: px-2.9, y: py-2.9, width: 5.8, height: 5.8, fill: '#fff', stroke: color, 'stroke-width': 1.4 }));
    }
  }
}

function syncDeeper(preferred) {
  const a = Number(shallow.value);
  deep.replaceChildren(...stationRows().filter(row => row[0] > a).map(row => new Option(`${row[0]} m`, row[0])));
  if (Array.from(deep.options).some(option => option.value === preferred)) deep.value = preferred;
}

function syncStation() {
  const first = shallow.value || '9';
  const next = deep.value || '10';
  const rows = stationRows();
  shallow.replaceChildren(...rows.slice(0, -1).map(row => new Option(`${row[0]} m`, row[0])));
  shallow.value = rows.slice(0, -1).some(row => String(row[0]) === first) ? first : '1';
  syncDeeper(next);

  const title = document.getElementById('samples-caption');
  title.textContent = station.selectedOptions[0].text + ' · ' + date.selectedOptions[0].text;
  const cells = rows.map(row => {
    const tr = document.createElement('tr');
    for (const number of row) {
      const td = document.createElement('td');
      td.textContent = number.toFixed(1);
      tr.append(td);
    }
    return tr;
  });
  document.getElementById('samples').replaceChildren(...cells);
  updatePlot();
}

function updatePlot() {
  plot('temperature', 1, 30, 5);
  plot('oxygen', 2, 10, 2);
  const a = stationRows().find(row => row[0] === Number(shallow.value));
  const b = stationRows().find(row => row[0] === Number(deep.value));
  const change = (index, decimals) => (b[index] - a[index]).toFixed(decimals);
  const gradient = ((b[1] - a[1]) / (b[0] - a[0])).toFixed(2);
  document.getElementById('readout').textContent =
    `${a[0]}–${b[0]} m: temperature ${a[1].toFixed(1)} → ${b[1].toFixed(1)} °C (${gradient} °C/m). ` +
    `Oxygen ${a[2].toFixed(1)} → ${b[2].toFixed(1)} mg/L (change ${change(2, 1)} mg/L).`;
}

station.addEventListener('change', syncStation);
date.addEventListener('change', syncStation);
shallow.addEventListener('change', () => { syncDeeper(deep.value); updatePlot(); });
deep.addEventListener('change', updatePlot);
syncStation();
