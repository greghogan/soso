'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const context = {document: {getElementById: () => null, querySelectorAll: () => []}};
vm.runInNewContext(fs.readFileSync(path.resolve(__dirname, '../web-interactions.js'), 'utf8'), context);
const {orbitPoint} = context;
function close(actual, expected) {
  assert.ok(Math.abs(actual - expected) < 1e-10, actual + ' vs ' + expected);
}
for (let i = 0; i <= 16; i++) {
  const e = i / 20;
  const minor = Math.sqrt(1 - e * e);
  close(orbitPoint(e, 0).distance, 1 - e);
  close(orbitPoint(e, .5).distance, 1 + e);
  for (let j = 0; j <= 100; j++) {
    const {x, y, distance, speed} = orbitPoint(e, j / 100);
    close(x * x + y * y / (minor * minor), 1);
    close(distance, 1 - e * x);
    close(speed * speed, 2 / distance - 1);
    // Elliptical sector about the center, minus the triangle to the focus.
    const angle = Math.atan2(y / minor, x) + (j > 50 ? 2 * Math.PI : 0);
    const area = (minor * angle - e * y) / 2;
    close(area / (Math.PI * minor), j / 100);
  }
}
console.log('Checked orbital geometry, energy and swept area at 1,717 slider settings.');
