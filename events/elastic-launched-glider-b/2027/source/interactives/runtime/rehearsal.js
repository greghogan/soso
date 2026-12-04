'use strict';

const scoreForm = document.getElementById('score');
const medianForm = document.getElementById('median');
const glideForm = document.getElementById('glide');
const flightList = document.getElementById('runs');
const template = document.getElementById('flight');
const result = document.getElementById('score-result');
const inputs = ['15.0', '21.0', '13.0', '12.0', '9.0'].map((time, index) => {
  const row = template.content.cloneNode(true);
  const number = index + 1;
  row.querySelector('legend').textContent = 'Flight ' + number;
  const timer = row.querySelector('[data-time]');
  timer.defaultValue = time;
  const penalty = row.querySelector('[data-penalty]');
  penalty.defaultChecked = number === 2;
  flightList.append(row);
  return {number, timer, penalty};
});

function outputFor(form) {
  return document.getElementById(form.id + '-result');
}

for (const form of [scoreForm, medianForm, glideForm]) {
  const output = outputFor(form);
  const clear = () => { output.textContent = ''; };
  form.addEventListener('input', clear);
  form.addEventListener('reset', clear);
  form.hidden = false;
}

function points(value) {
  return value.toFixed(2);
}

function addResult(text, container = result) {
  const row = document.createElement('span');
  row.textContent = text;
  container.append(row);
}

scoreForm.addEventListener('submit', event => {
  event.preventDefault();
  result.replaceChildren();
  const flights = inputs.filter(item => item.timer.value !== '').map(item => ({
    number: item.number, time: item.timer.valueAsNumber, penalty: item.penalty.checked,
  }));
  if (!flights.length) {
    addResult('Enter an official flight time to calculate the score.');
    return;
  }
  const score = scoreFlights(flights, document.getElementById('log').value);
  addResult('Final score ' + points(score.total) + ' · Tier ' + score.tier + ' for this flight-specific example');
  addResult('Scored flights ' + score.counted.map(flight => flight.number + ' (' + points(flight.points) + ')').join(', '));
  if (score.counted.length < 3) addResult('Only ' + score.counted.length + ' official flight' + (score.counted.length === 1 ? '' : 's') + ' recorded.');
  if (score.hasPenalties) {
    const show = predicate => {
      const best = score.unused.find(predicate);
      return best ? points(best.points) + ' from flight ' + best.number : 'none';
    };
    addResult('Best unused legal flight ' + show(flight => !flight.penalty) + ' · Penalized ' + show(flight => flight.penalty));
    addResult('The national FAQ resolves selection of the scored flights. Ask the supervisor about tiebreak eligibility if a penalized flight was unused.');
  } else {
    addResult('Tiebreak ' + (score.unused.length ? points(score.unused[0].points) + ' from flight ' + score.unused[0].number : 'no unused flight recorded'));
  }
});

document.getElementById('compare').addEventListener('click', () => {
  const blocks = [[16, 16, 16, 12, 12], [21, 18, 14, 12, 12]];
  const output = document.getElementById('blocks');
  output.replaceChildren();
  blocks.forEach((times, i) => {
    const attempts = times.map((time, j) => ({number: j + 1, time, penalty: false}));
    const score = scoreFlights(attempts, 'complete');
    addResult((i ? 'B' : 'A') + ' · Tier ' + score.tier + ' · ' + points(score.total) +
      ' points · Third time ' + score.counted[2].time + ' s', output);
  });
  addResult('B wins on the adjusted top-three total. Check its lower third time against transition failures and room clearance. Repeat in reverse order on a second day.', output);
});

medianForm.addEventListener('submit', event => {
  event.preventDefault();
  const measurements = [...medianForm.querySelectorAll('input')];
  const median = medianTime(measurements.map(input => input.valueAsNumber));
  const representation = measurements.find(input => input.valueAsNumber === median).value;
  outputFor(medianForm).value = 'Median time ' + representation + ' s.';
});

glideForm.addEventListener('submit', event => {
  event.preventDefault();
  const first = document.getElementById('first-height').valueAsNumber;
  const later = document.getElementById('later-height').valueAsNumber;
  const interval = document.getElementById('glide-time').valueAsNumber;
  const output = outputFor(glideForm);
  if (first <= later) {
    output.value = 'Use a later reading below the first height to estimate descent.';
    return;
  }
  const estimate = glideEstimate(first, later, interval);
  output.value = 'Sink rate ' + estimate.sink.toFixed(2) + ' m/s · About ' + estimate.remaining.toFixed(1) +
    ' s left from the later height · ' + estimate.steady.toFixed(1) + ' s from the first height.';
});
