"use strict";
const assert = require("node:assert/strict");
const vm = require("node:vm");
const { readFileSync } = require("node:fs");
const score = vm.runInNewContext(readFileSync(__dirname + "/runtime/flight.js", "utf8") + "\nscoreFlights");
const block = (times, penalties = []) => score(times.map((time, i) => ({
  number: i + 1, time, penalty: penalties.includes(i + 1)
})), "complete");

const a = block([16, 16, 16, 12, 12]);
const b = block([21, 18, 14, 12, 12]);
assert.equal(a.total.toFixed(1), "57.6");
assert.equal(b.total.toFixed(1), "63.6");
assert.ok(a.counted[2].time > b.counted[2].time);
assert.equal(a.tier, 1);
assert.equal(b.tier, 1);
const mixed = block([15, 21, 13, 12, 9], [2]);
assert.equal(mixed.tier, 1);
assert.equal(mixed.total, 48);
const needed = block([15, 21, 13], [2]);
assert.equal(needed.tier, 2);
assert.equal(needed.counted.length, 3);
assert.equal(needed.total.toFixed(1), "58.8");
