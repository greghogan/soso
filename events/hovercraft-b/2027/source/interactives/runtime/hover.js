'use strict';

const scoreForm = document.querySelector('#score-form');
const pressureForm = document.querySelector('#pressure-form');
const scoreSummary = document.querySelector('#score-summary');
const target = document.querySelector('#target');
const impounded = document.querySelector('#impounded');
const safety = document.querySelector('#safety');
const runList = document.querySelector('#runs');
const template = document.querySelector('#run-template');
const configurations = [
  {outcome: 'complete', seconds: 12.9, rolls: 3, coins: 8},
  {outcome: 'incomplete', remaining: 45, rolls: 4, coins: 10},
  {},
];

const division = document.body.dataset.event.endsWith(' C') ? 'C' : 'B';
const level = document.querySelector('#level');
const targetHint = document.querySelector('#target-rule');

const entries = configurations.map((defaults, index) => {
  const row = template.content.cloneNode(true);
  const fieldset = row.querySelector('fieldset');
  fieldset.querySelector('legend').textContent = 'Run ' + (index + 1);
  const controls = Object.fromEntries([...row.querySelectorAll('[data-field]')].map(control => [control.dataset.field, control]));
  for (const [key, value] of Object.entries(defaults)) {
    if (key === 'outcome') [...controls.outcome.options].find(option => option.value === value).defaultSelected = true;
    else controls[key].defaultValue = value;
  }
  const groups = [...row.querySelectorAll('[data-group]')];
  const result = row.querySelector('[data-result]');
  runList.append(row);
  return {fieldset, controls, groups, result};
});

function syncScoreInputs() {
  const firstOutcomes = entries.slice(0, 2).map(entry => entry.controls.outcome.value);
  const range = targetRule(division, level.value);
  Object.assign(target, range);
  const unit = range.step === 1 ? 'whole seconds' : 'half-second steps';
  const message = 'Division ' + division + ' · ' + range.min + '–' + range.max + ' s in ' + unit + '.';
  const valid = target.valueAsNumber >= range.min && target.valueAsNumber <= range.max &&
    Number.isInteger(target.valueAsNumber / range.step);
  const correction = !safety.checked || valid ? '' : ' Choose an allowed target before scoring.';
  target.setCustomValidity(correction ? message + correction : '');
  if (targetHint.textContent !== message + correction) targetHint.textContent = message + correction;
  level.disabled = !safety.checked;
  target.required = safety.checked;
  target.disabled = !safety.checked;
  impounded.disabled = !safety.checked;
  for (const [index, entry] of entries.entries()) {
    const {controls, fieldset, groups} = entry;
    const third = index === 2;
    fieldset.hidden = third && !thirdAllowed(firstOutcomes);
    fieldset.disabled = fieldset.hidden || !safety.checked;
    const outcome = controls.outcome.value;
    const active = outcome !== 'none' && !fieldset.disabled;
    const hasMeasures = active && outcome !== 'interference';
    const relevant = {
      seconds: active && outcome === 'complete',
      remaining: active && outcome === 'incomplete',
      cargo: hasMeasures && !controls.ramp.checked,
      violations: active,
      ramp: hasMeasures,
    };
    for (const group of groups) {
      const enabled = relevant[group.dataset.group];
      const input = group.querySelector('input');
      group.hidden = !enabled;
      input.disabled = !enabled;
      input.required = enabled && input.type === 'number';
    }
    controls.seconds.max = 2 * (valid ? target.valueAsNumber : range.max);
  }
}

function clearScores() {
  scoreSummary.value = '';
  for (const {result} of entries) result.textContent = '';
}

function score(event) {
  event.preventDefault();
  clearScores();
  if (!safety.checked) {
    scoreSummary.value = 'Participation points only. The craft may run once safety compliance is restored.';
    return;
  }
  const scores = [];
  const construction = [];
  for (const {controls, fieldset, result} of entries) {
    if (fieldset.disabled || controls.outcome.value === 'none') continue;
    const input = Object.fromEntries(Object.entries(controls).map(([key, control]) => [
      key, control.type === 'number' ? control.valueAsNumber : control.type === 'checkbox' ? control.checked : control.value,
    ]));
    const tally = scoreRun(input, target.valueAsNumber, impounded.checked);
    scores.push(tally);
    construction.push(input.construction);
    result.textContent = 'Distance ' + tally.distance.toFixed(2) + ' · Time ' + tally.time.toFixed(2) +
      ' · Mass ' + tally.mass.toFixed(2) + ' · Total ' + tally.total.toFixed(2);
  }
  if (scores.length === 0) {
    scoreSummary.value = 'Final score 0. A no-run tie can use the construction count from inspection.';
    return;
  }
  const best = summarize(scores);
  scoreSummary.value = 'Final score ' + best.best.toFixed(2) + ' · Best time ' + best.bestTime.toFixed(2) +
    ' · Most construction violations in a run ' + Math.max(...construction) +
    ' · Best mass ' + best.bestMass.toFixed(2) + ' · Second-best run ' + best.secondBest.toFixed(2);
}

scoreForm.addEventListener('submit', score);
scoreForm.addEventListener('input', () => {
  syncScoreInputs();
  clearScores();
});
// A native reset restores select values after event dispatch. Read them on the next task.
scoreForm.addEventListener('reset', () => setTimeout(() => {
  syncScoreInputs();
  clearScores();
}));
syncScoreInputs();
scoreForm.hidden = false;
const pressureOutput = document.querySelector('#pressure-summary');
pressureForm.addEventListener('submit', event => {
  event.preventDefault();
  const reading = name => document.getElementById(name).valueAsNumber;
  const estimate = liftEstimate(reading('tare'), reading('cargo'), reading('length') / 100, reading('width') / 100);
  pressureOutput.value = 'Average cushion pressure ≈ ' + estimate.toFixed(1) + ' Pa, or ' +
    (estimate / 9.80665).toFixed(1) + ' mm of water.';
});
function clearPressure() {
  pressureOutput.value = '';
}
pressureForm.addEventListener('input', clearPressure);
pressureForm.addEventListener('reset', clearPressure);
pressureForm.hidden = false;
