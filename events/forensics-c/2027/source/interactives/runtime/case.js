const plate = document.querySelector('#plate');
const tolerance = document.querySelector('#tolerance');
const table = document.querySelector('#measurements');
const plot = document.querySelector('#plot');
const form = document.querySelector('#answer');
const feedback = document.querySelector('#feedback');

const samples = ['Questioned', 'A', 'B', 'C'];
const plates = [
  {front: 54, bands: [[18, 37], [18, 38], [19, 37], [18, 44]]},
  {front: 62, bands: [[25, 43], [26, 43], [33, 44], [26, 45]]}
];
const namespace = 'http://www.w3.org/2000/svg';

function shape(name, attributes, content) {
  const item = document.createElementNS(namespace, name);
  for (const [key, value] of Object.entries(attributes)) item.setAttribute(key, value);
  if (content) item.textContent = content;
  plot.append(item);
}

function matching(platesToCheck, allowedDistance) {
  return samples.slice(1).filter((_, index) => platesToCheck.every(({bands}) =>
    bands[index + 1].every((position, n) => Math.abs(position - bands[0][n]) <= allowedDistance)
  ));
}

function update() {
  const index = Number(plate.value);
  const {front, bands} = plates[index];
  const allowedDistance = Number(tolerance.value);
  feedback.textContent = '';
  plot.replaceChildren();
  shape('rect', {x: 27, y: 15, width: 329, height: 205, rx: 8, fill: '#f4fafa', stroke: '#638483'});
  shape('line', {x1: 35, x2: 349, y1: 196, y2: 196, stroke: '#27474d', 'stroke-width': 1.6});
  shape('line', {x1: 35, x2: 349, y1: 39, y2: 39, stroke: '#27474d', 'stroke-dasharray': '5 4'});
  table.replaceChildren();
  bands.forEach((spots, lane) => {
    const x = 68 + 82 * lane;
    spots.forEach((position, band) => {
      shape('circle', {cx: x, cy: 196 - 157 * position / front, r: 6, fill: band ? '#a3402b' : '#006863'});
    });
    shape('text', {x, y: 243, 'text-anchor': 'middle'}, lane ? samples[lane] : 'Questioned');
    const row = table.insertRow();
    const label = document.createElement('th');
    label.scope = 'row';
    label.textContent = samples[lane];
    row.append(label);
    for (const position of spots) row.insertCell().textContent = position;
  });
  document.querySelector('#front').textContent = 'Solvent front: '+front+' mm from the origin.';
  const one = matching([plates[index]], allowedDistance);
  const both = matching(plates, allowedDistance);
  document.querySelector('#candidate').textContent = 'Compatible on plate '+(index+1)+': '+(one.join(', ') || 'none')+'.';
  document.querySelector('#both').textContent = 'Compatible across both plates: '+(both.join(', ') || 'none')+'.';
}

form.addEventListener('submit', event => {
  event.preventDefault();
  const {front, bands} = plates[Number(plate.value)];
  const expected = bands[0].map(distance => distance / front);
  const answers = ['#lower','#upper'].map(id => document.querySelector(id).valueAsNumber);
  const accurate = answers.every((value, n) => Math.abs(value - expected[n]) < 0.0051);
  feedback.textContent = (accurate ? 'Both factors agree. ' : 'Use each spot distance divided by the shared front. ') +
    'Lower '+expected[0].toFixed(3)+', upper '+expected[1].toFixed(3)+'.';
});

plate.addEventListener('change', () => { form.reset(); update(); });
tolerance.addEventListener('change', update);
document.querySelector('#reset-case').addEventListener('click', () => {
  form.reset();
  plate.value = '0';
  tolerance.value = '1';
  document.querySelector('details').open = false;
  update();
});
update();
