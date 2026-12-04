const assert = require("node:assert/strict");
const test = require("node:test");
const {compute, baseline, examples, pathTime} = require("./runtime/run-score.js");

function terms(input) {
  const s = compute({...baseline, ...input});
  return [s.size, s.time, s.elevators, s.loop, s.total];
}

test("whole-second boundaries and signed size score", () => {
  for (const [elapsed, expected] of [["44.9", 220], ["45.1", 225], ["45.99", 225], ["46.0", 220]]) {
    assert.deepEqual(terms({elapsed, lift1: true, loop: "first", loopHeight: "12.9"}), [14, expected, 50, 36, 100 + expected]);
  }
  assert.deepEqual(terms({height: 60, width: "30.1", length: 80, outcome: "stopped", elapsed: 44}), [-0.1, 0, 0, 0, -0.1]);
  assert.equal(compute({...baseline, width: "31"}).oversized, true);
  assert.equal(terms({loop: "first", loopHeight: "12.9999996"})[3], 39);
});
test("complete crossing counts, partial crossing does not", () => {
  assert.equal(examples.finish.input.elapsed, "");
  assert.deepEqual(terms({...examples.finish.input, elapsed: "46.12"}), [14, 220, 0, 0, 234]);
  assert.equal(terms({...examples.finish.input, elapsed: "45.80"})[1], 225);
  assert.deepEqual(terms({elapsed: "44.9", outcome: "stopped"}), [14, 0, 0, 0, 14]);
});
test("a successful return pass cannot rescue the loop", () => {
  assert.deepEqual(terms(examples.retry.input), [14, 225, 50, 0, 289]);
});
test("timeout preserves prior features, but cannot score a later finish", () => {
  assert.equal(compute(examples.timeout.input).elapsed, 90);
  assert.deepEqual(terms(examples.timeout.input), [14, 0, 50, 54, 118]);
  assert.throws(() => terms({elapsed: "91"}), /Timing ends by 90 s/);
});
test("each distinct elevator type scores once, even on an unfinished run", () => {
  assert.deepEqual(terms({elapsed: 42, outcome: "left", lift1: true, lift2: true}), [14, 0, 100, 0, 114]);
});
test("invalid and missing inputs cannot silently earn points", () => {
  assert.throws(() => terms({target: "29"}), /30 through 60/);
  assert.throws(() => terms({width: "28.01"}), /0.1 cm/);
  assert.throws(() => terms({elapsed: ""}), /elapsed time/);
  assert.throws(() => terms({loop: "first", loopHeight: "58"}), /device height/);
  assert.throws(() => terms({loop: "first", loopHeight: "0"}), /positive/);
  assert.throws(() => terms({lift2: "yes"}), /elevator/);
});

test("straightened three-lane baseline and both timing limits", () => {
  const route = pathTime(652 + 620 + 550 + 86 * Math.PI, 155 - 71);
  assert.equal(route.ideal.toFixed(1), "3.9");
  assert.equal(route.at30.toFixed(1), "7.0");
  assert.equal(route.at60.toFixed(1), "3.5");
  assert.throws(() => pathTime(2000, 0), RangeError);
  assert.throws(() => pathTime(-1, 10), RangeError);
});
