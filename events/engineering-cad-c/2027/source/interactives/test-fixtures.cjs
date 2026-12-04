'use strict';

// Compare the dimension tables, student keys and STEP inventory with the scorer inputs.
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const source = path.join(__dirname, '..');
const read = relative => JSON.parse(fs.readFileSync(path.join(source, relative), 'utf8'));
const lessons = read('engineering-cad-practice.json').lessons;
const cases = read('../assets/fixtures/answers.json');
const schedule = read('diagrams/stations.json');
const root = path.resolve(source, '../../../..');
const prefix = path.relative(root, path.resolve(source, '../assets/fixtures')).split(path.sep).join('/') + '/';
const inventory = read('../../../../manifests/generated-assets.json').assets;
const steps = new Map(inventory.filter(row => row.path.startsWith(prefix)).map(row => [row.path, row]));
const volume = value => value.toLocaleString('en-US', {minimumFractionDigits: 3, maximumFractionDigits: 3});

assert.deepEqual(Object.values(cases).map(c => c.parts.length - 1).sort(), [3, 5, 6, 8]);
for (const [name, model] of Object.entries(cases)) {
  const {parts, mass_g, center_mm} = model;
  const byName = new Map(parts.map(part => [part.name, part]));
  assert.equal(byName.size, parts.length);
  for (const part of [name, ...byName.keys()]) {
    const step = prefix + name + '/' + part + '.step';
    const row = steps.get(step);
    assert.ok(row && row.checksums.size > 0, step);
    steps.delete(step);
    // A source-only checkout has the inventory. Verify available copies in either layout.
    const digest = row.sha256;
    assert.match(digest, /^[0-9a-f]{64}$/);
    for (const file of [path.join(root, step), path.join(root, 'assets/cache/sha256', digest.slice(0, 2), digest)]) {
      if (!fs.existsSync(file)) continue;
      const bytes = fs.readFileSync(file);
      assert.equal(bytes.length, row.checksums.size, step);
      assert.equal(createHash('sha256').update(bytes).digest('hex'), digest, step);
    }
  }
  const mass = parts.reduce((sum, part) => sum + part.volume_mm3 * part.density_kg_m3 / 1e6, 0);
  assert.ok(Math.abs(mass - mass_g) < 1e-6);
  for (const [i, expected] of center_mm.entries()) {
    const moment = parts.reduce((sum, part) => sum + part.mass_g * part.center_mm[i], 0);
    assert.ok(Math.abs(moment / mass - expected) < 1e-6);
  }
  const title = name.split(' ')[0];
  if (!schedule[title]) continue;
  const lesson = suffix => lessons.find(l => l.id === 'cadc-' + title.toLowerCase() + '-' + suffix);
  const key = lesson('key');
  const stations = schedule[title].stations;
  assert.deepEqual(lesson('round').table.rows, stations.map(s => [
    'Pad ' + s.letter + ' + Pin ' + s.letter, s.axis.join(', '), s.pad.join(' × '),
    s.stem + ' / ' + s.seat, s.head.join(' × ') + ' / ' + s.insert,
  ]));
  assert.deepEqual(key.table.rows, stations.map(s => [
    s.letter, ...['Pad ', 'Pin '].map(prefix => volume(byName.get(prefix + s.letter).volume_mm3)),
  ]));
  const text = key.panels[0][1];
  assert.ok(text.includes(mass.toFixed(4) + ' g'));
  assert.ok(text.includes(center_mm.map(v => v.toFixed(4)).join(', ')));
}
assert.equal(steps.size, 0, 'Unexpected STEP files in the fixture manifest');
console.log('CAD exercise dimensions, volumes, masses, centers and STEP inventory verified.');
