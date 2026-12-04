'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

class Element {
    constructor() {
        this.events = {};
        this.attributes = new Map();
        this.classes = new Set();
        this.style = new Map();
        this.style.setProperty = this.style.set.bind(this.style);
        this.classList = {
            add: name => this.classes.add(name),
            toggle: (name, enabled) => enabled ? this.classes.add(name) : this.classes.delete(name)
        };
    }
    addEventListener(name, callback) { this.events[name] = callback; }
    setAttribute(name, value) { this.attributes.set(name, value); }
    dispatch(name) { this.events[name](); }
}
const page = Object.fromEntries([
    'views', 'compare-controls', 'boundary', 'show-markers', 'all-january', 'all-december'
].map(id => [id, new Element()]));
page.boundary.value = '50';
page['compare-controls'].hidden = true;
const document = { getElementById: id => page[id] };
vm.runInNewContext(fs.readFileSync(path.join(__dirname, 'runtime/compare.js'), 'utf8'), {document});

assert.equal(page['compare-controls'].hidden, false);
assert.equal(page.views.classes.has('overlay'), true);
assert.equal(page.views.style.get('--december'), '50%');
page['all-january'].dispatch('click');
assert.equal(page.views.style.get('--december'), '0%');
assert.equal(page.boundary.attributes.get('aria-valuetext'), 'January only');
page['all-december'].dispatch('click');
assert.equal(page.views.style.get('--december'), '100%');
assert.equal(page.boundary.attributes.get('aria-valuetext'), 'December only');
page.boundary.value = '35';
page.boundary.dispatch('input');
assert.equal(page.views.style.get('--december'), '35%');
assert.match(page.boundary.attributes.get('aria-valuetext'), /35%.*December/);
for (const enabled of [true, false]) {
    page['show-markers'].checked = enabled;
    page['show-markers'].dispatch('change');
    assert.equal(page.views.classes.has('marked'), enabled);
}
console.log('Remote Sensing comparison controls and accessible values passed (script-level).');
