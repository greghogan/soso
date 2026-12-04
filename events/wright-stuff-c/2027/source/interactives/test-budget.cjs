"use strict";
const assert = require("node:assert/strict");
const {massBudget, flightSetup} = require("./runtime/wright.js");

const volume = 234 * 8 * 6 / 1000;
assert.equal(volume, 11.232);
assert.equal((volume * 120 / 1000).toFixed(2), "1.35");
assert.equal((volume * 160 / 1000).toFixed(2), "1.80");
assert.equal(massBudget(1.35, 6.40).shortfall, .25);
assert.equal(massBudget(1.80, 6.40).shortfall, 0);
assert.equal(massBudget(1.60, 6.40).shortfall, 0);
assert.equal(flightSetup({wind:53, backoff:5, ratio:15, areaCm:286, airframe:8.15, motor:1.45}).turns, 720);
