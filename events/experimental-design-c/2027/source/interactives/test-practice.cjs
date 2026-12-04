'use strict';

const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const guide = require('../experimental-design-study.json');
const measurements = guide.lessons.find(row => row.id === 'edc-beam-records').table.rows;
const page = readFileSync(__dirname + '/runtime/practice.html', 'utf8');
const table = page.match(/id="beam-trials"[\s\S]*?<tbody>([\s\S]*?)<\/tbody>/)[1];
const trials = Array.from(table.matchAll(/<tr>(.*?)<\/tr>/g),
    row => Array.from(row[1].matchAll(/<t[dh][^>]*>([^<]+)<\/t[dh]>/g), cell => cell[1]));

assert.deepEqual(trials, measurements.map(([length, id, unloaded, loaded, drop]) => [id, length, unloaded, loaded, drop]));
assert.equal(new Set(trials.map(([id]) => id)).size, 16);
assert.ok(trials.every(([, , unloaded, loaded, drop]) => Number(unloaded) - Number(loaded) === Number(drop)));
assert.ok(trials.some(([id, , , , drop]) => id === '100-4' && drop === '50'));
console.log('Experimental Design C cantilever practice: all 16 reader measurements match the study source.');
