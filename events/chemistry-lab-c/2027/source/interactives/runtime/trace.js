const form = document.querySelector('#conditions');
const headspace = document.querySelector('#headspace');
const temperature = document.querySelector('#temperature');
const seconds = document.querySelector('#seconds');
const curve = document.querySelector('#curve');
const interval = document.querySelector('#interval');
const endpoint = document.querySelector('#endpoint');

const ambient = 100;
const gasConstant = 8.314462618;
const activationEnergy = 42000;
const referenceTemperature = 298;
const referenceRate = 0.0320;

function show(id, value, unit, decimals) {
  document.querySelector(id).textContent = value.toFixed(decimals) + ' ' + unit;
}

function update() {
  const volume = Number(headspace.value);
  const kelvin = Number(temperature.value);
  const duration = Number(seconds.value);
  const k = referenceRate * Math.exp(
    activationEnergy / gasConstant * (1 / referenceTemperature - 1 / kelvin)
  );
  const amount = time => 0.001 * -Math.expm1(-k * time);
  const rise = time => amount(time) * gasConstant * kelvin / volume;
  const x = time => 49 + 385 * time / 60;
  const y = increase => 213 - 184 * increase / 25;
  const points = Array.from({ length: 61 }, (_, time) =>
    x(time).toFixed(2) + ' ' + y(rise(time)).toFixed(2)
  );
  curve.setAttribute('d', 'M' + points.join(' L'));
  interval.setAttribute('x1', x(duration));
  interval.setAttribute('x2', x(duration));
  interval.setAttribute('y1', 213);
  interval.setAttribute('y2', y(rise(duration)));
  endpoint.setAttribute('cx', x(duration));
  endpoint.setAttribute('cy', y(rise(duration)));
  show('#pressure', ambient + rise(duration), 'kPa', 3);
  show('#slope', rise(duration) / duration, 'kPa/s', 3);
  show('#amount', 1000 * amount(duration), 'mmol', 3);
  show('#rate', 1e6 * amount(duration) / duration, 'µmol/s', 2);
}

form.addEventListener('change', update);
form.addEventListener('reset', () => requestAnimationFrame(update));
update();
