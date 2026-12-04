'use strict';
const assert = require('node:assert/strict');
const {summarize, timeState, mountPractice} = require('./runtime/practice.js');

assert.deepEqual(summarize([58,60,92]), {count:3,mean:70,median:60,range:34});
assert.deepEqual(summarize([60,58]), {count:2,mean:59,median:59,range:2});
assert.deepEqual(summarize([30,29,31]), {count:3,mean:30,median:30,range:2});
assert.throws(() => summarize([]));
assert.throws(() => summarize([NaN]));
assert.deepEqual(timeState(0,3000,1200), {label:'50:00',phase:'design'});
assert.deepEqual(timeState(1199,3000,1200), {label:'30:01',phase:'design'});
assert.deepEqual(timeState(1200,3000,1200), {label:'30:00',phase:'analysis'});
assert.deepEqual(timeState(3020,3000,1200), {label:'0:00',phase:'end'});

const nodes = new Map();
const document = {getElementById(id) {
    if (!nodes.has(id)) nodes.set(id, {
        events:{}, value: id === 'duration' ? 'full' : id === 'rise' ? '3' : '', hidden:true,
        addEventListener(event, handler) { this.events[event] = handler; }
    });
    return nodes.get(id);
}};
let elapsed = 0, tick;
const clock = {
    performance:{now: () => elapsed},
    setInterval(handler) { tick = handler; return 1; },
    clearInterval() { tick = undefined; }
};
mountPractice(document, clock);
const fire = (id, name) => nodes.get(id).events[name]();
assert.equal(nodes.get('clock-controls').hidden, false);
assert.equal(nodes.get('wick-part-two').hidden, false);
assert.equal(nodes.get('wick-part-two').open, false);
assert.equal(nodes.get('stats-controls').hidden, false);
nodes.get('duration').value = 'quick';
fire('duration','change');
assert.equal(nodes.get('clock-display').textContent, '5:00');
nodes.get('wick-part-two').open = true;
nodes.get('wick-feedback').open = true;
fire('clock-toggle','click');
assert.equal(nodes.get('wick-part-two').hidden, true);
assert.equal(nodes.get('wick-part-two').open, false);
assert.equal(nodes.get('wick-waiting').hidden, false);
assert.equal(nodes.get('wick-feedback').open, false);
elapsed += 120000;
tick();
assert.match(nodes.get('phase').textContent, /Handoff/);
assert.equal(nodes.get('wick-part-two').hidden, false);
assert.equal(nodes.get('wick-part-two').open, true);
assert.equal(nodes.get('wick-waiting').hidden, true);
fire('clock-toggle','click');
elapsed += 30000;
assert.equal(tick, undefined);
assert.equal(nodes.get('clock-display').textContent, '3:00');
fire('clock-toggle','click');
elapsed += 180000;
tick();
assert.equal(nodes.get('clock-toggle').disabled, true);
nodes.get('wick-feedback').open = true;
fire('clock-reset','click');
assert.equal(nodes.get('wick-feedback').open, false);
assert.equal(nodes.get('clock-toggle').disabled, false);
assert.equal(nodes.get('wick-part-two').hidden, false);
assert.equal(nodes.get('wick-part-two').open, false);
assert.equal(nodes.get('clock-display').textContent, '5:00');
nodes.get('rise').value = '9';
fire('rise','change');
fire('reveal-stats','click');
assert.match(nodes.get('stats').textContent, /3 runs: mean 70 cm, median 60 cm, range 34 cm/);
nodes.get('comparable').checked = true;
fire('comparable','change');
fire('reveal-stats','click');
assert.match(nodes.get('stats').textContent, /2 runs: mean 59 cm, median 59 cm, range 2 cm/);
assert.match(nodes.get('stats').textContent, /Keep the 92 cm run/);

// Keep the native HTML table usable without scripts and consistent with the printed exercise.
const lessons = require('../experimental-design-study.json');
const expected = lessons.find(lesson => lesson.id === 'ed-wick-analysis').table.rows;
const html = require('node:fs').readFileSync(__dirname + '/runtime/practice.html', 'utf8');
const wickBody = html.match(/id="wick-results"[\s\S]*?<tbody>([\s\S]*?)<\/tbody>/)[1];
const actual = Array.from(wickBody.matchAll(/<tr>(.*?)<\/tr>/g),
    row => Array.from(row[1].matchAll(/<t[dh][^>]*>([^<]*)<\/t[dh]>/g), cell => cell[1]));
assert.deepEqual(actual, expected);

console.log('Experimental Design practice: statistics, handoff, pause, finish and reset checks passed (script-level).');
