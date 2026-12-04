const { test } = require('node:test');
const assert = require('node:assert/strict');
const { compareResidue } = require('./runtime/ubiquitin-distance.js');
test('readings agree with the deposited alpha-carbon coordinates', () => {
  const results = [5, 14, 34, 66].map(compareResidue);
  assert.deepEqual(results.map((r) => r.steps), [1, 10, 30, 62]);
  assert.deepEqual(results.map((r) => r.distance.toFixed(2)), ['3.82', '4.62', '13.39', '4.52']);
});
test('no unsupported residue selection yields a reading', () => {
  for (const n of [4, -1, 36, '66', NaN]) assert.throws(() => compareResidue(n), RangeError);
});
