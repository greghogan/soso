'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const read = name => fs.readFileSync(path.join(__dirname, 'runtime', name), 'utf8');
const page = {};
for (const [, id] of read('energy-balance.html').matchAll(/\bid="([^"]+)"/g)) {
    page[id] = {
        style: {setProperty(key, value) { this[key] = value; }},
        setAttribute(key, value) { this[key] = value; },
        addEventListener(type, callback) { this[type] = callback; }
    };
}
page.albedo.valueAsNumber = .30;
page.opacity.valueAsNumber = 0;
vm.runInNewContext(read('energy-balance.js'), {
    document: {getElementById: id => page[id]},
    requestAnimationFrame: callback => callback()
});
const width = key => parseFloat(page[key + '-arrow'].style['--fraction']);
const flux = key => Number(page[key].textContent);
assert.equal(flux('solar-in'), 238.2);
assert.equal(width('layer'), 0);
assert.equal(width('emission'), width('sunlight'));
page.opaque.click();
assert.equal(width('direct'), 0);
assert.equal(flux('emission'), 476.3);
assert.equal(flux('return'), 238.2);
assert.equal(parseFloat(page.surface.textContent), 302.7);

for (const albedo of [0, .25, .3, .8]) {
    page.albedo.valueAsNumber = albedo;
    for (const fraction of [0, .1, .5, .99, 1]) {
        page.opacity.valueAsNumber = fraction;
        page.parameters.input();
        assert.equal(flux('net'), 0);
        assert.equal(flux('direct-out'), flux('direct'));
        assert.equal(flux('layer-out'), flux('layer'));
        assert.equal(width('return'), width('layer'));
        assert.ok(Math.abs(width('emission') - width('sunlight') - width('return')) < 1e-10);
        assert.ok(Math.abs(width('direct') + width('layer') - width('sunlight')) < 1e-10);
        assert.ok(Math.abs(flux('intercepted') - 2 * flux('layer-out')) <= .101);
        assert.ok(Math.abs(flux('emission') * fraction - flux('intercepted')) <= .101);
    }
}
page.transparent.click();
assert.equal(page.albedo.valueAsNumber, .8);
assert.equal(width('layer'), 0);
assert.equal(page.transparent['aria-pressed'], 'true');
console.log('Remote Sensing energy paths, presets and equilibrium checks passed.');
