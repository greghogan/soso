"use strict";
const assert = require("node:assert/strict");
const vm = require("node:vm");
const { readFileSync } = require("node:fs");
const {scoreRun, targetRule} = vm.runInNewContext(readFileSync(__dirname + "/runtime/scoring.js", "utf8") +
  "\n({scoreRun, targetRule})");
for (const [division, max] of [["B", 18], ["C", 26]]) {
  for (const level of ["regional", "state", "national"]) {
    assert.deepEqual({...targetRule(division, level)}, {min:6, max, step: level === "regional" ? 1 : .5});
  }
}
assert.throws(() => targetRule("B", "district"), /level/);
for (const target of [6, 18]) {
  const trial = (rolls, seconds) => scoreRun({
    outcome:"complete", rolls, seconds, coins:0, ramp:false, competition:0, construction:0
  }, target, true);
  const light = trial(2, target);
  assert.ok(Math.abs(light.total - trial(4, 1.2 * target).total) < 1e-10);
  assert.ok(light.total > trial(4, 1.2 * target + .01).total);
}
assert.equal((100 / (1850 / 26)).toFixed(2), "1.41");
