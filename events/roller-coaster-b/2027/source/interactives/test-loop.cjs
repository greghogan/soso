'use strict';
const assert = require('node:assert/strict');
const {solve, profile, section} = require('./runtime/loop.js');

// Reproduce the two-rail-loop lesson, including the limiting v² = gR.
for (const [spacing, minimum, speed] of [[0, '194.4', '0.840'], [10, '208.6', '0.851']]) {
  const state = solve(spacing, 200);
  assert.equal(state.threshold.toFixed(1), minimum);
  assert.equal(solve(spacing, state.threshold).speed.toFixed(3), speed);
  assert.equal(state.reachesTop, spacing === 0);
}

for (let spacing = 0; spacing <= 12; spacing += 0.5) {
  for (let h = 130; h <= 250; h++) {
    const m = solve(spacing, h);
    const radial = m.speed ** 2 / (m.R / 1000) + 9.81 * Math.cos(m.angle);
    if (m.reachesTop) {
      assert.equal(m.angle, Math.PI);
      assert.ok(radial >= -1e-9);
    } else {
      assert.ok(Math.abs(radial) < 1e-9);
      assert.ok(m.angle > Math.PI / 2 && m.angle < Math.PI);
    }
    assert.doesNotMatch(profile(m) + section(m), /NaN|undefined|Infinity/);
  }
}
assert.throws(() => solve(16, 200), RangeError);
assert.throws(() => solve(8, NaN), RangeError);
console.log('Loop model: verified worked examples and all 3,025 slider combinations.');
