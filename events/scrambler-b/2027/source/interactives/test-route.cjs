'use strict';
const assert = require('node:assert/strict');
const vm = require('node:vm');
const {readFileSync} = require('node:fs');
const {canRoute, brakeClearance} = vm.runInNewContext(readFileSync(__dirname + '/runtime/scrambler.js', 'utf8') +
  '\n({canRoute, brakeClearance})');
const example = canRoute(8, 52, .24, .38, .15);
assert.equal(example.launch.toFixed(2), '22.91');
assert.equal(example.tangent.toFixed(2), '20.96');
assert.equal(example.steer.toFixed(2), '1.23');
assert.equal(example.rearLength.toFixed(3), '8.177');
assert.equal(Math.round(example.chordShift * 100), 27);
assert.equal(Math.round(example.wheelDifference * 100), 11);
assert.equal(brakeClearance(example.rearLength - .15, 251.3, 1).travel.toFixed(2), '31.94');
for (const chord of [7, 8, 10]) for (const gap of [0,52,100]) for (const d of [0,.38,1]) {
  const route = canRoute(chord, gap, .24, d, .15);
  const angle = route.launch * Math.PI / 180;
  const r = .24 / Math.tan(route.steer * Math.PI / 180);
  const stages = route.rearLength / r;
  // Reconstruct the rear axle's turn, then transfer forward along each heading.
  const x0 = -d * Math.cos(angle) + r * Math.sin(angle);
  const y0 = -d * Math.sin(angle) - r * Math.cos(angle);
  for (const t of [0,.5,1]) {
    const heading = angle - t * stages;
    const x = x0 - r * Math.sin(heading) + d * Math.cos(heading);
    const y = y0 + r * Math.cos(heading) + d * Math.sin(heading);
    assert.ok(Math.abs(x - chord*t) < 1e-9);
    assert.ok(Math.abs(y - (t === .5 ? (100-gap/2)/100 : 0)) < 1e-9);
  }
}
console.log('Scrambler tip coordinates, steering, rear travel and brake passed.');
