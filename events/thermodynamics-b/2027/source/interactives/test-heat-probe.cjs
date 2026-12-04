'use strict';
const assert = require('node:assert/strict');
const {sample} = require('./runtime/heat-flow.js');
const {heat} = require('./runtime/model.js');
const o = {power: 7, loss: .3, start: 22, room: 22, extra: 100, minutes: 10};
const initial = sample(o, null, 0);
assert.equal(initial.net, 7);
assert.equal(initial.rate, 420 / 518);
assert.equal(sample({...o, power: 0, start: 12}, null, 0).room, 3);
assert.equal(sample({...o, power: 0, start: 32}, null, 0).room, -3);
assert.equal(sample(o, o, 10).difference, 0);
assert.equal(sample({...o, minutes: 15}, o, 12).difference, null);
assert.throws(() => sample(o, o, 10.25), RangeError);
for (const loss of [0, .3, 1]) {
  const run = {...o, loss};
  const point = sample(run, o, 10);
  assert.equal(point.temperature, heat(run).end);
  assert.equal(point.net, heat(run).netAtEnd);
  assert.equal(point.difference, point.temperature - heat(o).end);
}
console.log('Heat-flow probe: verified power signs, rates, endpoint and saved-curve bounds.');
