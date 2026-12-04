'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const rows = require('../specimens.json');
const {specimen_photos: photoIndex} = require('../photo-stations.json');
const entries = rows.map((row) => ({
  name: row.name,
  dataset: {
    type: row.type,
    tier: String(Number(row.state_only)),
    rockContext: String(Number(Boolean(row.rock_context))),
    illustrated: String(Number(Object.hasOwn(photoIndex, row.id))),
    search: [row.name, row.family, ...(row.aliases || []), row.evidence, row.caution || ''].join(' '),
  },
}));
const makeField = () => ({value: ''});
const q = makeField();
const type = makeField();
const tier = makeField();
const illustrated = {checked: false};
const listeners = {};
const form = {hidden: true, elements: {q, type, tier, illustrated}, addEventListener(key, fn) {listeners[key] = fn;}};
const count = {};
const document = {
  getElementById(id) {return ({filters: form, count})[id];},
  querySelectorAll(name) {return name === '[data-entry]' ? entries : [];},
};
let resetTick;
vm.runInNewContext(fs.readFileSync(path.join(__dirname, 'runtime/reference.js'), 'utf8'),
  {document, setTimeout(fn) {resetTick = fn;}});
const visible = () => entries.filter((e) => !e.hidden);
assert.equal(form.hidden, false);
assert.equal(visible().length, rows.length);

for (const pair of rows.filter(row => row.name.includes('/'))) {
  for (const name of pair.name.split('/')) {
    q.value = name;
    listeners.input();
    assert(visible().some(entry => entry.name === pair.name), name + ' → ' + pair.name);
  }
}

q.value = 'rock salt';
type.value = 'rock';
listeners.input();
assert(visible().some((e) => e.name === 'Halite'));

q.value = 'gypsum';
listeners.input();
assert(visible().some((e) => e.name === 'Gypsum'));
assert(visible().every((e) => e.dataset.type === 'rock' || e.dataset.rockContext === '1'));

q.value = '';
tier.value = '1';
listeners.input();
assert(visible().length > 0);
assert(visible().every((e) => e.dataset.tier === '1' &&
  (e.dataset.type === 'rock' || e.dataset.rockContext === '1')));

tier.value = '';
illustrated.checked = true;
listeners.input();
assert(visible().some((e) => e.name === 'Granite'));
assert(visible().every((e) => e.dataset.type === 'rock' && e.dataset.illustrated === '1'));

q.value = 'not-present-123';
let prevented = false;
listeners.submit({preventDefault() {prevented = true;}});
assert.equal(prevented, true);
assert.equal(visible().length, 0);
assert.match(count.textContent, /No matches/);
listeners.reset();
q.value = type.value = tier.value = '';
illustrated.checked = false;
resetTick();
assert.equal(visible().length, rows.length);
console.log('Rocks and Minerals index: names, cross-category aliases, scope, photo filter and reset verified.');
