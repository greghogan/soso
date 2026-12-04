'use strict';

const waterDensity = 1000;
const waterViscosity = 0.001;
const tubeLength = 0.5;
const laminarCutoff = 2300;

function estimateTube(diameter, flow, drop) {
  const resistance = 8 * waterViscosity * tubeLength / (Math.PI * (diameter / 2) ** 4);
  const assumedFlow = flow ?? drop / resistance;
  const reynolds = 4 * waterDensity * assumedFlow / (Math.PI * waterViscosity * diameter);
  return { flow: assumedFlow, drop: resistance * assumedFlow, reynolds };
}

const form = document.querySelector('#test-settings');
const flowInput = form.querySelector('#flow');
const pressureInput = form.querySelector('#pressure');

function update() {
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
  for (const [name, diameter] of [['wide', 0.004], ['narrow', 0.002]]) {
    const result = estimateTube(diameter, flow, drop);
    const reliable = result.reynolds < laminarCutoff;
    outsideModel ||= !reliable;
    document.querySelector('#re-' + name).textContent = Math.round(result.reynolds);
    document.querySelector('#result-' + name).textContent = reliable
      ? (holdFlow ? Math.round(result.drop) + ' Pa' : (result.flow * 1e6).toFixed(2) + ' mL/s')
      : 'Outside model';
  }
  document.querySelector('#verdict').textContent = outsideModel
    ? 'At least one Reynolds number reaches the model limit. The 16-fold comparison requires both flows to be laminar.'
    : holdFlow
      ? 'At equal flow, the narrow tube needs 16 times the modeled pressure drop.'
      : 'At equal pressure drop, the wide tube carries 16 times the modeled flow.';
}

form.addEventListener('change', update);
form.addEventListener('reset', () => setTimeout(update, 0));
form.hidden = false;
update();
