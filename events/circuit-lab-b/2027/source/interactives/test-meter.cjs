'use strict';

const assert = require('node:assert/strict');
const { voltmeter, ohmmeter, evaluateDiagnosis } = require('./runtime/meter.js');

assert.equal(voltmeter('a', 'm', 'n'), 9);
assert.equal(voltmeter('b', 'm', 'n'), 9);
assert.equal(voltmeter('b', 'n', 'm'), -9);
assert.equal(voltmeter('c', 'm', 'n'), 4);
assert.equal(voltmeter('c', 'p', 'n'), 6);
assert.equal(voltmeter('c', 'p', 'm'), 2);
assert.equal(voltmeter('c', 'p', 'p'), 0);
assert.equal(ohmmeter('a', 'upper', true), null);
assert.equal(ohmmeter('a', 'upper', false), ohmmeter('a', 'leads', false));
assert.equal(ohmmeter('b', 'upper', false), 1000);
assert.equal(ohmmeter('b', 'lower', false), Infinity);
assert.equal(ohmmeter('c', 'lower', false), 2000);

const voltages = new Set(['mn', 'np']);
assert.match(evaluateDiagnosis('a', 'upper-bypass', new Set(['mn'])), /Measure M and P/);
assert.match(evaluateDiagnosis('a', 'upper-bypass', voltages), /fit two faults/);
assert.match(evaluateDiagnosis('b', 'lower-open', voltages), /fit two faults/);
assert.match(evaluateDiagnosis('a', 'upper-bypass', new Set([...voltages, 'upper', 'leads'])), /supported/);
assert.match(evaluateDiagnosis('b', 'lower-open', new Set([...voltages, 'upper'])), /supported/);
assert.match(evaluateDiagnosis('b', 'upper-bypass', new Set([...voltages, 'lower'])), /different reading/);
assert.match(evaluateDiagnosis('c', 'low-supply', voltages), /supported/);
console.log('Circuit Lab B probe ordering, resistance lockout and diagnosis evidence passed.');
