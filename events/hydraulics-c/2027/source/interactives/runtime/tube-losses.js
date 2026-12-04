'use strict';

const waterDensity = 1000;
const waterViscosity = 0.001;

const laminarCutoff = 2300;

function estimateTube(diameter, flow, drop, tubeLength = 0.5) {
  const resistance = 8 * waterViscosity * tubeLength / (Math.PI * (diameter / 2) ** 4);
  const assumedFlow = flow ?? drop / resistance;
  const reynolds = 4 * waterDensity * assumedFlow / (Math.PI * waterViscosity * diameter);
  return { flow: assumedFlow, drop: resistance * assumedFlow, reynolds };
}

const form = document.querySelector('#test-settings');
const flowInput = form.querySelector('#flow');
const pressureInput = form.querySelector('#pressure');
const routes = form.querySelector('#routes');
routes.addEventListener('change', () => {
  flowInput.value = routes.value === 'device' ? '1.5' : '2';
});

function update() {
  const device = routes.value === 'device';
  const pair = device
    ? [['wide', 0.003, 0.50], ['narrow', 0.002, 0.35]]
    : [['wide', 0.004, 0.50], ['narrow', 0.002, 0.50]];
  document.querySelector('#lengths').textContent = device
    ? 'The 2 mm tube is 0.35 m long. The 3 mm tube is 0.50 m long.'
    : 'Both tubes are 0.50 m long.';
  document.querySelector('#wide-bore').textContent = (pair[0][1] * 1000).toFixed(1) + ' mm';
  const holdFlow = form.elements.constraint.value === 'flow';
  const flow = holdFlow ? Number(flowInput.value) * 1e-6 : null;
  const drop = holdFlow ? null : Number(pressureInput.value);
  document.querySelector('#flow-setting').hidden = !holdFlow;
  document.querySelector('#pressure-setting').hidden = holdFlow;
  document.querySelector('#run-caption').textContent = holdFlow
    ? 'Equal flow at ' + flowInput.selectedOptions[0].textContent
    : 'Equal pressure drop at ' + pressureInput.selectedOptions[0].textContent;
  document.querySelector('#result-heading').textContent = holdFlow ? 'Pressure drop' : 'Flow rate';

  let outsideModel = false;
  const results = [];
  for (const [name, diameter, length] of pair) {
    const result = estimateTube(diameter, flow, drop, length);
    results.push(result);
    const reliable = result.reynolds < laminarCutoff;
    outsideModel ||= !reliable;
    document.querySelector('#re-' + name).textContent = Math.round(result.reynolds);
    document.querySelector('#result-' + name).textContent = reliable
      ? (holdFlow ? Math.round(result.drop) + ' Pa' : (result.flow * 1e6).toFixed(2) + ' mL/s')
      : 'Outside model';
  }
  const [wide,narrow] = results;
  const ratio = holdFlow ? narrow.drop / wide.drop : wide.flow / narrow.flow;
  const factor = Number(ratio.toFixed(2));
  const saving = (narrow.drop - wide.drop) * 200e-6;
  document.querySelector('#verdict').textContent = outsideModel
    ? 'At least one Reynolds number reaches the model limit. The comparison requires both flows to be laminar.'
    : holdFlow
      ? 'At equal flow, the narrow tube needs ' + factor + ' times the modeled pressure drop.' +
        (device ? ' For a 200 mm² plunger the wider route saves ' + saving.toFixed(2) + ' N before fittings and seal friction.' : '')
      : 'At equal pressure drop, the wide tube carries ' + factor + ' times the modeled flow.';

}

form.addEventListener('change', update);
form.addEventListener('reset', () => setTimeout(update, 0));
form.hidden = false;
update();
