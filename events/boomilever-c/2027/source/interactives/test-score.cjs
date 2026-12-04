'use strict';

const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {scoreResult, horizontalReaction} = require('../../../../boomilever-b/2027/source/interactives/runtime/score.js');

const page = readFileSync(__dirname + '/runtime/score.html', 'utf8');
const bonus = Number(page.match(/id="score-form" data-bonus="(\d+)"/)[1]);

assert.equal(bonus, 7500);
assert.deepEqual(scoreResult(18, 15000, 'bonus', 'meets', bonus),
    {tier: 'Tier 1', bonus: 7500, scored: 22500, ratio: 1250});
assert.equal(scoreResult(18, 14999, 'bonus', 'meets', bonus).bonus, 0);
assert.equal(scoreResult(18, 15000, 'base', 'meets', bonus).scored, 15000);
assert.equal(scoreResult(18, 15000, 'below', 'meets', bonus).tier, 'Tier 2');
assert.equal(scoreResult(18, 15000, 'bonus', 'tier2', bonus).scored, 22500);
assert.equal(scoreResult(18, 0, 'base', 'participation', bonus).ratio, null);
assert.equal(Math.round(horizontalReaction(147, 39.8, 12.5)), 468);
assert.equal(Math.round(horizontalReaction(147, 39.8, 8.2)), 713);

console.log('Boomilever C scoring and nominal wall reactions passed.');
