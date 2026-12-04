'use strict';

const nominalUpper = 1000;
const nominalLower = 2000;
const leadResistance = 0.2;
const boards = {
  a: { supply: 9, upper: 0, lower: nominalLower, fault: 'upper-bypass',
    explanation: 'The isolated upper path reads the same as the shorted probes. The bypass holds M at P.' },
  b: { supply: 9, upper: nominalUpper, lower: Infinity, fault: 'lower-open',
    explanation: 'An open lower path leaves M near P through the intact upper resistor. The isolated lower path reads OL.' },
  c: { supply: 6, upper: nominalUpper, lower: nominalLower, fault: 'low-supply',
    explanation: 'The supply is 6.00 V under load. The intact 1:2 divider puts M at two thirds of that voltage.' },
};

function voltmeter(board, red, black) {
  const { supply, upper, lower } = boards[board];
  const midpoint = Number.isFinite(lower) ? supply * lower / (upper + lower) : supply;
  const potentials = { p: supply, m: midpoint, n: 0 };
  return potentials[red] - potentials[black];
}

function ohmmeter(board, assembly, powered) {
  if (powered) return null;
  if (assembly === 'leads' || boards[board][assembly] === 0) return leadResistance;
  return boards[board][assembly];
}

function evaluateDiagnosis(board, guess, observations) {
  if (!observations.has('mn') || !observations.has('np')) {
    return 'Measure M and P relative to N to establish the midpoint and supply voltages.';
  }
  if (board === 'a' && (!observations.has('upper') || !observations.has('leads'))) {
    return 'The voltage readings fit two faults. Disconnect the supply and compare the upper assembly with the shorted probes.';
  }
  if (board === 'b' && !observations.has('lower') && !observations.has('upper')) {
    return 'The voltage readings fit two faults. Disconnect the supply and isolate either branch for a resistance reading.';
  }
  if (guess !== boards[board].fault) {
    return 'That fault predicts a different reading. Compare the recorded voltages and isolated resistance with your prediction.';
  }
  return 'Diagnosis supported. ' + boards[board].explanation;
}

function bind(doc) {
  const get = id => doc.getElementById(id);
  const board = get('board');
  const mode = get('mode');
  const power = get('power');
  const reading = get('reading');
  const diagnostic = get('diagnostic');
  const log = get('log');
  const observed = new Set();
  const meter = get('meter');
  meter.hidden = false;
  get('results').hidden = false;

  board.addEventListener('change', () => {
    observed.clear();
    log.replaceChildren();
    reading.textContent = '';
    diagnostic.textContent = '';
    get('fault').selectedIndex = 0;
    power.checked = true;
  });
  mode.addEventListener('change', () => {
    const resistance = mode.value === 'resistance';
    get('voltage-probes').hidden = resistance;
    get('resistance-probes').hidden = !resistance;
    get('resistance-note').hidden = !resistance;
    reading.textContent = '';
  });
  const record = (key, message) => {
    observed.add(key);
    reading.textContent = message;
    diagnostic.textContent = '';
    const item = doc.createElement('li');
    item.textContent = message;
    log.append(item);
  };
  meter.addEventListener('submit', event => {
    event.preventDefault();
    if (mode.value === 'resistance') {
      const assembly = get('isolation');
      const value = ohmmeter(board.value, assembly.value, power.checked);
      if (value === null) {
        reading.textContent = 'Disconnect the supply before a resistance reading.';
        return;
      }
      const shown = value === Infinity ? 'OL' : value < 1000 ? value.toFixed(2) + ' Ω' : (value / 1000).toFixed(3) + ' kΩ';
      record(assembly.value, assembly.selectedOptions[0].textContent + ': ' + shown);
      return;
    }
    if (!power.checked) {
      reading.textContent = 'Reconnect the supply for a powered DC-voltage measurement.';
      return;
    }
    const red = get('red').value;
    const black = get('black').value;
    const value = voltmeter(board.value, red, black);
    const display = (value > 0 ? '+' : '') + value.toFixed(2) + ' V';
    record([red, black].sort().join(''), red.toUpperCase() + ' relative to ' + black.toUpperCase() + ': ' + display);
  });
  get('diagnosis').addEventListener('submit', event => {
    event.preventDefault();
    diagnostic.textContent = evaluateDiagnosis(board.value, get('fault').value, observed);
  });
}

if (typeof document !== 'undefined') bind(document);
if (typeof module !== 'undefined') module.exports = { voltmeter, ohmmeter, evaluateDiagnosis };
